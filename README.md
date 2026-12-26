# LangGraph Candidate Matching Agent

An interactive, explainable candidate matching and multi-round screening agent built with **LangGraph**. It evaluates a corpus of **100 resumes** against job descriptions or natural language queries, supports iterative mid-conversation refinement with rank-change tracking, and performs 3-round screening (`100 -> Top 10 -> Deep Analysis -> Hire/No-Hire`).

## State Machine Diagram

Generated directly from the compiled LangGraph graph via `export_state_diagram()` (saved in [state_machine.mmd](state_machine.mmd)):

```mermaid
flowchart TD
    __start__([START]) --> parse_jd["parse_jd"]
    parse_jd --> extract_requirements["extract_requirements"]
    extract_requirements --> search_resumes["search_resumes"]
    search_resumes --> rank_candidates["rank_candidates"]
    rank_candidates --> generate_report["generate_report"]
    generate_report --> human_feedback["human_feedback"]

    human_feedback -. "approve / exit" .-> __end__([END])
    human_feedback -. "new JD" .-> parse_jd
    human_feedback -. "refine criteria" .-> extract_requirements
    human_feedback -. "NL search query" .-> search_resumes
    human_feedback -. "compare / explain / interview / round 2 & 3" .-> generate_report
```

## Architecture & Files

| File | Purpose |
|---|---|
| `matching_agent.py` | Clean LangGraph graph wiring, `export_state_diagram()`, and `MatchingAgentSession` (171 lines) |
| `state.py` | `MatchingState` (`TypedDict`) schema and small state-update helpers |
| `nodes.py` | All 6 LangGraph nodes and `route_from_human_feedback` conditional router |
| `tools/__init__.py` | LangChain `@tool` wrappers and `AVAILABLE_TOOLS` registry |
| `tools/fs_tools.py` | **Milestone 1** file system tools (`list_files`, `read_file`, `search_files`, `write_report`, `get_resume_metadata`) |
| `tools/rag_tool.py` | **Milestone 2** hybrid TF-IDF + metadata RAG search index over section-level resume chunks |
| `tools/matching_tools.py` | Part A tools: `extract_requirements(jd)`, `compare_candidates(ids)`, `generate_interview_questions(id)` |
| `services/scoring.py` | Transparent 0–100 scoring, rank-change diffing, Round 2 deep analysis, Round 3 Hire/No-Hire |
| `services/refinement.py` | Intent classification and mid-conversation requirement refinement |
| `services/formatting.py` | Markdown formatters for pairwise explanations, comparisons, and interview questions |
| `chat_cli.py` | Interactive CLI chat interface supporting natural language queries and slash commands |
| `generate_dataset.py` | Deterministic generator creating **100 resumes** (`data/resumes/`) and **3 job descriptions** (`data/job_descriptions/`) |
| `test_scenarios.py` | Automated test suite covering **6 conversation flows**; writes full transcript to `reports/test_scenarios_output.md` |
| `state_machine.mmd` | Exported LangGraph Mermaid state machine diagram |

## Quick Start

Activate your virtual environment and run any of the commands below:

```bash
# 1. Regenerate the 100-resume dataset (already generated)
.venv/bin/python generate_dataset.py

# 2. Run the 6 automated conversation flow scenarios
.venv/bin/python test_scenarios.py

# 3. Launch the interactive CLI chat interface
.venv/bin/python chat_cli.py

# Optional: Enable Gemini LLM requirement extraction when GOOGLE_API_KEY is set in .env
.venv/bin/python chat_cli.py --llm
```

## Example Interactive Prompts

- `Find me candidates with React and 3+ years experience`
- `Compare the top 3 matches side by side`
- `Why did John rank higher than Jane?`
- `Add GraphQL and AWS as must-haves and require 5+ years experience`
- `Remove Redux from must-haves`
- `Generate interview questions for John`
- `Run round 2 deep analysis`
- `Run round 3 final hire/no-hire recommendations`
