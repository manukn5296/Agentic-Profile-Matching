"""Candidate scoring, rank-change diffing, and multi-round screening builders."""

from __future__ import annotations

from typing import Any


def score_candidate(
    profile: dict[str, Any],
    requirements: dict[str, Any],
    rag_similarity: float = 0.0,
    weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Compute a transparent, explainable 0-100 match score for a candidate."""
    w = weights or {
        "must_have": 0.50,
        "nice_to_have": 0.20,
        "experience": 0.20,
        "semantic_fit": 0.10,
    }

    must_have = requirements.get("must_have") or []
    nice_to_have = requirements.get("nice_to_have") or []
    min_years = float(requirements.get("min_years") or 0.0)

    cand_skills_lower = {s.lower() for s in profile.get("skills", [])}
    raw_lower = profile.get("raw_text", "").lower()

    def has_skill(skill: str) -> bool:
        sl = skill.lower()
        return sl in cand_skills_lower or sl in raw_lower

    must_matched = [s for s in must_have if has_skill(s)]
    must_missing = [s for s in must_have if not has_skill(s)]
    nice_matched = [s for s in nice_to_have if has_skill(s)]
    nice_missing = [s for s in nice_to_have if not has_skill(s)]

    must_score = (len(must_matched) / len(must_have) * 100.0) if must_have else 75.0
    nice_score = (len(nice_matched) / len(nice_to_have) * 100.0) if nice_to_have else 60.0

    years = float(profile.get("years_experience") or 0.0)
    if min_years <= 0:
        exp_score = min(100.0, 60.0 + years * 5.0)
    elif years >= min_years:
        exp_score = min(100.0, 82.0 + min(4.0, years - min_years) * 4.5)
    else:
        exp_score = max(10.0, (years / min_years) * 78.0)

    sem_score = min(100.0, max(0.0, rag_similarity * 100.0))
    total = round(
        w["must_have"] * must_score
        + w["nice_to_have"] * nice_score
        + w["experience"] * exp_score
        + w["semantic_fit"] * sem_score,
        1,
    )

    strengths: list[str] = []
    if must_matched:
        strengths.append(f"Matches {len(must_matched)}/{len(must_have)} must-have skills: {', '.join(must_matched)}")
    if nice_matched:
        strengths.append(f"Brings nice-to-have skills: {', '.join(nice_matched)}")
    if min_years > 0 and years >= min_years:
        strengths.append(f"Exceeds/meets experience bar ({years} yrs vs {min_years}+ yrs required, +{round(years - min_years, 1)} yrs)")
    elif years >= 4.0:
        strengths.append(f"Strong overall experience ({years} years)")
    if profile.get("certifications"):
        strengths.append(f"Holds certification: {', '.join(profile['certifications'])}")

    gaps: list[str] = []
    if must_missing:
        gaps.append(f"Missing must-have skills: {', '.join(must_missing)}")
    if nice_missing:
        gaps.append(f"Missing nice-to-have skills: {', '.join(nice_missing[:4])}")
    if min_years > 0 and years < min_years:
        gaps.append(f"Below experience threshold ({years} yrs vs {min_years}+ yrs required)")

    suggestions: list[str] = []
    if must_missing:
        suggestions.append(f"Build demonstrable project experience with {', '.join(must_missing[:3])} and highlight it in resume.")
    if nice_missing:
        suggestions.append(f"Add exposure to {', '.join(nice_missing[:2])} to stand out above competing finalists.")
    if min_years > 0 and years < min_years:
        suggestions.append(f"Emphasize high-impact ownership and senior-level scope to offset {round(min_years - years, 1)} yr gap.")
    if not suggestions:
        suggestions.append("Quantify business impact (latency, revenue, reliability) during technical interviews.")

    tier = (
        "Strong Hire" if total >= 80 and not must_missing
        else "Hire" if total >= 68 and len(must_missing) <= 1
        else "Borderline" if total >= 55
        else "No-Hire"
    )

    return {
        "candidate_id": profile["candidate_id"],
        "name": profile["name"],
        "title": profile["title"],
        "location": profile["location"],
        "years_experience": years,
        "education": profile.get("education", ""),
        "skills": profile.get("skills", []),
        "certifications": profile.get("certifications", []),
        "summary": profile.get("summary", ""),
        "source_path": profile.get("source_path", ""),
        "score": total,
        "breakdown": {
            "must_have": round(must_score, 1),
            "nice_to_have": round(nice_score, 1),
            "experience": round(exp_score, 1),
            "semantic_fit": round(sem_score, 1),
        },
        "must_matched": must_matched,
        "must_missing": must_missing,
        "nice_matched": nice_matched,
        "nice_missing": nice_missing,
        "strengths": strengths,
        "gaps": gaps,
        "improvement_suggestions": suggestions,
        "recommendation": tier,
        "reasoning": (
            f"Score {total}/100 ({tier}): must-have={round(must_score, 1)}, "
            f"nice-to-have={round(nice_score, 1)}, experience={round(exp_score, 1)}, "
            f"semantic={round(sem_score, 1)}."
        ),
    }


def compute_rank_changes(
    prev_shortlist: list[dict[str, Any]],
    new_shortlist: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Compare previous vs new shortlist orderings and return rank deltas."""
    if not prev_shortlist:
        return []
    prev_map = {c["candidate_id"]: (i + 1, c["score"]) for i, c in enumerate(prev_shortlist)}
    changes: list[dict[str, Any]] = []
    for new_rank, cand in enumerate(new_shortlist, start=1):
        cid = cand["candidate_id"]
        if cid in prev_map:
            old_rank, old_score = prev_map[cid]
            rank_delta = old_rank - new_rank
            status = f"UP +{rank_delta}" if rank_delta > 0 else f"DOWN {rank_delta}" if rank_delta < 0 else "SAME"
            changes.append(
                {
                    "candidate_id": cid,
                    "name": cand["name"],
                    "old_rank": old_rank,
                    "new_rank": new_rank,
                    "rank_delta": rank_delta,
                    "old_score": old_score,
                    "new_score": cand["score"],
                    "score_delta": round(cand["score"] - old_score, 1),
                    "status": status,
                }
            )
        else:
            changes.append(
                {
                    "candidate_id": cid,
                    "name": cand["name"],
                    "old_rank": None,
                    "new_rank": new_rank,
                    "rank_delta": None,
                    "old_score": None,
                    "new_score": cand["score"],
                    "score_delta": None,
                    "status": "NEW IN TOP 10",
                }
            )
    return changes


def build_deep_analysis(shortlist: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Round 2: Deep analysis of top 10 candidates with risk flags and coaching."""
    analysis: list[dict[str, Any]] = []
    for rank, cand in enumerate(shortlist[:10], start=1):
        risk_flags: list[str] = []
        if cand["must_missing"]:
            risk_flags.append(f"Core skill gap ({', '.join(cand['must_missing'])})")
        if cand["breakdown"]["experience"] < 78:
            risk_flags.append("Below target years of experience")
        if cand["breakdown"]["semantic_fit"] < 35:
            risk_flags.append("Lower contextual overlap with JD wording")

        readiness = (
            "Ready for Final Loop" if cand["score"] >= 75 and not cand["must_missing"]
            else "Technical Screen Recommended" if cand["score"] >= 62
            else "Borderline — Needs Targeted Probing" if cand["score"] >= 50
            else "Do Not Advance"
        )
        analysis.append(
            {
                "rank": rank,
                "candidate_id": cand["candidate_id"],
                "name": cand["name"],
                "score": cand["score"],
                "readiness": readiness,
                "strengths": cand["strengths"],
                "gaps": cand["gaps"],
                "risk_flags": risk_flags,
                "improvement_suggestions": cand["improvement_suggestions"],
            }
        )
    return analysis


def build_final_recommendations(shortlist: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Round 3: Final Hire / No-Hire decisions for shortlisted candidates."""
    decisions: list[dict[str, Any]] = []
    for rank, cand in enumerate(shortlist[:10], start=1):
        rec = cand["recommendation"]
        rationale = (
            f"Strong overall match ({cand['score']}/100) with complete must-have coverage."
            if rec == "Strong Hire"
            else f"Solid fit ({cand['score']}/100); minor gaps addressable in onboarding."
            if rec == "Hire"
            else f"Borderline ({cand['score']}/100); consider if candidate shows strong growth signals. "
            f"Suggestion: {cand['improvement_suggestions'][0]}"
            if rec == "Borderline"
            else f"Insufficient alignment ({cand['score']}/100) for current role requirements."
        )
        decisions.append(
            {
                "rank": rank,
                "candidate_id": cand["candidate_id"],
                "name": cand["name"],
                "score": cand["score"],
                "decision": rec,
                "rationale": rationale,
            }
        )
    return decisions
