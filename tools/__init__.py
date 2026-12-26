"""LangChain @tool wrappers for Milestone 1, Milestone 2, and Part A tools."""

from __future__ import annotations

from typing import Any

from langchain_core.tools import tool

from tools.fs_tools import get_resume_metadata, list_files, read_file, search_files, write_report
from tools.matching_tools import compare_candidates, extract_requirements, generate_interview_questions
from tools.rag_tool import rag_search_resumes


@tool
def fs_list_files(directory: str = "data/resumes") -> list[dict[str, Any]]:
    """List files in a workspace directory (Milestone 1)."""
    return list_files(directory)


@tool
def fs_read_file(file_path: str) -> str:
    """Read a text file from the workspace (Milestone 1)."""
    return read_file(file_path)


@tool
def fs_search_files(query: str, directory: str = "data/resumes") -> list[dict[str, Any]]:
    """Keyword search across workspace files (Milestone 1)."""
    return search_files(query, directory)


@tool
def fs_write_report(filename: str, content: str) -> str:
    """Write a report file into reports/ (Milestone 1)."""
    return write_report(filename, content)


@tool
def fs_get_resume_metadata(file_path: str) -> dict[str, Any]:
    """Parse structured metadata from a resume file (Milestone 1)."""
    return get_resume_metadata(file_path)


@tool
def rag_search_tool(
    query: str,
    top_k: int = 10,
    min_years: float | None = None,
    required_skills: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Hybrid RAG search over indexed resumes (Milestone 2)."""
    return rag_search_resumes(query, top_k=top_k, min_years=min_years, required_skills=required_skills)


@tool
def tool_extract_requirements(jd: str) -> dict[str, Any]:
    """Parse must-have vs nice-to-have requirements from a job description."""
    return extract_requirements(jd)


@tool
def tool_compare_candidates(candidate_ids: list[str]) -> dict[str, Any]:
    """Head-to-head comparison of candidate IDs or names."""
    return compare_candidates(candidate_ids)


@tool
def tool_generate_interview_questions(candidate_id: str) -> dict[str, Any]:
    """Generate tailored screening interview questions for a candidate."""
    return generate_interview_questions(candidate_id)


AVAILABLE_TOOLS = [
    fs_list_files,
    fs_read_file,
    fs_search_files,
    fs_write_report,
    fs_get_resume_metadata,
    rag_search_tool,
    tool_extract_requirements,
    tool_compare_candidates,
    tool_generate_interview_questions,
]
