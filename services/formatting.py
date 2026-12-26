"""Markdown report formatters for comparison, explanations, and interview questions."""

from __future__ import annotations

from typing import Any

from services.scoring import score_candidate
from tools.matching_tools import call_llm
from tools.rag_tool import ResumeRAGIndex


def explain_pair(
    name_a: str,
    name_b: str,
    requirements: dict[str, Any],
    index: ResumeRAGIndex,
    shortlist: list[dict[str, Any]],
) -> str:
    """Explain precisely why candidate A ranked higher or lower than candidate B."""
    cand_a = index.get_candidate(name_a)
    cand_b = index.get_candidate(name_b)
    if not cand_a or not cand_b:
        missing = name_a if not cand_a else name_b
        return f"Could not find candidate matching '{missing}' in the 100-resume pool."

    rank_lookup = {c["candidate_id"]: i + 1 for i, c in enumerate(shortlist)}
    query_str = " ".join(requirements.get("must_have", []) + requirements.get("nice_to_have", []))
    rag_map = {r["candidate_id"]: r["rag_similarity"] for r in index.search(query_str, top_k=len(index.candidates))}

    sa = score_candidate(cand_a, requirements, rag_similarity=rag_map.get(cand_a["candidate_id"], 0.0))
    sb = score_candidate(cand_b, requirements, rag_similarity=rag_map.get(cand_b["candidate_id"], 0.0))

    higher, lower = (sa, sb) if sa["score"] >= sb["score"] else (sb, sa)
    diff = round(higher["score"] - lower["score"], 1)
    h_rank, l_rank = rank_lookup.get(higher["candidate_id"]), rank_lookup.get(lower["candidate_id"])
    rank_note = f" (Rank #{h_rank} vs Rank #{l_rank})" if h_rank and l_rank else ""

    lines = [
        f"### Why {higher['name']} ranked higher than {lower['name']}{rank_note}",
        f"**Overall Score:** {higher['name']} **{higher['score']}/100** vs {lower['name']} **{lower['score']}/100** (+{diff} pts)",
        "",
        f"| Factor | {higher['name']} | {lower['name']} | Delta |",
        "|---|---:|---:|---:|",
    ]
    for label, key in [
        ("Must-Have Skills (50%)", "must_have"),
        ("Nice-to-Have Skills (20%)", "nice_to_have"),
        ("Experience (20%)", "experience"),
        ("Semantic Fit (10%)", "semantic_fit"),
    ]:
        va, vb = higher["breakdown"][key], lower["breakdown"][key]
        lines.append(f"| {label} | {va} | {vb} | {round(va - vb, 1):+} |")

    lines.append("")
    lines.append("**Key Differentiators:**")
    for label, items in [
        (f"{higher['name']} covers additional must-have skill(s)", [s for s in higher["must_matched"] if s not in lower["must_matched"]]),
        (f"{lower['name']} covers must-have skill(s) {higher['name']} lacks", [s for s in lower["must_matched"] if s not in higher["must_matched"]]),
        (f"{higher['name']} has extra nice-to-have skill(s)", [s for s in higher["nice_matched"] if s not in lower["nice_matched"]]),
        (f"{lower['name']} brings unique nice-to-have skill(s)", [s for s in lower["nice_matched"] if s not in higher["nice_matched"]]),
    ]:
        if items:
            lines.append(f"- {label}: **{', '.join(items)}**")

    if higher["years_experience"] != lower["years_experience"]:
        lines.append(
            f"- Experience: {higher['name']} has **{higher['years_experience']} yrs** vs "
            f"{lower['name']}'s **{lower['years_experience']} yrs**"
        )
    if lower["recommendation"] in {"Borderline", "Hire"} and lower["improvement_suggestions"]:
        lines.extend(["", f"**How {lower['name']} could close the gap:** {lower['improvement_suggestions'][0]}"])

    return "\n".join(lines)


def format_comparison_markdown(comp: dict[str, Any]) -> str:
    compared = comp.get("compared") or []
    if not compared:
        return "No matching candidates found for comparison."

    lines = [
        "### Head-to-Head Candidate Comparison",
        f"**Summary:** {comp.get('summary', '')}",
        "",
        "| Metric | " + " | ".join(f"{c['name']} ({c['candidate_id']})" for c in compared) + " |",
        "|---|" + "|".join("---" for _ in compared) + "|",
        "| **Match Score** | " + " | ".join(f"**{c['score']}/100**" for c in compared) + " |",
        "| **Recommendation** | " + " | ".join(c["recommendation"] for c in compared) + " |",
        "| **Experience** | " + " | ".join(f"{c['years_experience']} yrs" for c in compared) + " |",
        "| **Location** | " + " | ".join(c["location"] for c in compared) + " |",
        "| **Must-Have Score** | " + " | ".join(f"{c['breakdown']['must_have']}" for c in compared) + " |",
        "| **Nice-to-Have Score** | " + " | ".join(f"{c['breakdown']['nice_to_have']}" for c in compared) + " |",
        "| **Matched Must-Haves** | " + " | ".join(", ".join(c["must_matched"]) or "None" for c in compared) + " |",
        "| **Missing Must-Haves** | " + " | ".join(", ".join(c["must_missing"]) or "None" for c in compared) + " |",
        "| **Matched Nice-to-Haves** | " + " | ".join(", ".join(c["nice_matched"]) or "None" for c in compared) + " |",
    ]
    return "\n".join(lines)


def format_interview_markdown(iq: dict[str, Any]) -> str:
    if iq.get("error"):
        return iq["error"]
    source_tag = f" | **Generated by:** `{iq['source']}`" if iq.get("source") else ""
    lines = [
        f"### Screening Interview Questions — {iq['name']} ({iq['candidate_id']})",
        f"**Role Fit:** {iq['score']}/100 ({iq['recommendation']}) | **Title:** {iq['title']}{source_tag}",
        "",
    ]
    for i, q in enumerate(iq.get("questions", []), start=1):
        lines.append(f"{i}. **[{q['category']} — {q['target']}]** {q['question']}")
    return "\n".join(lines)


def answer_candidate_question(
    question: str,
    index: ResumeRAGIndex,
    shortlist: list[dict[str, Any]],
    requirements: dict[str, Any] | None = None,
) -> str:
    """Answer natural-language questions about a specific candidate (e.g. 'what is Caleb Diaz role')."""
    low = question.lower()
    # Try matching CAND-XXX first, then full name, then unique first/last name
    target = None
    import re
    if m := re.search(r"cand-\d{3}", low, re.I):
        target = index.get_candidate(m.group(0))
    if not target:
        for cand in index.candidates.values():
            if cand["name"].lower() in low:
                target = cand
                break
    if not target:
        for cand in shortlist:
            first = cand["name"].split()[0].lower()
            if re.search(r"\b" + re.escape(first) + r"\b", low):
                target = index.get_candidate(cand["candidate_id"])
                break

    if not target:
        # Handle shortlist / pool superlative queries deterministically (e.g. "most experienced candidate")
        pool = shortlist if shortlist else list(index.candidates.values())
        if re.search(r"most experienced|highest experience|max experience|longest experience", low) and pool:
            best_short = max(pool, key=lambda c: float(c.get("years_experience") or 0.0))
            best_pool = max(index.candidates.values(), key=lambda c: float(c.get("years_experience") or 0.0))
            lines = [
                f"### Most Experienced Candidate",
                f"- **In current shortlist:** **{best_short['name']} ({best_short['candidate_id']})** — "
                f"**{best_short['years_experience']} years** | {best_short.get('title', 'N/A')}"
                + (f" | Score: {best_short['score']}/100 ({best_short['recommendation']})" if "score" in best_short else ""),
            ]
            if best_pool["candidate_id"] != best_short["candidate_id"]:
                lines.append(
                    f"- **Across all {len(index.candidates)} resumes:** **{best_pool['name']} ({best_pool['candidate_id']})** — "
                    f"**{best_pool['years_experience']} years** | {best_pool.get('title', 'N/A')}"
                )
            else:
                lines.append(f"- Also the most experienced across all **{len(index.candidates)}** resumes.")
            return "\n".join(lines)

        if re.search(r"least experienced|lowest experience|most junior|fewer years|youngest", low) and pool:
            low_short = min(pool, key=lambda c: float(c.get("years_experience") or 0.0))
            return (
                f"### Least Experienced Candidate in Shortlist\n"
                f"- **{low_short['name']} ({low_short['candidate_id']})** — "
                f"**{low_short['years_experience']} years** | {low_short.get('title', 'N/A')}"
                + (f" | Score: {low_short['score']}/100" if "score" in low_short else "")
            )

        if re.search(r"highest score|best match|top candidate|top match|#1|number 1", low) and shortlist:
            top = shortlist[0]
            return (
                f"### Top Match\n"
                f"- **{top['name']} ({top['candidate_id']})** — **{top['score']}/100 ({top['recommendation']})**\n"
                f"- **Role:** {top.get('title', 'N/A')} | **Experience:** {top['years_experience']} years\n"
                f"- **Matched Must-Haves:** {', '.join(top.get('must_matched', [])) or 'None'}"
            )

        return (
            "I couldn't identify a specific candidate in your question. "
            "Try asking with a name or ID (e.g. *'What is Caleb Diaz's role?'* or *'Tell me about CAND-033'*), "
            "a shortlist question (e.g. *'Who is the most experienced candidate?'* or *'Who has the highest score?'*), "
            "or a command like *'Compare top 3 side by side'* or *'Add GraphQL as must-have'*."
        )

    short_entry = next((c for c in shortlist if c["candidate_id"] == target["candidate_id"]), None)
    rank_idx = next((i + 1 for i, c in enumerate(shortlist) if c["candidate_id"] == target["candidate_id"]), None)

    score_line = (
        f"**Rank:** #{rank_idx} | **Score:** {short_entry['score']}/100 ({short_entry['recommendation']})"
        if short_entry and rank_idx
        else f"**Track:** {target.get('track', 'N/A')}"
    )

    lines = [
        f"### {target['name']} ({target['candidate_id']})",
        f"- **Role / Title:** {target.get('title') or 'Not specified'}",
        f"- {score_line}",
        f"- **Experience:** {target.get('years_experience', 0)} years",
        f"- **Location:** {target.get('location') or 'Not specified'}",
        f"- **Education:** {target.get('education') or 'Not specified'}",
    ]
    if target.get("email"):
        lines.append(f"- **Email:** {target['email']}")
    if target.get("skills"):
        lines.append(f"- **Skills:** {', '.join(target['skills'])}")
    if target.get("certifications"):
        lines.append(f"- **Certifications:** {', '.join(target['certifications'])}")
    if target.get("summary"):
        lines.extend(["", f"**Summary:** {target['summary']}"])
    if short_entry:
        if short_entry.get("strengths"):
            lines.append(f"\n**Strengths:** {'; '.join(short_entry['strengths'])}")
        if short_entry.get("gaps"):
            lines.append(f"**Gaps:** {'; '.join(short_entry['gaps'])}")
    return "\n".join(lines)


def _find_mentioned_candidate(question: str, index: ResumeRAGIndex, shortlist: list[dict[str, Any]]) -> dict[str, Any] | None:
    import re
    low = question.lower()
    if m := re.search(r"cand-\d{3}", low, re.I):
        if cand := index.get_candidate(m.group(0)):
            return cand
    for cand in index.candidates.values():
        if cand["name"].lower() in low:
            return cand
    for cand in shortlist:
        first = cand["name"].split()[0].lower()
        if re.search(r"\b" + re.escape(first) + r"\b", low):
            return index.get_candidate(cand["candidate_id"])
    return None


def llm_answer_question(
    question: str,
    index: ResumeRAGIndex,
    shortlist: list[dict[str, Any]],
    requirements: dict[str, Any] | None = None,
    provider: str = "offline",
    api_key: str = "",
    model: str = "",
) -> str:
    """Answer free-form Q&A grounded in candidate resume(s) using the configured LLM, with offline fallback."""
    if provider and provider.lower() != "offline" and api_key.strip():
        target = _find_mentioned_candidate(question, index, shortlist)
        reqs = requirements or {}
        if target:
            short_entry = next((c for c in shortlist if c["candidate_id"] == target["candidate_id"]), None)
            score_ctx = f"Current Match Score: {short_entry['score']}/100 ({short_entry['recommendation']})" if short_entry else "Not in current top shortlist"
            context = (
                f"Role: {reqs.get('role_title', 'Target Role')}\n"
                f"Must-have: {', '.join(reqs.get('must_have', []))}\n"
                f"Nice-to-have: {', '.join(reqs.get('nice_to_have', []))}\n"
                f"{score_ctx}\n\n"
                f"FULL RESUME:\n{target.get('raw_text', '')[:3000]}"
            )
        else:
            summary_rows = [
                f"- #{i} {c['name']} ({c['candidate_id']}): {c['title']}, {c['years_experience']} yrs, "
                f"score {c['score']}/100 ({c['recommendation']}), skills: {', '.join(c['skills'][:8])}"
                for i, c in enumerate(shortlist[:10], start=1)
            ]
            context = (
                f"Role: {reqs.get('role_title', 'Target Role')}\n"
                f"Must-have: {', '.join(reqs.get('must_have', []))}\n"
                f"Nice-to-have: {', '.join(reqs.get('nice_to_have', []))}\n\n"
                "CURRENT SHORTLIST:\n" + "\n".join(summary_rows)
            )

        prompt = (
            "You are a precise recruiting assistant. Answer the user's question using ONLY the grounded "
            "resume/shortlist data below. Do NOT invent facts not present in the context. "
            "Use clean concise Markdown.\n\n"
            f"CONTEXT:\n{context}\n\n"
            f"USER QUESTION: {question}"
        )
        ans = call_llm(prompt, provider=provider, api_key=api_key, model=model)
        if ans:
            return ans

    return answer_candidate_question(question, index, shortlist, requirements=requirements)


def llm_executive_summary(
    round_num: int,
    items: list[dict[str, Any]],
    requirements: dict[str, Any] | None = None,
    provider: str = "offline",
    api_key: str = "",
    model: str = "",
) -> str:
    """Generate a concise executive narrative summary for Round 2 or Round 3 when an LLM is configured."""
    if not (provider and provider.lower() != "offline" and api_key.strip()) or not items:
        return ""

    reqs = requirements or {}
    label = "Round 2 Deep Analysis" if round_num == 2 else "Round 3 Final Hire / No-Hire Memo"
    rows = "\n".join(
        f"- #{x['rank']} {x['name']} ({x['candidate_id']}): score {x['score']}/100, "
        f"{x.get('decision') or x.get('readiness', '')} — "
        f"{x.get('rationale') or ('; '.join(x.get('risk_flags', [])) or 'No major risk flags')}"
        for x in items[:10]
    )
    prompt = (
        f"Write a crisp 3-5 sentence executive recruiting summary for **{label}** based ONLY on the data below. "
        "Highlight top finalists, common skill gaps/risks, and recommended next hiring action. "
        "Do NOT invent any candidate facts.\n\n"
        f"Role: {reqs.get('role_title', 'Target Role')}\n"
        f"Must-have: {', '.join(reqs.get('must_have', []))}\n"
        f"Min experience: {reqs.get('min_years', 0)}+ yrs\n\n"
        f"CANDIDATES:\n{rows}"
    )
    summary = call_llm(prompt, provider=provider, api_key=api_key, model=model)
    return f"### Executive Summary\n{summary}\n" if summary else ""
