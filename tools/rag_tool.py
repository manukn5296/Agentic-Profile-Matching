"""Milestone 2: Hybrid RAG Search Tool over the 100-resume corpus."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

from tools.fs_tools import DATA_DIR, list_files, parse_resume_text, read_file

STOPWORDS = {
    "a", "an", "the", "and", "or", "in", "on", "at", "to", "for", "of", "with",
    "by", "from", "as", "is", "are", "was", "were", "be", "been", "being",
    "this", "that", "these", "those", "it", "its", "we", "our", "you", "your",
    "years", "year", "experience", "strong", "solid", "knowledge", "proficiency",
    "plus", "using", "built", "worked", "team", "teams", "find", "me", "candidates",
    "candidate", "match", "matching", "role", "about", "looking", "will",
}


def tokenize(text: str) -> list[str]:
    """Tokenize text while preserving tech tokens like c++, node.js, next.js, ci/cd."""
    raw = re.findall(r"[a-zA-Z0-9][a-zA-Z0-9\+\#\./-]*", text.lower())
    return [t for tok in raw if (t := tok.strip(".-/")) and t not in STOPWORDS and len(t) >= 2]


class ResumeRAGIndex:
    """In-memory hybrid TF-IDF + metadata RAG index for candidate resumes."""

    def __init__(self, resumes_dir: str = "data/resumes", items: list[dict[str, str]] | None = None) -> None:
        self.resumes_dir = resumes_dir
        self.candidates: dict[str, dict[str, Any]] = {}
        self.chunks: list[dict[str, Any]] = []
        self.idf: dict[str, float] = {}
        self.chunk_vectors: list[dict[str, float]] = []
        self._build_index(items=items)

    def _build_index(self, items: list[dict[str, str]] | None = None) -> None:
        self.candidates.clear()
        self.chunks.clear()

        sources = (
            items
            if items is not None
            else [
                {"source_path": meta["path"], "text": read_file(meta["path"]), "fallback_id": Path(meta["path"]).stem}
                for meta in list_files(self.resumes_dir, extension=".txt")
            ]
        )

        for idx, item in enumerate(sources, start=1):
            text = item["text"]
            source_path = item["source_path"]
            profile = parse_resume_text(text, source_path=source_path)
            if not profile.get("candidate_id") or profile["candidate_id"] == Path(source_path).stem:
                profile["candidate_id"] = item.get("fallback_id") or f"UPL-{idx:03d}"
            if profile.get("name") == "Unknown":
                profile["name"] = Path(source_path).stem.replace("_", " ").replace("-", " ").title()
            if not profile.get("skills"):
                # Infer skills from free-form uploaded resumes
                from services.refinement import extract_skills_from_text
                inferred = extract_skills_from_text(text)
                profile["skills"] = inferred
                profile["skills_lower"] = [s.lower() for s in inferred]
            if not profile.get("years_experience"):
                from services.refinement import parse_years_from_query
                yrs = parse_years_from_query(text)
                if yrs is not None:
                    profile["years_experience"] = yrs
            if not profile.get("summary"):
                profile["summary"] = " ".join(text.split())[:320]
            if not profile.get("experience_text"):
                profile["experience_text"] = text[:2000]

            cid = profile["candidate_id"]
            self.candidates[cid] = profile

            for sec_name, content in [
                ("summary", f"{profile['title']}. {profile['summary']}"),
                ("skills", f"Skills: {', '.join(profile['skills'])}"),
                ("experience", profile["experience_text"]),
                ("projects", profile["projects_text"]),
            ]:
                if content.strip():
                    self.chunks.append(
                        {"candidate_id": cid, "section": sec_name, "text": content.strip(), "tokens": tokenize(content)}
                    )

        doc_count = max(1, len(self.chunks))
        df: Counter[str] = Counter()
        for ch in self.chunks:
            df.update(set(ch["tokens"]))
        self.idf = {tok: math.log((doc_count + 1) / (freq + 1)) + 1.0 for tok, freq in df.items()}

        self.chunk_vectors = []
        for ch in self.chunks:
            tf = Counter(ch["tokens"])
            vec = {tok: (1.0 + math.log(cnt)) * self.idf.get(tok, 1.0) for tok, cnt in tf.items()}
            norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
            self.chunk_vectors.append({k: v / norm for k, v in vec.items()})

    def save_index_summary(self, path: Path | None = None) -> str:
        target = path or (DATA_DIR / "rag_index_meta.json")
        payload = {
            "resumes_dir": self.resumes_dir,
            "total_candidates": len(self.candidates),
            "total_chunks": len(self.chunks),
            "vocab_size": len(self.idf),
        }
        target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return str(target)

    def get_candidate(self, identifier: str) -> dict[str, Any] | None:
        """Lookup candidate by exact ID (CAND-001) or fuzzy name match."""
        if not identifier:
            return None
        key = identifier.strip()
        if key.upper() in self.candidates:
            return self.candidates[key.upper()]
        low = key.lower()
        for cand in self.candidates.values():
            if cand["name"].lower() == low:
                return cand
        for cand in self.candidates.values():
            if low in cand["name"].lower() or low == cand["candidate_id"].lower():
                return cand
        return None

    def _query_vector(self, query: str) -> dict[str, float]:
        tf = Counter(tokenize(query))
        vec = {tok: (1.0 + math.log(cnt)) * self.idf.get(tok, 1.0) for tok, cnt in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {k: v / norm for k, v in vec.items()}

    def search(
        self,
        query: str,
        top_k: int = 10,
        min_years: float | None = None,
        required_skills: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Retrieve top_k candidates matching query and optional structured filters."""
        q_vec = self._query_vector(query)
        req_lower = [s.lower().strip() for s in (required_skills or []) if s.strip()]
        weights = {"skills": 1.25, "summary": 1.15, "experience": 1.05, "projects": 0.95}

        best_scores: dict[str, float] = {}
        section_scores: dict[str, dict[str, float]] = {}
        best_chunks: dict[str, list[dict[str, Any]]] = {}

        for ch, vec in zip(self.chunks, self.chunk_vectors):
            dot = sum(q_vec[t] * vec[t] for t in q_vec if t in vec)
            if dot <= 0:
                continue
            cid = ch["candidate_id"]
            score = dot * weights.get(ch["section"], 1.0)
            section_scores.setdefault(cid, {})[ch["section"]] = max(
                section_scores.get(cid, {}).get(ch["section"], 0.0), score
            )
            best_scores[cid] = max(best_scores.get(cid, 0.0), score)
            if score > 0.05:
                best_chunks.setdefault(cid, []).append(
                    {"section": ch["section"], "snippet": ch["text"][:220], "score": round(score, 4)}
                )

        results: list[dict[str, Any]] = []
        for cid, profile in self.candidates.items():
            if min_years is not None and profile["years_experience"] < min_years:
                continue

            cand_text = " ".join(profile["skills_lower"]) + " " + profile["raw_text"].lower()
            matched_req = [
                s for s in (required_skills or [])
                if s.lower() in profile["skills_lower"] or s.lower() in cand_text
            ]
            missing_req = [s for s in (required_skills or []) if s not in matched_req]

            base_sim = best_scores.get(cid, 0.0)
            sec_avg = (
                sum(section_scores[cid].values()) / len(section_scores[cid])
                if cid in section_scores else 0.0
            )
            sim = min(1.0, (0.65 * base_sim + 0.35 * sec_avg) * 1.8)
            hybrid = (0.55 * (len(matched_req) / len(req_lower)) + 0.45 * sim) if req_lower else sim

            results.append(
                {
                    "candidate_id": cid,
                    "name": profile["name"],
                    "title": profile["title"],
                    "location": profile["location"],
                    "years_experience": profile["years_experience"],
                    "track": profile["track"],
                    "skills": profile["skills"],
                    "education": profile["education"],
                    "certifications": profile["certifications"],
                    "summary": profile["summary"],
                    "rag_similarity": round(sim, 4),
                    "hybrid_score": round(hybrid, 4),
                    "matched_skills": matched_req,
                    "missing_skills": missing_req,
                    "evidence_chunks": sorted(best_chunks.get(cid, []), key=lambda x: -x["score"])[:2],
                    "source_path": profile["source_path"],
                }
            )

        results.sort(key=lambda r: (-r["hybrid_score"], -r["rag_similarity"], -r["years_experience"]))
        return results[:top_k]


_DEFAULT_INDEX: ResumeRAGIndex | None = None


def get_default_index() -> ResumeRAGIndex:
    global _DEFAULT_INDEX
    if _DEFAULT_INDEX is None:
        _DEFAULT_INDEX = ResumeRAGIndex()
    return _DEFAULT_INDEX


def set_custom_index(items: list[dict[str, str]]) -> ResumeRAGIndex:
    """Replace the active RAG index with uploaded in-memory resume texts."""
    global _DEFAULT_INDEX
    _DEFAULT_INDEX = ResumeRAGIndex(items=items)
    return _DEFAULT_INDEX


def reset_default_index() -> ResumeRAGIndex:
    """Reset the active RAG index back to the built-in data/resumes corpus."""
    global _DEFAULT_INDEX
    _DEFAULT_INDEX = ResumeRAGIndex()
    return _DEFAULT_INDEX


def rag_search_resumes(
    query: str,
    top_k: int = 10,
    min_years: float | None = None,
    required_skills: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Public Milestone 2 RAG search tool function."""
    return get_default_index().search(query=query, top_k=top_k, min_years=min_years, required_skills=required_skills)
