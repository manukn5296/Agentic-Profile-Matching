"""Agent state schema and small state-update helpers."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from typing_extensions import TypedDict


class MatchingState(TypedDict, total=False):
    # Conversation & session context
    messages: list[dict[str, str]]
    user_query: str
    intent: str

    # Job description & requirements
    raw_jd: str
    parsed_jd: dict[str, Any]
    requirements: dict[str, Any]
    previous_requirements: dict[str, Any]

    # Search, ranking & explainability
    candidate_pool_size: int
    top_k: int
    retrieved_candidates: list[dict[str, Any]]
    shortlist: list[dict[str, Any]]
    previous_shortlist: list[dict[str, Any]]
    rank_changes: list[dict[str, Any]]

    # Multi-round screening
    screening_round: int
    deep_analysis: list[dict[str, Any]]
    final_recommendations: list[dict[str, Any]]

    # Interactive outputs
    comparison_result: dict[str, Any]
    interview_questions: dict[str, Any]
    explanation_text: str
    report: str

    # Human feedback & routing
    human_feedback: str
    next_node: str
    awaiting_human: bool
    done: bool
    route_log: list[str]
    tools_used: list[str]
    use_llm: bool
    llm_provider: str
    llm_api_key: str
    llm_model: str
    max_loops: int
    loop_count: int


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def append_message(state: MatchingState, role: str, content: str) -> list[dict[str, str]]:
    msgs = list(state.get("messages") or [])
    msgs.append({"role": role, "content": content, "timestamp": now_iso()})
    return msgs


def log_route(state: MatchingState, node_name: str) -> list[str]:
    return list(state.get("route_log") or []) + [node_name]


def log_tool(state: MatchingState, tool_name: str) -> list[str]:
    used = list(state.get("tools_used") or [])
    if tool_name not in used:
        used.append(tool_name)
    return used
