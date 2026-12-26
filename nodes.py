"""LangGraph nodes and conditional router for the Candidate Matching Agent."""

from __future__ import annotations

import copy
import re
from typing import Any

from langgraph.graph import END

from services.formatting import (
    answer_candidate_question,
    explain_pair,
    format_comparison_markdown,
    format_interview_markdown,
    llm_answer_question,
    llm_executive_summary,
)
from services.refinement import apply_refinement, detect_intent, extract_skills_from_text, parse_years_from_query
from services.scoring import build_deep_analysis, build_final_recommendations, compute_rank_changes, score_candidate
from state import MatchingState, append_message, log_route, log_tool
from tools.fs_tools import WORKSPACE_ROOT, list_files, read_file
from tools.matching_tools import compare_candidates, extract_requirements, generate_interview_questions
from tools.rag_tool import get_default_index


def parse_jd_node(state: MatchingState) -> dict[str, Any]:
    """Node 1: Parse raw job description text (or load from workspace file path)."""
    raw = (state.get("raw_jd") or "").strip()
    tools_used = list(state.get("tools_used") or [])

    if raw and (raw.endswith(".txt") or raw.startswith("data/")) and (WORKSPACE_ROOT / raw).exists():
        raw = read_file(raw)
        tools_used = log_tool({**state, "tools_used": tools_used}, "fs_read_file")

    resume_files = list_files("data/resumes")
    tools_used = log_tool({**state, "tools_used": tools_used}, "fs_list_files")

    cleaned = "\n".join(line.rstrip() for line in raw.splitlines() if line.strip())
    return {
        "raw_jd": cleaned,
        "parsed_jd": {"char_count": len(cleaned), "line_count": len(cleaned.splitlines()), "preview": cleaned[:200]},
        "candidate_pool_size": len(resume_files),
        "screening_round": state.get("screening_round") or 1,
        "top_k": state.get("top_k") or 10,
        "route_log": log_route(state, "parse_jd"),
        "tools_used": tools_used,
    }


def extract_requirements_node(state: MatchingState) -> dict[str, Any]:
    """Node 2: Extract must-have vs nice-to-have requirements or apply refinement."""
    feedback = (state.get("human_feedback") or "").strip()
    current_reqs = state.get("requirements") or {}
    prev_reqs = copy.deepcopy(current_reqs) if current_reqs else {}
    explanation = ""

    if feedback and current_reqs and detect_intent(feedback) == "refine":
        reqs, notes = apply_refinement(current_reqs, feedback)
        explanation = "### Requirements Refined\n" + "\n".join(f"- {n}" for n in notes) if notes else "No requirement changes detected."
    else:
        jd_text = state.get("raw_jd") or state.get("user_query") or feedback
        reqs = extract_requirements(
            jd_text,
            use_llm=bool(state.get("use_llm", False)),
            provider=state.get("llm_provider", "offline"),
            api_key=state.get("llm_api_key", ""),
            model=state.get("llm_model", ""),
        )
        reqs["version"] = int(current_reqs.get("version", 0)) + 1

    return {
        "requirements": reqs,
        "previous_requirements": prev_reqs,
        "explanation_text": explanation,
        "route_log": log_route(state, "extract_requirements"),
        "tools_used": log_tool(state, "tool_extract_requirements"),
    }


def search_resumes_node(state: MatchingState) -> dict[str, Any]:
    """Node 3: Retrieve candidates from the 100-resume corpus via Milestone 2 RAG."""
    reqs = state.get("requirements") or {}
    top_k = int(state.get("top_k") or 10)
    query = state.get("user_query") or ""

    if state.get("intent") == "search" and query:
        search_query = query
        min_years = parse_years_from_query(query)
        req_skills = extract_skills_from_text(query)
        if min_years is not None or req_skills:
            reqs = copy.deepcopy(reqs)
            if req_skills:
                reqs["must_have"] = req_skills
            if min_years is not None:
                reqs["min_years"] = min_years
            reqs["keywords"] = list(dict.fromkeys(reqs.get("must_have", []) + reqs.get("nice_to_have", [])))
    else:
        search_query = " ".join([reqs.get("role_title", "")] + reqs.get("must_have", []) + reqs.get("nice_to_have", [])).strip() or state.get("raw_jd", "")
        min_years = None
        req_skills = reqs.get("must_have") or None

    index = get_default_index()
    retrieved = index.search(
        query=search_query,
        top_k=min(max(top_k * 2, 25), len(index.candidates)),
        min_years=min_years,
        required_skills=req_skills,
    )
    return {
        "requirements": reqs,
        "retrieved_candidates": retrieved,
        "candidate_pool_size": len(index.candidates),
        "route_log": log_route(state, "search_resumes"),
        "tools_used": log_tool(state, "rag_search_tool"),
    }


def rank_candidates_node(state: MatchingState) -> dict[str, Any]:
    """Node 4: Score and rank candidates, compute rank deltas, and build Round 2/3 data."""
    index = get_default_index()
    reqs = state.get("requirements") or {}
    top_k = int(state.get("top_k") or 10)
    prev_shortlist = list(state.get("shortlist") or [])

    scored_list = []
    for item in state.get("retrieved_candidates") or []:
        profile = index.get_candidate(item["candidate_id"])
        if profile:
            scored = score_candidate(profile, reqs, rag_similarity=float(item.get("rag_similarity", 0.0)))
            scored["evidence_chunks"] = item.get("evidence_chunks", [])
            scored_list.append(scored)

    scored_list.sort(key=lambda c: (-c["score"], -c["breakdown"]["must_have"], -c["years_experience"]))
    new_shortlist = scored_list[:top_k]

    return {
        "previous_shortlist": prev_shortlist,
        "shortlist": new_shortlist,
        "rank_changes": compute_rank_changes(prev_shortlist, new_shortlist) if state.get("intent") == "refine" else [],
        "deep_analysis": build_deep_analysis(new_shortlist),
        "final_recommendations": build_final_recommendations(new_shortlist),
        "route_log": log_route(state, "rank_candidates"),
    }


def generate_report_node(state: MatchingState) -> dict[str, Any]:
    """Node 5: Format the report for screening, comparison, explanation, interview Qs, or Round 2/3."""
    index = get_default_index()
    reqs = state.get("requirements") or {}
    shortlist = state.get("shortlist") or []
    intent = state.get("intent") or "screen"
    feedback = (state.get("human_feedback") or state.get("user_query") or "").strip()
    tools_used = list(state.get("tools_used") or [])
    comp_result = state.get("comparison_result") or {}
    iq_result = state.get("interview_questions") or {}
    explanation = state.get("explanation_text") or ""
    screening_round = int(state.get("screening_round") or 1)
    sections: list[str] = []

    if intent == "compare":
        ids = re.findall(r"CAND-\d{3}", feedback, re.I)
        if not ids:
            top_m = re.search(r"top\s+(\d+)", feedback, re.I)
            ids = [c["candidate_id"] for c in shortlist[: min(int(top_m.group(1)) if top_m else 3, len(shortlist))]]
        comp_result = compare_candidates(ids, requirements=reqs, index=index)
        tools_used = log_tool({**state, "tools_used": tools_used}, "tool_compare_candidates")
        sections.append(format_comparison_markdown(comp_result))

    elif intent == "explain":
        m = re.search(
            r"(?:why\s+did|why\s+is|why\s+does)\s+([A-Za-z0-9\-\s]+?)\s+"
            r"(?:rank(?:ed)?\s+higher\s+than|outrank|beat|score\s+higher\s+than)\s+"
            r"([A-Za-z0-9\-\s]+?)[\?\.]*$",
            feedback,
            re.I,
        )
        if m:
            explanation = explain_pair(m.group(1).strip(), m.group(2).strip(), reqs, index, shortlist)
        elif len(shortlist) >= 2:
            explanation = explain_pair(shortlist[0]["name"], shortlist[1]["name"], reqs, index, shortlist)
        else:
            explanation = "Not enough candidates available to explain ranking differences."
        sections.append(explanation)

    elif intent == "interview":
        cid_match = re.search(r"CAND-\d{3}", feedback, re.I)
        target_id = cid_match.group(0).upper() if cid_match else ""
        if not target_id:
            target_id = next(
                (c["candidate_id"] for c in shortlist if c["name"].split()[0].lower() in feedback.lower() or c["name"].lower() in feedback.lower()),
                shortlist[0]["candidate_id"] if shortlist else "",
            )
        iq_result = generate_interview_questions(
            target_id,
            requirements=reqs,
            index=index,
            provider=state.get("llm_provider", "offline"),
            api_key=state.get("llm_api_key", ""),
            model=state.get("llm_model", ""),
        )
        tools_used = log_tool({**state, "tools_used": tools_used}, "tool_generate_interview_questions")
        sections.append(format_interview_markdown(iq_result))

    elif intent == "round2":
        screening_round = 2
        deep_items = state.get("deep_analysis") or build_deep_analysis(shortlist)
        sections.append("## Round 2 — Deep Analysis of Top 10 Candidates")
        if exec_sum := llm_executive_summary(
            2,
            deep_items,
            requirements=reqs,
            provider=state.get("llm_provider", "offline"),
            api_key=state.get("llm_api_key", ""),
            model=state.get("llm_model", ""),
        ):
            sections.append(exec_sum)
        for d in deep_items:
            sections.append(f"### #{d['rank']} {d['name']} ({d['candidate_id']}) — {d['score']}/100 | {d['readiness']}")
            if d["strengths"]:
                sections.append("- **Strengths:** " + "; ".join(d["strengths"]))
            if d["gaps"]:
                sections.append("- **Gaps:** " + "; ".join(d["gaps"]))
            if d["risk_flags"]:
                sections.append("- **Risk Flags:** " + "; ".join(d["risk_flags"]))
            if d["improvement_suggestions"]:
                sections.append("- **Improvement Suggestion:** " + d["improvement_suggestions"][0])
            sections.append("")

    elif intent == "qa":
        sections.append(
            llm_answer_question(
                feedback,
                index,
                shortlist,
                requirements=reqs,
                provider=state.get("llm_provider", "offline"),
                api_key=state.get("llm_api_key", ""),
                model=state.get("llm_model", ""),
            )
        )

    elif intent == "round3":
        screening_round = 3
        rec_items = state.get("final_recommendations") or build_final_recommendations(shortlist)
        sections.append("## Round 3 — Final Hire / No-Hire Recommendations")
        if exec_sum := llm_executive_summary(
            3,
            rec_items,
            requirements=reqs,
            provider=state.get("llm_provider", "offline"),
            api_key=state.get("llm_api_key", ""),
            model=state.get("llm_model", ""),
        ):
            sections.append(exec_sum)
        sections.append("| Rank | Candidate | ID | Score | Decision | Rationale |")
        sections.append("|---:|---|---|---:|---|---|")
        for r in rec_items:
            sections.append(f"| {r['rank']} | {r['name']} | {r['candidate_id']} | {r['score']} | **{r['decision']}** | {r['rationale']} |")

    else:
        pool_n = state.get("candidate_pool_size") or len(index.candidates)
        sections.append(f"## Candidate Match Report — {reqs.get('role_title', 'Candidate Match Report')} (Round {screening_round}: Top {len(shortlist)} of {pool_n})")
        sections.append(
            f"**Must-Have:** {', '.join(reqs.get('must_have', [])) or 'None'} | "
            f"**Nice-to-Have:** {', '.join(reqs.get('nice_to_have', [])) or 'None'} | "
            f"**Min Exp:** {reqs.get('min_years', 0)}+ yrs"
        )
        sections.append("")
        if explanation:
            sections.extend([explanation, ""])

        if rank_changes := state.get("rank_changes") or []:
            sections.extend([
                "### Ranking Changes After Refinement",
                "| New Rank | Old Rank | Shift | Candidate | New Score | Score Δ |",
                "|---:|---:|---|---|---:|---:|",
            ])
            for rc in rank_changes:
                old_r = str(rc["old_rank"]) if rc["old_rank"] is not None else "—"
                s_delta = f"{rc['score_delta']:+.1f}" if rc["score_delta"] is not None else "—"
                sections.append(f"| #{rc['new_rank']} | {old_r} | **{rc['status']}** | {rc['name']} ({rc['candidate_id']}) | {rc['new_score']} | {s_delta} |")
            sections.append("")

        sections.extend([
            "### Top Matches",
            "| Rank | Candidate | ID | Score | Exp | Must-Have | Recommendation |",
            "|---:|---|---|---:|---:|---|---|",
        ])
        for i, c in enumerate(shortlist, start=1):
            mh = f"{len(c['must_matched'])}/{len(c['must_matched']) + len(c['must_missing'])}"
            sections.append(f"| {i} | {c['name']} | {c['candidate_id']} | **{c['score']}** | {c['years_experience']} yrs | {mh} | {c['recommendation']} |")

        sections.extend(["", "### Match Highlights & Borderline Coaching"])
        for c in shortlist[:3]:
            sections.append(f"**{c['name']} ({c['candidate_id']}) — {c['score']}/100 ({c['recommendation']})**")
            if c["strengths"]:
                sections.append(f"- Strengths: {'; '.join(c['strengths'][:2])}")
            if c["gaps"]:
                sections.append(f"- Gaps: {'; '.join(c['gaps'][:2])}")
        if borderline := [c for c in shortlist if c["recommendation"] == "Borderline"]:
            sections.extend(["", "**Borderline Candidates — Improvement Suggestions:**"])
            for bc in borderline[:3]:
                sections.append(f"- **{bc['name']} ({bc['candidate_id']}, {bc['score']}/100):** {bc['improvement_suggestions'][0]}")

    report = "\n".join(sections).strip()
    return {
        "report": report,
        "screening_round": screening_round,
        "comparison_result": comp_result,
        "interview_questions": iq_result,
        "explanation_text": explanation,
        "messages": append_message(state, "assistant", report),
        "route_log": log_route(state, "generate_report"),
        "tools_used": tools_used,
    }


def human_feedback_node(state: MatchingState) -> dict[str, Any]:
    """Node 6: Human-in-the-loop checkpoint and conditional loop router."""
    feedback = (state.get("human_feedback") or "").strip()
    loop_count = int(state.get("loop_count") or 0)
    max_loops = int(state.get("max_loops") or 0)

    if not feedback or loop_count >= max_loops:
        return {"human_feedback": "", "next_node": "END", "awaiting_human": True, "done": not bool(feedback), "route_log": log_route(state, "human_feedback")}

    intent = detect_intent(feedback)
    if intent == "exit":
        return {"intent": "exit", "human_feedback": "", "next_node": "END", "awaiting_human": False, "done": True, "route_log": log_route(state, "human_feedback")}

    route_map = {"new_jd": "parse_jd", "refine": "extract_requirements", "search": "search_resumes"}
    return {
        "intent": intent,
        "user_query": feedback,
        "messages": append_message(state, "user", feedback),
        "next_node": route_map.get(intent, "generate_report"),
        "awaiting_human": False,
        "loop_count": loop_count + 1,
        "route_log": log_route(state, "human_feedback"),
    }


def route_from_human_feedback(state: MatchingState) -> str:
    nxt = state.get("next_node", "END")
    return nxt if nxt in {"parse_jd", "extract_requirements", "search_resumes", "generate_report"} else END
