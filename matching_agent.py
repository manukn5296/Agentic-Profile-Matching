"""LangGraph Candidate Matching Agent — clean graph wiring & session runner.

Workflow Graph:
    START -> parse_jd -> extract_requirements -> search_resumes
          -> rank_candidates -> generate_report -> human_feedback -> END
"""

from __future__ import annotations

from pathlib import Path

from langgraph.graph import END, START, StateGraph

from nodes import (
    extract_requirements_node,
    generate_report_node,
    human_feedback_node,
    parse_jd_node,
    rank_candidates_node,
    route_from_human_feedback,
    search_resumes_node,
)
from services.refinement import detect_intent
from state import MatchingState, append_message
from tools import AVAILABLE_TOOLS
from tools.fs_tools import write_report

WORKSPACE_ROOT = Path(__file__).resolve().parent


def build_matching_graph():
    graph = StateGraph(MatchingState)
    graph.add_node("parse_jd", parse_jd_node)
    graph.add_node("extract_requirements", extract_requirements_node)
    graph.add_node("search_resumes", search_resumes_node)
    graph.add_node("rank_candidates", rank_candidates_node)
    graph.add_node("generate_report", generate_report_node)
    graph.add_node("human_feedback", human_feedback_node)

    graph.add_edge(START, "parse_jd")
    graph.add_edge("parse_jd", "extract_requirements")
    graph.add_edge("extract_requirements", "search_resumes")
    graph.add_edge("search_resumes", "rank_candidates")
    graph.add_edge("rank_candidates", "generate_report")
    graph.add_edge("generate_report", "human_feedback")

    graph.add_conditional_edges(
        "human_feedback",
        route_from_human_feedback,
        {
            "parse_jd": "parse_jd",
            "extract_requirements": "extract_requirements",
            "search_resumes": "search_resumes",
            "generate_report": "generate_report",
            END: END,
        },
    )
    return graph.compile()


def export_state_diagram(output_path: str = "state_machine.mmd") -> str:
    """Export the compiled LangGraph state machine as a Mermaid diagram."""
    mermaid = build_matching_graph().get_graph().draw_mermaid()
    target = WORKSPACE_ROOT / output_path
    target.write_text(mermaid, encoding="utf-8")
    return str(target)


class MatchingAgentSession:
    """Stateful multi-turn wrapper over the compiled LangGraph matching agent."""

    def __init__(self, use_llm: bool = False) -> None:
        self.app = build_matching_graph()
        self.state: MatchingState = {
            "messages": [],
            "raw_jd": "",
            "parsed_jd": {},
            "requirements": {},
            "previous_requirements": {},
            "user_query": "",
            "intent": "screen",
            "candidate_pool_size": 0,
            "top_k": 10,
            "retrieved_candidates": [],
            "shortlist": [],
            "previous_shortlist": [],
            "rank_changes": [],
            "deep_analysis": [],
            "final_recommendations": [],
            "comparison_result": {},
            "interview_questions": {},
            "explanation_text": "",
            "report": "",
            "screening_round": 1,
            "human_feedback": "",
            "next_node": "END",
            "awaiting_human": False,
            "done": False,
            "route_log": [],
            "tools_used": [],
            "use_llm": use_llm,
            "max_loops": 0,
            "loop_count": 0,
        }

    def start_screening(self, jd_text_or_path: str, top_k: int = 10) -> MatchingState:
        """Run the full initial pipeline: START -> ... -> human_feedback -> END."""
        self.state.update(
            {
                "raw_jd": jd_text_or_path,
                "user_query": "",
                "intent": "screen",
                "top_k": top_k,
                "screening_round": 1,
                "human_feedback": "",
                "max_loops": 0,
                "loop_count": 0,
                "messages": append_message(self.state, "user", f"Screen resumes for JD:\n{jd_text_or_path[:240]}"),
            }
        )
        self.state = self.app.invoke(self.state)
        return self.state

    def send(self, user_message: str) -> MatchingState:
        """Process a follow-up natural language turn through the appropriate nodes."""
        intent = detect_intent(user_message)
        self.state.update(
            {
                "user_query": user_message,
                "human_feedback": user_message,
                "intent": intent,
                "messages": append_message(self.state, "user", user_message),
            }
        )

        if intent == "exit":
            self.state["done"] = True
            self.state["report"] = "Screening session finalized. Thank you!"
            self.state["messages"] = append_message(self.state, "assistant", self.state["report"])
            return self.state

        if intent == "new_jd":
            self.state.update({"raw_jd": user_message, "max_loops": 0, "loop_count": 0})
            self.state = self.app.invoke(self.state)
            return self.state

        pipeline = (
            (extract_requirements_node, search_resumes_node, rank_candidates_node, generate_report_node)
            if intent == "refine"
            else (search_resumes_node, rank_candidates_node, generate_report_node)
            if intent == "search"
            else (generate_report_node,)
        )
        for node_fn in pipeline:
            self.state = {**self.state, **node_fn(self.state)}
        self.state["human_feedback"] = ""
        self.state = {**self.state, **human_feedback_node(self.state)}
        return self.state

    def save_latest_report(self, filename: str = "latest_match_report.md") -> str:
        return write_report(filename, self.state.get("report", ""))


if __name__ == "__main__":
    diagram_file = export_state_diagram()
    print(f"Exported LangGraph Mermaid diagram to {diagram_file}")
    session = MatchingAgentSession()
    result = session.start_screening("data/job_descriptions/senior_frontend_react.txt")
    print("Route:", " -> ".join(result["route_log"]))
    print()
    print(result["report"])
