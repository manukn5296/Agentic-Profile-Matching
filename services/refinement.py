"""Intent classification and mid-conversation requirement refinement."""

from __future__ import annotations

import copy
import re
from typing import Any

KNOWN_SKILLS = [
    "React", "TypeScript", "JavaScript", "HTML", "CSS", "Next.js", "Redux",
    "GraphQL", "Tailwind CSS", "Jest", "Cypress", "Webpack", "Vite",
    "Storybook", "Accessibility", "Web Performance", "Node.js", "REST APIs",
    "Python", "SQL", "FastAPI", "Django", "PostgreSQL", "MongoDB", "Docker",
    "Kubernetes", "AWS", "GCP", "Redis", "CI/CD", "Git", "Terraform", "Go",
    "Java", "Microservices", "Kafka", "Distributed Systems", "System Design",
    "PyTorch", "TensorFlow", "Machine Learning", "Scikit-learn", "LLMs", "RAG",
    "LangChain", "LangGraph", "NLP", "MLOps", "Spark", "Vector Databases",
    "Evaluation", "Statistics",
]


def extract_skills_from_text(text: str) -> list[str]:
    lower = text.lower()
    return [
        skill for skill in KNOWN_SKILLS
        if re.search(r"(?<![a-z0-9])" + re.escape(skill.lower()) + r"(?![a-z0-9])", lower)
    ]


def parse_years_from_query(text: str) -> float | None:
    m = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)", text, re.I)
    return float(m.group(1)) if m else None


def detect_intent(text: str) -> str:
    low = text.strip().lower()
    if not low or low in {"done", "exit", "quit", "stop", "approve", "looks good", "finish"}:
        return "exit"
    if re.search(r"\bcompare\b|side by side|head[-\s]?to[-\s]?head", low):
        return "compare"
    if re.search(r"\bwhy did\b.*\brank\b|\bwhy is\b.*\bhigher\b|\bwhy does\b.*\bout?rank\b", low):
        return "explain"
    if re.search(r"interview question|screening question|questions for", low):
        return "interview"
    if re.search(r"round\s*3|final round|hire/no[-\s]?hire|final recommend", low):
        return "round3"
    if re.search(r"round\s*2|deep analysis|second round", low):
        return "round2"
    if re.search(r"\b(add|remove|drop|require|prioritize|bump|change|update|prefer|only|adjust|must[-\s]?have|nice[-\s]?to[-\s]?have)\b", low):
        return "refine"
    if re.search(r"\b(find|search|show me|list)\b", low):
        return "search"
    if "title:" in low and ("requirements" in low or "must-have" in low):
        return "new_jd"
    if re.search(r"^(what|who|where|when|how|tell me|give me|describe|summarize)\b|\?$|cand-\d{3}", low):
        return "qa"
    return "qa"


def apply_refinement(current_reqs: dict[str, Any], feedback: str) -> tuple[dict[str, Any], list[str]]:
    """Apply natural-language requirement edits and return (updated_reqs, change_notes)."""
    reqs = copy.deepcopy(current_reqs)
    reqs.setdefault("must_have", [])
    reqs.setdefault("nice_to_have", [])
    reqs.setdefault("min_years", 0.0)
    reqs.setdefault("version", 1)

    low = feedback.lower()
    notes: list[str] = []
    mentioned_skills = extract_skills_from_text(feedback)

    if re.search(r"\b(remove|drop|without|don'?t require|no longer need)\b", low):
        removed = []
        for sk in mentioned_skills:
            for bucket in ("must_have", "nice_to_have"):
                if sk in reqs[bucket]:
                    reqs[bucket].remove(sk)
                    removed.append(sk)
        if removed:
            notes.append(f"Removed skills: {', '.join(dict.fromkeys(removed))}")
    elif re.search(r"nice[-\s]?to[-\s]?have|preferred|bonus", low) and mentioned_skills:
        for sk in mentioned_skills:
            if sk in reqs["must_have"]:
                reqs["must_have"].remove(sk)
            if sk not in reqs["nice_to_have"]:
                reqs["nice_to_have"].append(sk)
        notes.append(f"Added/moved to nice-to-have: {', '.join(mentioned_skills)}")
    elif mentioned_skills:
        for sk in mentioned_skills:
            if sk in reqs["nice_to_have"]:
                reqs["nice_to_have"].remove(sk)
            if sk not in reqs["must_have"]:
                reqs["must_have"].append(sk)
        notes.append(f"Added/promoted to must-have: {', '.join(mentioned_skills)}")

    new_years = parse_years_from_query(feedback)
    if new_years is not None and new_years != float(reqs.get("min_years") or 0.0):
        old_years = float(reqs.get("min_years") or 0.0)
        reqs["min_years"] = new_years
        notes.append(f"Updated min experience: {old_years}+ yrs -> {new_years}+ yrs")

    reqs["keywords"] = list(dict.fromkeys(reqs["must_have"] + reqs["nice_to_have"]))
    reqs["version"] = int(reqs.get("version", 1)) + 1
    return reqs, notes
