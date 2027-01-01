"""Purpose: Interactive workbench for system roles, cost, stateless memory, and tickets.csv boundary.

Run from the repository root:
    streamlit run week5/day1/02_build_a_chatbot/app.py
"""

import csv
import json
import sys
import time
from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent
# Python only searches folders in sys.path; add week5/ (two folders up) for model_settings.py.
WEEK5_DIR = Path(__file__).resolve().parents[2]
if str(WEEK5_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK5_DIR))

from model_settings import LLAMA_CPP_URL, LOCAL_START_COMMAND, get_connection, local_server_ready  # noqa: E402

PROVIDERS = ["Local Qwen (127.0.0.1:8080)", "Gemini API", "Offline Snapshot"]
ROLES = [
    ("Helper", "You are a helpful assistant."),
    ("Security reviewer", "Answer in max 2 sentences and name the hashing technique."),
    ("Binary", "Answer only with YES or NO."),
]
OFFLINE_ROLES = {
    "Helper": "Do not store plain-text passwords; hash them first.",
    "Security reviewer": "Use a slow salted hash such as Argon2id or bcrypt.",
    "Binary": "NO",
}


def sidebar_provider():
    """Render provider selector and Local Qwen start instructions."""
    st.sidebar.header("Model Provider")
    choice = st.sidebar.radio("Backend", PROVIDERS, index=0)
    if local_server_ready():
        st.sidebar.success("Local Qwen online (:8080)")
    else:
        st.sidebar.warning("Local Qwen offline.")
        with st.sidebar.expander("How to start Local Qwen"):
            st.markdown(f"[Download llama.cpp]({LLAMA_CPP_URL}) (`brew install llama.cpp` / `winget install ggml.llamacpp`), then run in **Terminal 1**:")
            st.code(LOCAL_START_COMMAND, language="bash")
    return choice


def send_chat(messages, choice, max_tokens=100):
    """Call Local Qwen or Gemini API and return (text, seconds, in_tok, out_tok, model)."""
    from openai import OpenAI

    cfg = get_connection("local" if choice == PROVIDERS[0] else "gemini")
    client = OpenAI(base_url=cfg["MODEL_URL"], api_key=cfg["MODEL_KEY"], timeout=45, max_retries=0)
    start = time.perf_counter()
    reply = client.chat.completions.create(model=cfg["MODEL_NAME"], messages=messages, temperature=0, max_tokens=max_tokens)
    sec = time.perf_counter() - start
    in_tok = reply.usage.prompt_tokens if reply.usage else 0
    out_tok = reply.usage.completion_tokens if reply.usage else 0
    return reply.choices[0].message.content or "", sec, in_tok, out_tok, cfg["MODEL_NAME"]


def exact_avg():
    """Return exact mean hours from tickets.csv."""
    with (HERE / "tickets.csv").open(encoding="utf-8", newline="") as file:
        hours = [float(row["hours"]) for row in csv.DictReader(file)]
    return round(sum(hours) / len(hours), 1)


def main():
    """Render the three Chapter 2 tabs."""
    st.set_page_config(page_title="Ch 2 · APIs & Memory", layout="wide")
    st.title("Chapter 2: APIs, Memory & File Boundary")
    choice = sidebar_provider()
    t1, t2, t3 = st.tabs(["1. System Roles & Cost", "2. Stateless Memory", "3. File Boundary"])

    with t1:
        question = st.text_input("Question", value="Should I store passwords in my database?")
        st.caption("Edit any system instruction below before running:")
        edited_roles = [
            (label, st.text_input(f"{label} system instruction", value=default_sys, key=f"role_sys_{idx}"))
            for idx, (label, default_sys) in enumerate(ROLES)
        ]
        if st.button("Compare 3 roles", type="primary"):
            rows = []
            progress = st.progress(0.0, text="Starting comparison...")
            for step, (label, sys_prompt) in enumerate(edited_roles, start=1):
                if choice == PROVIDERS[2]:
                    text, sec, in_tok, out_tok, model = OFFLINE_ROLES[label], 0.0, 26, 10, "Offline Snapshot"
                else:
                    try:
                        with st.spinner(f"Calling {label} ({step}/3)..."):
                            text, sec, in_tok, out_tok, model = send_chat(
                                [{"role": "system", "content": sys_prompt}, {"role": "user", "content": question}],
                                choice,
                                80,
                            )
                    except Exception as error:
                        progress.empty()
                        st.error(str(error))
                        return
                progress.progress(step / 3.0, text=f"Completed {label} ({step}/3)")
                cost = (in_tok * 1.0 + out_tok * 4.0) / 1_000_000
                rows.append({"Role": label, "Model": model, "Reply": text, "Sec": round(sec, 2), "In/Out": f"{in_tok}/{out_tok}", "Est. $/1k": f"${cost * 1000:.4f}"})
            progress.empty()
            st.dataframe(rows, use_container_width=True, hide_index=True)

    with t2:
        history = st.session_state.setdefault("ch2_history", [])
        mem_sys = st.text_input("System instruction", value="You are a concise, friendly assistant.", key="ch2_mem_sys")
        c1, c2 = st.columns([2, 1])
        use_history = c1.checkbox("Send prior turns on every call", value=True)
        if c2.button("Reset (/new)"):
            history.clear()
            st.session_state["ch2_payload"] = []
            st.session_state["ch2_tok"] = 0
            st.session_state["ch2_last_reply"] = ""

        b1, b2 = st.columns(2)
        # Render both buttons unconditionally so clicking the first never hides the second.
        clicked_name = b1.button('Say "My name is Zafar."', use_container_width=True)
        clicked_ask = b2.button('Ask "What is my name?"', use_container_width=True)

        pending = 'My name is Zafar.' if clicked_name else ('What is my name?' if clicked_ask else None)
        if pending:
            payload = [{"role": "system", "content": mem_sys}] + (history if use_history else []) + [{"role": "user", "content": pending}]
            if choice == PROVIDERS[2]:
                saw = any("zafar" in m["content"].lower() for m in payload)
                ans = "Nice to meet you!" if "my name is" in pending.lower() else ("Your name is Zafar." if saw else "I do not know (no history sent).")
                in_tok = sum(len(m["content"]) for m in payload) // 4
            else:
                try:
                    with st.spinner("Waiting for model reply..."):
                        ans, _, in_tok, _, _ = send_chat(payload, choice, 60)
                except Exception as error:
                    st.error(str(error))
                    return
            history.extend([{"role": "user", "content": pending}, {"role": "assistant", "content": ans}])
            st.session_state["ch2_payload"] = payload
            st.session_state["ch2_tok"] = in_tok
            st.session_state["ch2_last_reply"] = ans

        left, right = st.columns([1.2, 1])
        with left:
            st.markdown("**Sent to the model (`messages` JSON)**")
            st.code(json.dumps(st.session_state.get("ch2_payload", []), indent=2), language="json")
            st.metric("prompt_tokens (last call)", st.session_state.get("ch2_tok", 0))
        with right:
            st.markdown("**Model response (last call)**")
            last_reply = st.session_state.get("ch2_last_reply", "")
            if last_reply:
                st.info(last_reply)
            else:
                st.caption("Click one of the two buttons above to send a call.")
            if history:
                with st.expander(f"Full conversation ({len(history)} messages)"):
                    for turn in history:
                        st.markdown(f"**{turn['role'].title()}:** {turn['content']}")

    with t3:
        paste = st.checkbox("Paste tickets.csv into the prompt", value=False)
        csv_text = (HERE / "tickets.csv").read_text(encoding="utf-8")
        prompt = "What is the average hours per ticket in tickets.csv? One sentence." + (f"\n\n{csv_text}" if paste else "")
        if st.button("Ask about tickets.csv", type="primary"):
            true_avg = exact_avg()
            if choice == PROVIDERS[2]:
                ans = f"(Offline) Average is {true_avg} hours." if paste else "(Offline) Cannot see tickets.csv without pasting it."
            else:
                try:
                    with st.spinner("Asking model about tickets.csv..."):
                        ans, _, _, _, _ = send_chat([{"role": "user", "content": prompt}], choice, 80)
                except Exception as error:
                    st.error(str(error))
                    return
            c1, c2 = st.columns(2)
            c1.info(f"**Model:** {ans}")
            c2.success(f"**Exact Python:** {true_avg} hours")


if __name__ == "__main__":
    main()
