"""Gradio Web UI for the LangGraph Candidate Matching Agent.

Features:
- Choose any LLM provider (Offline / Deterministic, Google Gemini, OpenAI, Anthropic) & enter API key safely
- Upload multiple resume files (.txt, .md, .pdf, .docx) OR use the built-in 100-resume dataset
- Paste a Job Description or load a sample JD
- Interactive multi-turn chat with quick-action buttons
- Match Report tab with download, Requirements & Status tab, and Mermaid State Diagram tab

Run locally:
    python gradio_app.py
Run with a live public share link:
    python gradio_app.py --share
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import Any

import gradio as gr

from matching_agent import MatchingAgentSession, export_state_diagram
from tools.fs_tools import extract_text_from_file, list_files, read_file
from tools.rag_tool import reset_default_index, set_custom_index

WORKSPACE_ROOT = Path(__file__).resolve().parent

PROVIDER_DEFAULTS = {
    "Offline / Deterministic (No Key)": ("offline", ""),
    "Google Gemini": ("gemini", "gemini-2.5-flash"),
    "OpenAI": ("openai", "gpt-4o-mini"),
    "OpenRouter": ("openrouter", "openai/gpt-4o-mini"),
    "Anthropic": ("anthropic", "claude-3-5-haiku-latest"),
}


def _sample_jd_choices() -> dict[str, str]:
    choices: dict[str, str] = {}
    for entry in list_files("data/job_descriptions", extension=".txt"):
        choices[entry["name"]] = entry["path"]
    return choices


def _load_sample_jd(jd_name: str) -> str:
    choices = _sample_jd_choices()
    if jd_name in choices:
        return read_file(choices[jd_name])
    return ""


def _update_model_placeholder(provider_label: str) -> str:
    _, default_model = PROVIDER_DEFAULTS.get(provider_label, ("offline", ""))
    return default_model


def _format_status(session: MatchingAgentSession | None) -> dict[str, Any]:
    if not session:
        return {"status": "Not started yet"}
    st = session.state
    reqs = st.get("requirements") or {}
    return {
        "screening_round": st.get("screening_round", 1),
        "candidate_pool_size": st.get("candidate_pool_size", 0),
        "shortlist_count": len(st.get("shortlist") or []),
        "llm_provider": st.get("llm_provider", "offline"),
        "requirements": reqs,
        "route_log": st.get("route_log", []),
        "tools_used": st.get("tools_used", []),
    }


def _save_temp_report(report_md: str) -> str | None:
    if not report_md.strip():
        return None
    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".md", prefix="match_report_", delete=False, encoding="utf-8")
    tmp.write(report_md)
    tmp.close()
    return tmp.name


def _screen_candidates(
    provider_label: str,
    api_key: str,
    model_name: str,
    uploaded_files: list[Any] | None,
    use_builtin_dataset: bool,
    jd_text: str,
    top_k: int,
):
    if not (jd_text or "").strip():
        return (
            None,
            [],
            "Please paste or load a Job Description first.",
            {"error": "Missing Job Description"},
            None,
            "Waiting for Job Description.",
        )

    prov_code, default_model = PROVIDER_DEFAULTS.get(provider_label, ("offline", ""))
    final_model = (model_name or "").strip() or default_model

    # Build index from uploaded files or built-in 100 resumes
    source_note = ""
    if uploaded_files and not use_builtin_dataset:
        items: list[dict[str, str]] = []
        for idx, fobj in enumerate(uploaded_files, start=1):
            fpath = fobj if isinstance(fobj, str) else getattr(fobj, "name", str(fobj))
            text = extract_text_from_file(fpath)
            items.append({"source_path": fpath, "text": text, "fallback_id": f"UPL-{idx:03d}"})
        set_custom_index(items)
        source_note = f"Indexed **{len(items)} uploaded resume(s)**."
    elif uploaded_files and use_builtin_dataset:
        # Combine built-in 100 resumes with uploaded files
        items = [
            {"source_path": m["path"], "text": read_file(m["path"]), "fallback_id": Path(m["path"]).stem}
            for m in list_files("data/resumes", extension=".txt")
        ]
        for idx, fobj in enumerate(uploaded_files, start=1):
            fpath = fobj if isinstance(fobj, str) else getattr(fobj, "name", str(fobj))
            text = extract_text_from_file(fpath)
            items.append({"source_path": fpath, "text": text, "fallback_id": f"UPL-{idx:03d}"})
        set_custom_index(items)
        source_note = f"Indexed **100 built-in + {len(uploaded_files)} uploaded resume(s)**."
    else:
        reset_default_index()
        source_note = "Indexed **100 built-in sample resumes**."

    session = MatchingAgentSession(use_llm=(prov_code != "offline" and bool((api_key or "").strip())))
    session.state["llm_provider"] = prov_code
    session.state["llm_api_key"] = (api_key or "").strip()
    session.state["llm_model"] = final_model

    state = session.start_screening(jd_text, top_k=int(top_k))
    report = state.get("report", "")
    provider_note = (
        f"Mode: **{provider_label}**"
        if prov_code == "offline" or (api_key or "").strip()
        else f"Mode: **{provider_label}** selected without API key — used deterministic fallback"
    )
    status_banner = f"{source_note} | {provider_note}"
    chat_history = [
        {"role": "user", "content": f"Screen resumes for:\n{jd_text[:200]}..."},
        {"role": "assistant", "content": report},
    ]
    return (
        session,
        chat_history,
        report,
        _format_status(session),
        _save_temp_report(report),
        status_banner,
    )


def _send_chat_message(user_message: str, chat_history: list[dict[str, str]], session: MatchingAgentSession | None):
    msg = (user_message or "").strip()
    if not msg:
        return "", chat_history, session, "", _format_status(session), None
    if session is None:
        chat_history = list(chat_history or []) + [
            {"role": "user", "content": msg},
            {"role": "assistant", "content": "Please click **Screen Candidates** first after adding a Job Description."},
        ]
        return "", chat_history, None, "", {"status": "Not started"}, None

    state = session.send(msg)
    reply = state.get("report", "")
    chat_history = list(chat_history or []) + [
        {"role": "user", "content": msg},
        {"role": "assistant", "content": reply},
    ]
    return "", chat_history, session, reply, _format_status(session), _save_temp_report(reply)


def _read_diagram() -> str:
    mmd_path = WORKSPACE_ROOT / "state_machine.mmd"
    if not mmd_path.exists():
        export_state_diagram(str(mmd_path.name))
    return f"```mermaid\n{mmd_path.read_text(encoding='utf-8').strip()}\n```"


def build_ui() -> gr.Blocks:
    jd_choices = list(_sample_jd_choices().keys())
    default_jd_name = jd_choices[0] if jd_choices else ""
    default_jd_text = _load_sample_jd(default_jd_name) if default_jd_name else ""

    with gr.Blocks(title="AI Resume Matching Agent (LangGraph)") as demo:
        session_state = gr.State(None)

        gr.Markdown(
            "# AI Resume Matching Agent (LangGraph)\n"
            "Bring your own API key (optional), upload multiple resumes (`.txt`, `.pdf`, `.docx`), "
            "add a Job Description, and screen / compare / refine candidates interactively."
        )

        with gr.Row():
            # Left Column: Configuration & Inputs
            with gr.Column(scale=1):
                gr.Markdown("### 1. LLM Provider & API Key")
                provider_dd = gr.Dropdown(
                    choices=list(PROVIDER_DEFAULTS.keys()),
                    value="Offline / Deterministic (No Key)",
                    label="Provider",
                )
                api_key_tb = gr.Textbox(
                    label="API Key (Optional — kept in memory only)",
                    type="password",
                    placeholder="Paste Gemini / OpenAI / OpenRouter / Anthropic key...",
                )
                model_tb = gr.Textbox(
                    label="Model Name (Optional)",
                    placeholder="Uses provider default if blank",
                )
                provider_dd.change(_update_model_placeholder, inputs=provider_dd, outputs=model_tb)

                gr.Markdown("### 2. Upload Resumes")
                resume_files = gr.File(
                    label="Upload Multiple Resumes (.txt, .md, .pdf, .docx)",
                    file_count="multiple",
                    file_types=[".txt", ".md", ".pdf", ".docx"],
                )
                use_builtin_cb = gr.Checkbox(
                    label="Include built-in 100 sample resumes",
                    value=True,
                )

                gr.Markdown("### 3. Job Description")
                sample_jd_dd = gr.Dropdown(
                    choices=jd_choices,
                    value=default_jd_name or None,
                    label="Load Sample JD (Optional)",
                )
                jd_tb = gr.Textbox(
                    label="Job Description",
                    value=default_jd_text,
                    lines=10,
                    placeholder="Paste your job description here...",
                )
                sample_jd_dd.change(_load_sample_jd, inputs=sample_jd_dd, outputs=jd_tb)

                top_k_slider = gr.Slider(minimum=3, maximum=25, value=10, step=1, label="Top-K Shortlist")
                screen_btn = gr.Button("Screen Candidates", variant="primary")
                status_md = gr.Markdown("Ready to screen.")

            # Right Column: Chat, Report, Status & Diagram
            with gr.Column(scale=2):
                with gr.Tabs():
                    with gr.Tab("Interactive Chat"):
                        chatbot = gr.Chatbot(height=470, label="Matching Agent Conversation")
                        with gr.Row():
                            chat_input = gr.Textbox(
                                placeholder="Ask anything: e.g. 'Compare top 3 side by side', 'Why did #1 rank higher than #2?'",
                                show_label=False,
                                scale=4,
                            )
                            send_btn = gr.Button("Send", variant="primary", scale=1)

                        gr.Markdown("**Quick Actions:**")
                        with gr.Row():
                            q_compare = gr.Button("Compare Top 3", size="sm")
                            q_explain = gr.Button("Why #1 > #2?", size="sm")
                            q_refine = gr.Button("Refine: +GraphQL/AWS, 5+ yrs", size="sm")
                        with gr.Row():
                            q_r2 = gr.Button("Round 2: Deep Analysis", size="sm")
                            q_r3 = gr.Button("Round 3: Hire / No-Hire", size="sm")
                            q_iq = gr.Button("Interview Questions (Top 1)", size="sm")

                    with gr.Tab("Latest Match Report"):
                        report_md = gr.Markdown("Run **Screen Candidates** to generate a report.")
                        download_file = gr.File(label="Download Report (.md)")

                    with gr.Tab("Requirements & Status"):
                        status_json = gr.JSON(label="Agent State Summary")

                    with gr.Tab("Workflow Diagram"):
                        gr.Markdown(_read_diagram())

        screen_btn.click(
            _screen_candidates,
            inputs=[provider_dd, api_key_tb, model_tb, resume_files, use_builtin_cb, jd_tb, top_k_slider],
            outputs=[session_state, chatbot, report_md, status_json, download_file, status_md],
        )

        chat_outputs = [chat_input, chatbot, session_state, report_md, status_json, download_file]
        send_btn.click(_send_chat_message, inputs=[chat_input, chatbot, session_state], outputs=chat_outputs)
        chat_input.submit(_send_chat_message, inputs=[chat_input, chatbot, session_state], outputs=chat_outputs)

        # Quick-action buttons
        for btn, prompt in [
            (q_compare, "Compare the top 3 matches side by side"),
            (q_explain, "Why did #1 rank higher than #2?"),
            (q_refine, "Add GraphQL and AWS as must-haves and require 5+ years experience"),
            (q_r2, "Run round 2 deep analysis"),
            (q_r3, "Run round 3 final hire/no-hire recommendations"),
            (q_iq, "Generate interview questions for the top candidate"),
        ]:
            btn.click(
                lambda h, s, p=prompt: _send_chat_message(p, h, s),
                inputs=[chatbot, session_state],
                outputs=chat_outputs,
            )

    return demo


if __name__ == "__main__":
    share_flag = "--share" in sys.argv
    app = build_ui()
    app.launch(share=share_flag)
