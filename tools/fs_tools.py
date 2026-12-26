"""Milestone 1: File System Tools for reading, searching, and writing recruiting files.

All paths are resolved and validated against WORKSPACE_ROOT to prevent path traversal.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = WORKSPACE_ROOT / "data"
RESUMES_DIR = DATA_DIR / "resumes"
JD_DIR = DATA_DIR / "job_descriptions"
REPORTS_DIR = WORKSPACE_ROOT / "reports"


def _resolve_safe(path_str: str) -> Path:
    path = Path(path_str)
    resolved = (path if path.is_absolute() else WORKSPACE_ROOT / path).resolve()
    if WORKSPACE_ROOT not in (resolved, *resolved.parents):
        raise ValueError(f"Access outside workspace root is not permitted: {path_str}")
    return resolved


def list_files(directory: str = "data/resumes", extension: str = ".txt") -> list[dict[str, Any]]:
    """List files in a workspace directory with basic metadata."""
    target = _resolve_safe(directory)
    if not target.exists() or not target.is_dir():
        return []
    items: list[dict[str, Any]] = []
    for entry in sorted(target.iterdir()):
        if entry.is_file() and (not extension or entry.suffix.lower() == extension.lower()):
            items.append(
                {
                    "name": entry.name,
                    "path": str(entry.relative_to(WORKSPACE_ROOT)),
                    "size_bytes": entry.stat().st_size,
                }
            )
    return items


def read_file(file_path: str) -> str:
    """Read a UTF-8 text file from the workspace."""
    target = _resolve_safe(file_path)
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")
    return target.read_text(encoding="utf-8")


def write_report(filename: str, content: str, directory: str = "reports") -> str:
    """Write a generated markdown/text report into the reports directory."""
    safe_dir = _resolve_safe(directory)
    safe_dir.mkdir(parents=True, exist_ok=True)
    clean_name = Path(filename).name
    target = _resolve_safe(str((safe_dir / clean_name).relative_to(WORKSPACE_ROOT)))
    target.write_text(content, encoding="utf-8")
    return str(target.relative_to(WORKSPACE_ROOT))


def search_files(query: str, directory: str = "data/resumes", max_results: int = 20) -> list[dict[str, Any]]:
    """Perform a keyword/phrase search across files in a workspace directory."""
    terms = [t.lower() for t in re.findall(r"[a-zA-Z0-9\+\.#]+", query) if len(t) > 1]
    if not terms:
        return []
    matches: list[dict[str, Any]] = []
    for meta in list_files(directory):
        text = read_file(meta["path"])
        lower = text.lower()
        hits = sum(1 for t in terms if t in lower)
        if hits > 0:
            snippet_line = next(
                (line.strip() for line in text.splitlines() if any(t in line.lower() for t in terms)),
                "",
            )
            matches.append(
                {
                    "file": meta["path"],
                    "match_count": hits,
                    "snippet": snippet_line[:180],
                }
            )
    matches.sort(key=lambda m: (-m["match_count"], m["file"]))
    return matches[:max_results]


def parse_resume_text(text: str, source_path: str = "") -> dict[str, Any]:
    """Extract structured candidate fields from a plain-text resume."""
    fields: dict[str, str] = {}
    for line in text.splitlines():
        if ":" in line and line.split(":", 1)[0].strip() in {
            "Candidate ID",
            "Name",
            "Email",
            "Title",
            "Location",
            "Total Experience",
            "Primary Track",
            "Education",
        }:
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()

    years_match = re.search(r"(\d+(?:\.\d+)?)", fields.get("Total Experience", "0"))
    years_experience = float(years_match.group(1)) if years_match else 0.0

    sections: dict[str, list[str]] = {}
    current_section = "HEADER"
    sections[current_section] = []
    known_headers = {"SUMMARY", "SKILLS", "EXPERIENCE", "PROJECTS", "CERTIFICATIONS"}
    for line in text.splitlines():
        stripped = line.strip()
        if stripped in known_headers:
            current_section = stripped
            sections[current_section] = []
        else:
            sections.setdefault(current_section, []).append(line)

    skills_raw = " ".join(s.strip() for s in sections.get("SKILLS", []) if s.strip())
    skills = [s.strip() for s in skills_raw.split(",") if s.strip()]
    certifications = [
        s.strip().lstrip("- ").strip()
        for s in sections.get("CERTIFICATIONS", [])
        if s.strip()
    ]

    return {
        "candidate_id": fields.get("Candidate ID") or Path(source_path).stem,
        "name": fields.get("Name", "Unknown"),
        "email": fields.get("Email", ""),
        "title": fields.get("Title", ""),
        "location": fields.get("Location", ""),
        "years_experience": years_experience,
        "track": fields.get("Primary Track", ""),
        "education": fields.get("Education", ""),
        "skills": skills,
        "skills_lower": [s.lower() for s in skills],
        "summary": " ".join(s.strip() for s in sections.get("SUMMARY", []) if s.strip()),
        "experience_text": "\n".join(s for s in sections.get("EXPERIENCE", []) if s.strip()),
        "projects_text": "\n".join(s for s in sections.get("PROJECTS", []) if s.strip()),
        "certifications": certifications,
        "raw_text": text,
        "source_path": source_path,
    }


def get_resume_metadata(file_path: str) -> dict[str, Any]:
    """Read and parse structured metadata for a single resume file."""
    return parse_resume_text(read_file(file_path), source_path=file_path)


def extract_text_from_file(file_path: str) -> str:
    """Extract plain text from an uploaded .txt, .md, .pdf, or .docx file."""
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md", ".csv", ".log"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(path))
            return "\n".join((page.extract_text() or "") for page in reader.pages)
        except Exception as exc:
            return f"[Could not extract PDF text from {path.name}: {exc}]"
    if suffix == ".docx":
        # Pure-Python fallback via zipfile + XML so python-docx isn't strictly required
        try:
            import zipfile
            import xml.etree.ElementTree as ET
            with zipfile.ZipFile(path) as zf:
                xml_bytes = zf.read("word/document.xml")
            root = ET.fromstring(xml_bytes)
            paragraphs = []
            for elem in root.iter():
                if elem.tag.endswith("}p"):
                    texts = [t.text for t in elem.iter() if t.tag.endswith("}t") and t.text]
                    if texts:
                        paragraphs.append("".join(texts))
            return "\n".join(paragraphs)
        except Exception as exc:
            return f"[Could not extract DOCX text from {path.name}: {exc}]"
    return path.read_text(encoding="utf-8", errors="ignore")
