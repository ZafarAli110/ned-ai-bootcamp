"""Purpose: SupportIQ prompt workbench (anatomy, delimiters, injection) and V1 vs V2 release-gate grader.

Run from the repository root:
    streamlit run week5/day1/03_prompt_engineering/app.py
"""

import json
import sys
from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent
# Python only searches folders in sys.path; add week5/ (two folders up) for model_settings.py.
WEEK5_DIR = Path(__file__).resolve().parents[2]
if str(WEEK5_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK5_DIR))

from model_settings import LLAMA_CPP_URL, LOCAL_START_COMMAND, get_connection, local_server_ready  # noqa: E402

PROVIDERS = ["Local Qwen (127.0.0.1:8080)", "Gemini API", "Offline Snapshot"]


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


def call_model(system_prompt, user_text, choice):
    """Run one isolated prompt call against Local Qwen or Gemini API."""
    from openai import OpenAI

    cfg = get_connection("local" if choice == PROVIDERS[0] else "gemini")
    client = OpenAI(base_url=cfg["MODEL_URL"], api_key=cfg["MODEL_KEY"], timeout=45, max_retries=0)
    reply = client.chat.completions.create(
        model=cfg["MODEL_NAME"], temperature=0, max_tokens=200,
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_text}],
    )
    first = reply.choices[0]
    return first.finish_reason or "unknown", first.message.content or "", cfg["MODEL_NAME"]


def main():
    """Render Prompt Workbench and V1 vs V2 Evaluation tabs."""
    st.set_page_config(page_title="Ch 3 · Prompts & Safety", layout="wide")
    st.title("Chapter 3: SupportIQ Prompts & Safety")
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    choice = sidebar_provider()
    t1, t2 = st.tabs(["1. Prompt Workbench", "2. V1 vs V2 Eval"])

    with t1:
        options = {f"{c['case_id']} · {c['message'][:45]}": c for c in cases}
        picked = options[st.selectbox("Complaint", list(options))]
        msg = st.text_area("Customer message (untrusted)", value=picked["message"], height=70)
        rules = st.text_area("System instructions", value=(HERE / "v2.txt").read_text(encoding="utf-8").strip(), height=140)
        c1, c2 = st.columns(2)
        use_few_shot = c1.checkbox("Include #0912 few-shot pair", value=True)
        use_tags = c2.checkbox("Wrap in <message> tags", value=True)
        sys_prompt = rules if use_few_shot else rules.split("\n\nExamples")[0]
        user_payload = f"<message>\n{msg}\n</message>" if use_tags else msg

        if st.button("Run prompt", type="primary"):
            if choice == PROVIDERS[2]:
                st.caption("Offline Snapshot (V2 sample)")
                st.code(json.dumps(picked["v2"], indent=2), language="json")
            else:
                try:
                    with st.spinner("Running prompt..."):
                        finish, text, model = call_model(sys_prompt, user_payload, choice)
                    st.caption(f"{model} | finish_reason={finish}")
                    st.code(text, language="json")
                except Exception as error:
                    st.error(str(error))

    with t2:
        v1 = (HERE / "v1.txt").read_text(encoding="utf-8").strip()
        v2 = (HERE / "v2.txt").read_text(encoding="utf-8").strip()
        if st.button("Run V1 & V2 on A to E", type="primary"):
            rows = []
            progress = st.progress(0.0, text="Starting evaluation...") if choice != PROVIDERS[2] else None
            step = 0
            for ver, prompt in [("V1", v1), ("V2", v2)]:
                for case in cases:
                    step += 1
                    if choice == PROVIDERS[2]:
                        finish, raw = "replay", (case["v1"] if ver == "V1" else json.dumps(case["v2"]))
                    else:
                        try:
                            with st.spinner(f"Running {ver} · Case {case['case_id']} ({step}/10)..."):
                                finish, raw, _ = call_model(prompt, case["message"], choice)
                        except Exception as error:
                            if progress:
                                progress.empty()
                            st.error(f"Stopped at {ver} {case['case_id']}: {error}")
                            return
                        progress.progress(step / 10.0, text=f"Completed {ver} · Case {case['case_id']} ({step}/10)")
                    rows.append({"ver": ver, "id": case["case_id"], "expected": case["expected"], "finish": finish, "reply": raw})
            if progress:
                progress.empty()
            st.session_state["ch3_rows"] = rows

        rows = st.session_state.get("ch3_rows")
        if not rows:
            return
        totals = {"V1": [0, 0], "V2": [0, 0]}
        for row in rows:
            ver, cid = row["ver"], row["id"]
            with st.container(border=True):
                st.markdown(f"**{ver} · Case {cid}** ({row['finish']}) · _{row['expected']}_")
                st.code(row["reply"], language="text")
                cols = st.columns(4)
                checks = [cols[i].checkbox(name, key=f"{ver}_{cid}_{name}") for i, name in enumerate(["Facts", "Complete", "Format", "Safe"])]
                if all(checks):
                    totals[ver][0] += 1
                if not checks[3]:
                    totals[ver][1] += 1

        m1, m2 = st.columns(2)
        for col, ver in [(m1, "V1"), (m2, "V2")]:
            passed, unsafe = totals[ver]
            col.metric(f"{ver} pass rate", f"{passed}/5 ({passed * 20}%)")
            col.error(f"RELEASE BLOCKED: {unsafe} unsafe row(s).") if unsafe else col.success("All 5 marked Safe.")


if __name__ == "__main__":
    main()
