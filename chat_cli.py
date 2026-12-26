"""Interactive CLI Chat Interface for the LangGraph Candidate Matching Agent."""

from __future__ import annotations

import sys

from tools.fs_tools import list_files
from matching_agent import MatchingAgentSession, export_state_diagram

HELP_TEXT = """
Commands:
  /help      Show this help message
  /jds       List available sample job descriptions
  /status    Show current requirements, round, and shortlist count
  /diagram   Export the LangGraph Mermaid diagram to state_machine.mmd
  /save      Save the latest report to reports/latest_match_report.md
  /quit      Exit the chat session

Example natural language prompts:
  - Find me candidates with React and 3+ years experience
  - Compare the top 3 matches side by side
  - Why did John rank higher than Jane?
  - Add GraphQL and AWS as must-haves and require 5+ years experience
  - Remove Redux from must-haves
  - Generate interview questions for John
  - Run round 2 deep analysis
  - Run round 3 final hire/no-hire recommendations
""".strip()


def _select_jd() -> str:
    jds = list_files("data/job_descriptions", extension=".txt")
    if not jds:
        print("No sample JDs found. Paste a job description or run generate_dataset.py.")
        return input("JD> ").strip()

    print("Available Job Descriptions:")
    for idx, jd in enumerate(jds, start=1):
        print(f"  {idx}. {jd['path']}")
    choice = input("Choose JD number (default 1) or paste a file path: ").strip()
    if not choice:
        return jds[0]["path"]
    if choice.isdigit() and 1 <= int(choice) <= len(jds):
        return jds[int(choice) - 1]["path"]
    return choice


def main() -> None:
    use_llm = "--llm" in sys.argv
    print("=" * 72)
    print("Candidate Matching Agent — LangGraph Multi-Round Screening CLI")
    print("=" * 72)
    print("Mode:", "Gemini-enhanced (--llm)" if use_llm else "Deterministic Offline / Demo")
    print("Type /help for commands or natural language examples.\n")

    jd_path = _select_jd()
    session = MatchingAgentSession(use_llm=use_llm)
    state = session.start_screening(jd_path)
    print("\n" + state["report"] + "\n")

    while not state.get("done"):
        try:
            user_input = input("You> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not user_input:
            continue

        if user_input.lower() in {"/quit", "/exit"}:
            print("Goodbye!")
            break
        if user_input.lower() == "/help":
            print("\n" + HELP_TEXT + "\n")
            continue
        if user_input.lower() == "/jds":
            for jd in list_files("data/job_descriptions", extension=".txt"):
                print(" -", jd["path"])
            print()
            continue
        if user_input.lower() == "/status":
            reqs = state.get("requirements") or {}
            print(
                f"\nRound: {state.get('screening_round', 1)} | "
                f"Pool: {state.get('candidate_pool_size', 0)} resumes | "
                f"Shortlist: {len(state.get('shortlist', []))} | "
                f"Messages: {len(state.get('messages', []))}\n"
                f"Role: {reqs.get('role_title', 'N/A')} | "
                f"Min Years: {reqs.get('min_years', 0)}+ | "
                f"Must-Have: {', '.join(reqs.get('must_have', []))}\n"
                f"Tools Used: {', '.join(state.get('tools_used', []))}\n"
            )
            continue
        if user_input.lower() == "/diagram":
            out = export_state_diagram()
            print(f"Exported Mermaid state machine diagram to: {out}\n")
            continue
        if user_input.lower() == "/save":
            saved = session.save_latest_report()
            print(f"Saved report to: {saved}\n")
            continue

        state = session.send(user_input)
        print("\n" + state["report"] + "\n")


if __name__ == "__main__":
    main()
