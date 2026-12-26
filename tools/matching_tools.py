"""Part A Additional Tools:
- extract_requirements(jd: str)
- compare_candidates(candidate_ids: list)
- generate_interview_questions(candidate_id: str)
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from services.refinement import extract_skills_from_text
from services.scoring import score_candidate
from tools.rag_tool import ResumeRAGIndex, get_default_index

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def call_llm(prompt: str, provider: str = "gemini", api_key: str = "", model: str = "") -> str | None:
    """Call Gemini, OpenAI, OpenRouter, or Anthropic with a user-supplied API key."""
    key = (api_key or "").strip()
    prov = (provider or "offline").lower().strip()

    if prov == "gemini":
        key = key or os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY") or ""
        if not key or key.startswith("your_"):
            return None
        try:
            from google import genai
            client = genai.Client(api_key=key)
            resp = client.models.generate_content(model=model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), contents=prompt)
            return (resp.text or "").strip()
        except Exception:
            return None

    if prov == "openai" and key:
        try:
            import requests
            r = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={"model": model or "gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "temperature": 0.2},
                timeout=30,
            )
            if r.ok:
                return (r.json()["choices"][0]["message"]["content"] or "").strip()
        except Exception:
            return None

    if prov == "openrouter" and key:
        try:
            import requests
            r = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={"model": model or "openai/gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "temperature": 0.2},
                timeout=30,
            )
            if r.ok:
                return (r.json()["choices"][0]["message"]["content"] or "").strip()
        except Exception:
            return None

    if prov == "anthropic" and key:
        try:
            import requests
            r = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": key, "anthropic-version": "2023-06-01", "Content-Type": "application/json"},
                json={"model": model or "claude-3-5-haiku-latest", "max_tokens": 1024, "messages": [{"role": "user", "content": prompt}]},
                timeout=30,
            )
            if r.ok:
                return (r.json()["content"][0]["text"] or "").strip()
        except Exception:
            return None

    return None


def _normalize_skill_list(raw_items: Any) -> list[str]:
    """Ensure LLM-returned skill lists contain atomic skill tokens, not full sentences."""
    if not isinstance(raw_items, list):
        return []
    cleaned: list[str] = []
    for item in raw_items:
        text = str(item or "").strip()
        if not text:
            continue
        # If the LLM returned a sentence/phrase, extract canonical skills from it
        if len(text.split()) > 3 or "," in text or " and " in text.lower() or " or " in text.lower():
            extracted = extract_skills_from_text(text)
            if extracted:
                cleaned.extend(extracted)
            # Drop verbose non-skill sentences (e.g. "4+ years of full stack engineering experience")
        else:
            extracted = extract_skills_from_text(text)
            cleaned.extend(extracted if extracted else [text])
    return list(dict.fromkeys(cleaned))


def extract_requirements(
    jd: str,
    use_llm: bool = False,
    provider: str = "gemini",
    api_key: str = "",
    model: str = "",
) -> dict[str, Any]:
    """Parse a job description into must-have vs nice-to-have requirements."""
    if use_llm or (provider and provider.lower() != "offline" and api_key.strip()):
        prompt = (
            "Extract structured requirements from this job description as JSON with keys: "
            "role_title (str), location (str), min_years (float), "
            "must_have (list[str] of SHORT atomic skill/tool names ONLY like 'Python', 'React', 'SQL' — NEVER full sentences), "
            "nice_to_have (list[str] of SHORT atomic skill/tool names ONLY — NEVER full sentences), "
            "keywords (list[str]). Return ONLY valid JSON.\n\n"
            f"{jd}"
        )
        raw_text = call_llm(prompt, provider=provider, api_key=api_key, model=model)
        if raw_text:
            try:
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.I)
                parsed = json.loads(raw)
                if isinstance(parsed, dict) and parsed.get("must_have") is not None:
                    must_norm = _normalize_skill_list(parsed.get("must_have", []))
                    nice_norm = [s for s in _normalize_skill_list(parsed.get("nice_to_have", [])) if s not in must_norm]
                    # Safety fallback if normalization yields nothing
                    if not must_norm and not nice_norm:
                        must_norm = extract_skills_from_text(jd)
                    return {
                        "role_title": parsed.get("role_title") or "Software Engineer",
                        "location": parsed.get("location") or "Any",
                        "min_years": float(parsed.get("min_years") or 0.0),
                        "must_have": must_norm,
                        "nice_to_have": nice_norm,
                        "keywords": list(dict.fromkeys(must_norm + nice_norm)),
                    }
            except Exception:
                pass

    role_title, location, min_years = "Software Engineer", "Remote / Flexible", 0.0
    must_block, nice_block = [], []
    mode = "general"

    for line in jd.splitlines():
        s = line.strip()
        low = s.lower()
        if low.startswith("title:"):
            role_title = s.split(":", 1)[1].strip()
        elif low.startswith("location:"):
            location = s.split(":", 1)[1].strip()
        elif low.startswith("experience:"):
            if m := re.search(r"(\d+(?:\.\d+)?)", s):
                min_years = float(m.group(1))
        elif re.search(r"must[-\s]?have|required|requirements|minimum qualifications", low):
            mode = "must"
        elif re.search(r"nice[-\s]?to[-\s]?have|preferred|bonus|plus", low):
            mode = "nice"
        elif low.startswith(("about the role", "responsibilities")):
            mode = "general"
        elif mode == "must":
            must_block.append(line)
        elif mode == "nice":
            nice_block.append(line)

    if min_years == 0.0 and (m := re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*years", jd, re.I)):
        min_years = float(m.group(1))

    must_have = extract_skills_from_text("\n".join(must_block))
    nice_to_have = [s for s in extract_skills_from_text("\n".join(nice_block)) if s not in must_have]
    if not must_have and not nice_to_have:
        must_have = extract_skills_from_text(jd)

    return {
        "role_title": role_title,
        "location": location,
        "min_years": min_years,
        "must_have": must_have,
        "nice_to_have": nice_to_have,
        "keywords": list(dict.fromkeys(must_have + nice_to_have)),
    }


def compare_candidates(
    candidate_ids: list[str],
    requirements: dict[str, Any] | None = None,
    index: ResumeRAGIndex | None = None,
) -> dict[str, Any]:
    """Perform a head-to-head comparison of 2 or more candidates."""
    idx = index or get_default_index()
    reqs = requirements or {"role_title": "Target Role", "must_have": [], "nice_to_have": [], "min_years": 0.0}
    query_str = " ".join(reqs.get("must_have", []) + reqs.get("nice_to_have", [])) or reqs.get("role_title", "")
    rag_hits = {r["candidate_id"]: r["rag_similarity"] for r in idx.search(query_str, top_k=len(idx.candidates))}

    compared, missing_ids = [], []
    for cid in candidate_ids:
        profile = idx.get_candidate(cid)
        if not profile:
            missing_ids.append(cid)
            continue
        compared.append(score_candidate(profile, reqs, rag_similarity=rag_hits.get(profile["candidate_id"], 0.0)))

    compared.sort(key=lambda c: -c["score"])
    leader = compared[0] if compared else None
    summary = (
        f"{leader['name']} ({leader['candidate_id']}) leads with {leader['score']}/100, "
        f"ahead of {compared[1]['name']} ({compared[1]['score']}/100) by {round(leader['score'] - compared[1]['score'], 1)} points."
        if len(compared) >= 2
        else f"Only one valid candidate found: {leader['name']} ({leader['score']}/100)."
        if leader
        else ""
    )
    return {"compared": compared, "missing_ids": missing_ids, "leader": leader["candidate_id"] if leader else None, "summary": summary}


def generate_interview_questions(
    candidate_id: str,
    requirements: dict[str, Any] | None = None,
    index: ResumeRAGIndex | None = None,
    provider: str = "offline",
    api_key: str = "",
    model: str = "",
) -> dict[str, Any]:
    """Generate tailored screening questions grounded in a candidate's actual projects, strengths, and gaps."""
    idx = index or get_default_index()
    profile = idx.get_candidate(candidate_id)
    if not profile:
        return {"error": f"Candidate not found: {candidate_id}", "questions": []}

    reqs = requirements or {"role_title": profile["title"], "must_have": profile["skills"][:4], "nice_to_have": [], "min_years": 0.0}
    scored = score_candidate(profile, reqs, rag_similarity=0.5)

    # Try LLM-tailored project-specific questions when a provider + API key are set
    if provider and provider.lower() != "offline" and api_key.strip():
        prompt = (
            "You are a senior technical interviewer. Generate 6 tailored screening interview questions "
            "grounded in this candidate's ACTUAL experience, projects, strengths, and skill gaps for the role below.\n"
            "Return ONLY valid JSON: a list of objects each with keys: category, target, question.\n\n"
            f"Role: {reqs.get('role_title', 'Target Role')}\n"
            f"Must-have: {', '.join(reqs.get('must_have', []))}\n"
            f"Nice-to-have: {', '.join(reqs.get('nice_to_have', []))}\n\n"
            f"Candidate: {profile['name']} ({profile['title']}, {profile['years_experience']} yrs)\n"
            f"Skills: {', '.join(profile.get('skills', []))}\n"
            f"Matched must-haves: {', '.join(scored['must_matched'])}\n"
            f"Missing skills: {', '.join(scored['must_missing'] + scored['nice_missing'])}\n"
            f"Experience:\n{profile.get('experience_text', '')[:1200]}\n"
            f"Projects:\n{profile.get('projects_text', '')[:800]}"
        )
        raw_text = call_llm(prompt, provider=provider, api_key=api_key, model=model)
        if raw_text:
            try:
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.I)
                parsed = json.loads(raw)
                if isinstance(parsed, list) and parsed and all(isinstance(q, dict) and q.get("question") for q in parsed):
                    return {
                        "candidate_id": profile["candidate_id"],
                        "name": profile["name"],
                        "title": profile["title"],
                        "score": scored["score"],
                        "recommendation": scored["recommendation"],
                        "questions": [
                            {
                                "category": str(q.get("category", "Technical Screening")),
                                "target": str(q.get("target", reqs.get("role_title", "Role"))),
                                "question": str(q["question"]),
                            }
                            for q in parsed[:8]
                        ],
                        "source": f"llm:{provider}",
                    }
            except Exception:
                pass

    questions = [
        {
            "category": "Technical Deep-Dive (Strength)",
            "target": skill,
            "question": f"You list {skill} on your resume. Walk through the most complex production decision you made using {skill}, including trade-offs and measurable outcomes.",
        }
        for skill in scored["must_matched"][:2]
    ] + [
        {
            "category": "Gap Assessment",
            "target": gap_skill,
            "question": f"This role benefits from {gap_skill}, which isn't prominently listed on your profile. What adjacent tools have you used, and how would you ramp up in your first 30 days?",
        }
        for gap_skill in (scored["must_missing"] + scored["nice_missing"])[:2]
    ] + [
        {
            "category": "System Design / Practical Scenario",
            "target": reqs.get("role_title", "this role"),
            "question": f"Design a scalable, testable solution for a high-traffic feature relevant to {reqs.get('role_title', 'this role')}. How would you ensure performance, observability, and maintainability?",
        },
        {
            "category": "Collaboration & Ownership",
            "target": "Team Impact",
            "question": f"With {profile['years_experience']} years of experience, describe a time you disagreed with a product or technical decision. How did you resolve it and keep the team aligned?",
        },
    ]

    return {
        "candidate_id": profile["candidate_id"],
        "name": profile["name"],
        "title": profile["title"],
        "score": scored["score"],
        "recommendation": scored["recommendation"],
        "questions": questions,
    }
