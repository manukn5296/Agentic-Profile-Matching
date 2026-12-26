import os
import re
import sys
from pathlib import Path
from typing_extensions import TypedDict
from dotenv import load_dotenv
from google import genai
from langgraph.graph import StateGraph, START, END

load_dotenv(Path(__file__).with_name(".env"))

DEMO = "--demo" in sys.argv
TEST = "--test" in sys.argv

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
SAMPLE = "Analyze the impact of Generative AI on the banking industry"
MAX_STEPS = 8
WORKERS = ("researcher", "analyst", "writer", "critic")

client = None

if not DEMO:
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise SystemExit("Set GEMINI_API_KEY in .env or run with --demo")

    client = genai.Client(api_key=api_key)


class AgentState(TypedDict):
    topic: str
    research: str
    analysis: str
    report: str
    critique: str
    next_agent: str
    steps: int
    route_log: list[str]


def ask(prompt: str, demo_key: str) -> str:
    if DEMO:
        from demo_data import DEMO_OUTPUTS

        return DEMO_OUTPUTS[demo_key]

    response = client.models.generate_content(model=MODEL, contents=prompt)
    return (response.text or "").strip()


def _filled(value: str) -> bool:
    return bool((value or "").strip())


def fallback_route(state: AgentState) -> str:
    """Pick the next worker from what is still missing in state."""
    if not _filled(state.get("research", "")):
        return "researcher"
    if not _filled(state.get("analysis", "")):
        return "analyst"
    if not _filled(state.get("report", "")):
        return "writer"
    critique = state.get("critique", "")
    if not _filled(critique):
        return "critic"
    if critique.upper().startswith("REVISE"):
        return "writer"
    return "FINISH"


def supervisor(state: AgentState) -> dict:
    steps = int(state.get("steps") or 0) + 1
    if steps > MAX_STEPS:
        nxt = "FINISH"
    elif DEMO:
        nxt = fallback_route(state)
    else:
        snapshot = (
            f"topic={state['topic']}\n"
            f"research={'yes' if _filled(state.get('research', '')) else 'no'}\n"
            f"analysis={'yes' if _filled(state.get('analysis', '')) else 'no'}\n"
            f"report={'yes' if _filled(state.get('report', '')) else 'no'}\n"
            f"critique={state.get('critique', '')[:400] or 'none'}"
        )
        prompt = (
            "You are a routing supervisor for a multi-agent briefing team.\n"
            "Choose the single next agent. Reply with ONLY one token:\n"
            "researcher | analyst | writer | critic | FINISH\n\n"
            "Rules:\n"
            "- researcher if facts are missing\n"
            "- analyst if research exists but strategy is missing\n"
            "- writer if analysis exists but the briefing is missing or critique starts with REVISE\n"
            "- critic if a report exists and has not been reviewed\n"
            "- FINISH only when the report is ready and critique is PASS\n\n"
            f"{snapshot}"
        )
        raw = ask(prompt, "route")
        match = re.search(r"\b(researcher|analyst|writer|critic|FINISH)\b", raw, re.I)
        nxt = match.group(1).lower() if match else fallback_route(state)
        if nxt == "finish":
            nxt = "FINISH"
        if nxt not in (*WORKERS, "FINISH"):
            nxt = fallback_route(state)

    log = list(state.get("route_log") or []) + [nxt]
    print(f"→ Supervisor routes to {nxt} (step {steps})")
    return {"next_agent": nxt, "steps": steps, "route_log": log}


def route_from_supervisor(state: AgentState) -> str:
    nxt = state.get("next_agent", "FINISH")
    return nxt if nxt in WORKERS else END


def researcher(state: AgentState) -> dict:
    prompt = (
        "You are a research analyst. Gather the main facts, trends, and "
        f"examples for this topic. Be concise and specific.\n\nTopic: {state['topic']}"
    )
    print("→ Researcher working...")
    return {"research": ask(prompt, "research")}


def analyst(state: AgentState) -> dict:
    prompt = (
        "You are a strategy analyst. Using the research below, identify "
        "opportunities, risks, and implications.\n\n"
        f"Topic: {state['topic']}\n\nResearch:\n{state['research']}"
    )
    print("→ Analyst working...")
    return {"analysis": ask(prompt, "analysis")}


def writer(state: AgentState) -> dict:
    extra = ""
    if (state.get("critique") or "").upper().startswith("REVISE"):
        extra = f"\n\nRevision notes from critic:\n{state['critique']}"
    prompt = (
        "You are a report writer. Turn the research and analysis into a "
        "clear short briefing with headings.\n\n"
        f"Topic: {state['topic']}\n\n"
        f"Research:\n{state['research']}\n\n"
        f"Analysis:\n{state['analysis']}{extra}"
    )
    print("→ Writer working...")
    return {"report": ask(prompt, "report"), "critique": ""}


def critic(state: AgentState) -> dict:
    prompt = (
        "You are a critic. Review the briefing. Reply PASS if it is complete "
        "and specific enough, otherwise start with REVISE: and list gaps.\n\n"
        f"Topic: {state['topic']}\n\nReport:\n{state['report']}"
    )
    print("→ Critic working...")
    return {"critique": ask(prompt, "critique")}


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("supervisor", supervisor)
    graph.add_node("researcher", researcher)
    graph.add_node("analyst", analyst)
    graph.add_node("writer", writer)
    graph.add_node("critic", critic)

    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "researcher": "researcher",
            "analyst": "analyst",
            "writer": "writer",
            "critic": "critic",
            END: END,
        },
    )
    for worker in WORKERS:
        graph.add_edge(worker, "supervisor")
    return graph.compile()


def empty_state(topic: str) -> AgentState:
    return {
        "topic": topic,
        "research": "",
        "analysis": "",
        "report": "",
        "critique": "",
        "next_agent": "",
        "steps": 0,
        "route_log": [],
    }


def run(topic: str) -> AgentState:
    app = build_graph()
    return app.invoke(empty_state(topic))


if __name__ == "__main__":
    if TEST:
        result = run(SAMPLE)
        assert result["report"], "expected a non-empty report"
        assert result["route_log"][-1] == "FINISH"
        for agent in ("researcher", "analyst", "writer", "critic"):
            assert agent in result["route_log"], f"missing {agent} in route"
        print("TEST OK")
        print("Route:", " → ".join(result["route_log"]))
        print(result["report"])
        raise SystemExit(0)

    topic = " ".join(a for a in sys.argv[1:] if not a.startswith("--")) or SAMPLE
    print(f"Topic: {topic}\n")
    result = run(topic)
    print("Route:", " → ".join(result["route_log"]))
    print()
    print(result["report"])
