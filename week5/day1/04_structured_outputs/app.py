"""Purpose: 3-layer SupportIQ ticket inspector (JSON syntax, Pydantic schema, #ID evidence + review flag).

Run from the repository root:
    streamlit run week5/day1/04_structured_outputs/app.py
"""

import json
import sys
from pathlib import Path

import streamlit as st
from pydantic import ValidationError

HERE = Path(__file__).resolve().parent
# Add this chapter folder (HERE) so "from ticket import ..." works from any working directory.
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
# Python only searches folders in sys.path; add week5/ (two folders up) for model_settings.py.
WEEK5_DIR = Path(__file__).resolve().parents[2]
if str(WEEK5_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK5_DIR))

from model_settings import LLAMA_CPP_URL, LOCAL_START_COMMAND, get_connection, local_server_ready  # noqa: E402
from ticket import Ticket, needs_review  # noqa: E402

PROVIDERS = ["Local Qwen (127.0.0.1:8080)", "Gemini API", "Offline Snapshot"]
COMPLAINTS = {
    "A · #4821 mixed": ("Order #4821 came 45 minutes late. My biryani was cold. I want my money back.", {"order_id": "4821", "category": "delivery", "refund_requested": True, "summary": "Cold biryani 45 minutes late. Refund requested."}),
    "B · missing ID": ("My biryani was cold.", {"order_id": None, "category": "food_quality", "refund_requested": False, "summary": "Cold biryani."}),
    "C · #0071 negation": ("Order #0071 came 45 minutes late. I do not want a refund.", {"order_id": "0071", "category": "delivery", "refund_requested": False, "summary": "45 minutes late. No refund."}),
    "Exit · #0042 fresh": ("Order #0042 arrived cold. No refund please.", {"order_id": "0042", "category": "food_quality", "refund_requested": False, "summary": "Cold order. No refund."}),
}
FAULTS = ["Valid JSON", "Missing brace", "Missing category", 'Quoted "false"', 'Invented ID "9999"', "Extra refund_approved", 'Truncated ("length")']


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


def make_fault(base, fault):
    """Return (finish_reason, raw_text) for a selected fault variant."""
    rec = dict(base)
    if fault == "Missing brace":
        return "stop", json.dumps(rec, indent=2)[:-1]
    if fault == "Missing category":
        rec.pop("category", None)
    elif fault == 'Quoted "false"':
        rec["refund_requested"] = "false"
    elif fault == 'Invented ID "9999"':
        rec["order_id"] = "9999"
    elif fault == "Extra refund_approved":
        rec["refund_approved"] = True
    elif fault == 'Truncated ("length")':
        return "length", json.dumps(rec, indent=2)[:-12]
    return "stop", json.dumps(rec, indent=2)


def check_layers(source, reason, raw_text):
    """Evaluate Layer 1 (JSON), Layer 2 (Pydantic), and Layer 3 (#ID evidence)."""
    out = {"l1": (False, "Not run"), "l2": (False, "Not run"), "l3": (False, "Not run"), "ticket": None, "review": None}
    if reason != "stop":
        out["l1"] = (False, f'Rejected: finish_reason="{reason}"')
        return out
    try:
        data = json.loads(raw_text)
        out["l1"] = (True, "Valid JSON.")
    except json.JSONDecodeError as error:
        out["l1"] = (False, f"Syntax error at char {error.pos}")
        return out
    try:
        ticket = Ticket.model_validate(data)
        out["l2"] = (True, "Strict schema passed.")
    except ValidationError as error:
        out["l2"] = (False, "; ".join(f"{e['loc']}: {e['msg']}" for e in error.errors()))
        return out
    try:
        review = needs_review(source, ticket)
        out["l3"] = (True, f"ID matches source. requires_human_review = {review}")
        out["ticket"], out["review"] = ticket, review
    except ValueError as error:
        out["l3"] = (False, str(error))
    return out


def main():
    """Render complaint picker, fault/live switch, and 3-layer status cards."""
    st.set_page_config(page_title="Ch 4 · 3-Layer Validator", layout="wide")
    st.title("Chapter 4: 3-Layer Ticket Inspector")
    choice = sidebar_provider()
    default_src, base = COMPLAINTS[st.selectbox("Complaint", list(COMPLAINTS))]
    source = st.text_area("Customer message", value=default_src, height=68)
    mode = st.radio("Reply source", ["Inject fault", "Live model"], horizontal=True)

    if mode == "Inject fault":
        reason, raw = make_fault(base, st.selectbox("Variant", FAULTS))
    elif choice == PROVIDERS[2]:
        reason, raw = "stop", json.dumps(base, indent=2)
    else:
        live_sys = st.text_area(
            "System instruction",
            value="Return only JSON with order_id (digits or null), category (delivery/food_quality/other), refund_requested (bool), summary. Never approve refunds.",
            height=80,
            key="ch4_live_sys",
        )
        if st.button("Generate live reply", type="primary"):
            try:
                from openai import OpenAI

                cfg = get_connection("local" if choice == PROVIDERS[0] else "gemini")
                client = OpenAI(base_url=cfg["MODEL_URL"], api_key=cfg["MODEL_KEY"], timeout=45, max_retries=0)
                with st.spinner("Generating live ticket JSON..."):
                    reply = client.chat.completions.create(
                        model=cfg["MODEL_NAME"], temperature=0, max_tokens=200,
                        messages=[
                            {"role": "system", "content": live_sys},
                            {"role": "user", "content": source},
                        ],
                    )
                st.session_state["ch4_live"] = (source, live_sys, reply.choices[0].finish_reason or "unknown", reply.choices[0].message.content or "")
            except Exception as error:
                st.error(str(error))
                return
        saved = st.session_state.get("ch4_live")
        if not saved or saved[0] != source or saved[1] != live_sys:
            st.info("Click **Generate live reply** above.")
            return
        _, _, reason, raw = saved

    st.code(raw, language="json")
    res = check_layers(source, reason, raw)
    for col, title, key in zip(st.columns(3), ["1. JSON Syntax", "2. Pydantic Schema", "3. Source ID & Policy"], ["l1", "l2", "l3"]):
        ok, msg = res[key]
        with col.container(border=True):
            st.markdown(f"**{title}**")
            col.success(msg) if ok else col.error(msg)

    if res["ticket"]:
        st.json({**res["ticket"].model_dump(), "requires_human_review": res["review"]})
    else:
        st.warning("Rejected draft. Route original message to staff.")


if __name__ == "__main__":
    main()
