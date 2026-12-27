"""End-to-end test suite covering 6 distinct conversation flows for the Matching Agent."""

from __future__ import annotations

from matching_agent import MatchingAgentSession, export_state_diagram
from tools import AVAILABLE_TOOLS
from tools.fs_tools import write_report


def _banner(title: str) -> str:
    return f"\n{'=' * 72}\n{title}\n{'=' * 72}"


def run_all_scenarios() -> str:
    transcript: list[str] = [
        "# Test Scenarios Output — Candidate Matching Agent",
        "",
        f"Registered Tools ({len(AVAILABLE_TOOLS)}): " + ", ".join(t.name for t in AVAILABLE_TOOLS),
        "",
    ]

    # ------------------------------------------------------------------
    # Scenario 1: Initial JD Screening (100 resumes -> Top 10)
    # ------------------------------------------------------------------
    print(_banner("Scenario 1: Initial JD Screening (100 -> Top 10)"))
    session = MatchingAgentSession()
    s1 = session.start_screening("data/job_descriptions/senior_frontend_react.txt", top_k=10)
    assert s1["candidate_pool_size"] == 100, f"Expected 100 resumes, got {s1['candidate_pool_size']}"
    assert len(s1["shortlist"]) == 10, f"Expected top 10 shortlist, got {len(s1['shortlist'])}"
    expected_nodes = [
        "parse_jd",
        "extract_requirements",
        "search_resumes",
        "rank_candidates",
        "generate_report",
        "human_feedback",
    ]
    assert s1["route_log"] == expected_nodes, f"Unexpected route: {s1['route_log']}"
    print("PASS | Route:", " -> ".join(s1["route_log"]))
    print(f"PASS | Screened {s1['candidate_pool_size']} resumes -> Top {len(s1['shortlist'])}")
    transcript.extend(["## Scenario 1: Initial JD Screening (100 -> Top 10)", s1["report"], ""])

    # ------------------------------------------------------------------
    # Scenario 2: Side-by-Side Comparison of Top 3 Matches
    # ------------------------------------------------------------------
    print(_banner("Scenario 2: Compare Top 3 Matches Side by Side"))
    s2 = session.send("Compare the top 3 matches side by side")
    assert len(s2["comparison_result"]["compared"]) == 3, "Expected 3 compared candidates"
    assert "Head-to-Head Candidate Comparison" in s2["report"]
    print("PASS |", s2["comparison_result"]["summary"])
    transcript.extend(["## Scenario 2: Side-by-Side Comparison", "**User:** Compare the top 3 matches side by side", "", s2["report"], ""])

    # ------------------------------------------------------------------
    # Scenario 3: Explainability — Why did John rank higher than Jane?
    # ------------------------------------------------------------------
    print(_banner("Scenario 3: Explainability — Why did John rank higher than Jane?"))
    s3 = session.send("Why did John rank higher than Jane?")
    assert "John Mercer" in s3["report"] and "Jane Alvarez" in s3["report"]
    assert "Key Differentiators" in s3["report"]
    print("PASS | Pairwise explanation generated for John Mercer vs Jane Alvarez")
    transcript.extend(["## Scenario 3: Ranking Explainability", "**User:** Why did John rank higher than Jane?", "", s3["report"], ""])

    # ------------------------------------------------------------------
    # Scenario 4: Iterative Refinement & Re-ranking with Rank Changes
    # ------------------------------------------------------------------
    print(_banner("Scenario 4: Iterative Refinement (Add GraphQL & AWS, 5+ yrs)"))
    s4 = session.send("Add GraphQL and AWS as must-haves and require 5+ years experience")
    reqs = s4["requirements"]
    assert "GraphQL" in reqs["must_have"] and "AWS" in reqs["must_have"], f"Refinement failed: {reqs}"
    assert reqs["min_years"] == 5.0, f"Expected min_years 5.0, got {reqs['min_years']}"
    assert len(s4["rank_changes"]) == 10, "Expected rank change tracking for top 10"
    assert "Ranking Changes After Refinement" in s4["report"]
    print("PASS | Requirements updated to v" + str(reqs["version"]), "| Min yrs:", reqs["min_years"])
    print("PASS | Top match after refinement:", s4["shortlist"][0]["name"], s4["shortlist"][0]["score"])
    transcript.extend([
        "## Scenario 4: Iterative Refinement & Re-ranking",
        "**User:** Add GraphQL and AWS as must-haves and require 5+ years experience",
        "",
        s4["report"],
        "",
    ])

    # ------------------------------------------------------------------
    # Scenario 5: Multi-Round Screening (Round 2 Deep Analysis + Round 3 Hire/No-Hire)
    # ------------------------------------------------------------------
    print(_banner("Scenario 5: Multi-Round Screening (Round 2 & Round 3)"))
    s5a = session.send("Run round 2 deep analysis")
    assert s5a["screening_round"] == 2
    assert len(s5a["deep_analysis"]) == 10
    assert "Round 2 — Deep Analysis" in s5a["report"]
    print("PASS | Round 2 deep analysis completed for 10 candidates")

    s5b = session.send("Run round 3 final hire/no-hire recommendations")
    assert s5b["screening_round"] == 3
    assert len(s5b["final_recommendations"]) == 10
    assert "Round 3 — Final Hire / No-Hire Recommendations" in s5b["report"]
    print("PASS | Round 3 final recommendations generated for 10 candidates")

    s5c = session.send("Generate interview questions for John")
    assert s5c["interview_questions"]["candidate_id"] == "CAND-001"
    assert len(s5c["interview_questions"]["questions"]) >= 4
    print(f"PASS | Generated {len(s5c['interview_questions']['questions'])} tailored interview questions for John")

    transcript.extend([
        "## Scenario 5: Multi-Round Screening & Interview Questions",
        "**User:** Run round 2 deep analysis",
        "",
        s5a["report"],
        "",
        "**User:** Run round 3 final hire/no-hire recommendations",
        "",
        s5b["report"],
        "",
        "**User:** Generate interview questions for John",
        "",
        s5c["report"],
        "",
    ])

    # ------------------------------------------------------------------
    # Scenario 6: Fresh Natural Language Search Query
    # ------------------------------------------------------------------
    print(_banner("Scenario 6: Natural Language Query (React + 3+ years)"))
    nl_session = MatchingAgentSession()
    s6 = nl_session.send("Find me candidates with React and 3+ years experience")
    assert len(s6["shortlist"]) == 10
    assert all(c["years_experience"] >= 3.0 for c in s6["shortlist"]), "Found candidate below 3 yrs!"
    assert all("React" in c["skills"] for c in s6["shortlist"]), "Found candidate missing React!"
    print("PASS | Returned 10 candidates all with React and >= 3.0 years experience")
    transcript.extend([
        "## Scenario 6: Natural Language Query",
        "**User:** Find me candidates with React and 3+ years experience",
        "",
        s6["report"],
        "",
    ])

    # Export Mermaid state machine diagram as part of submission artifacts
    diagram_path = export_state_diagram("state_machine.mmd")
    print(f"\nALL 6 TEST SCENARIOS PASSED | Diagram saved: {diagram_path}")

    report_md = "\n".join(transcript)
    saved_path = write_report("test_scenarios_output.md", report_md)
    print(f"Full test transcript saved to: {saved_path}")
    return saved_path


if __name__ == "__main__":
    run_all_scenarios()
