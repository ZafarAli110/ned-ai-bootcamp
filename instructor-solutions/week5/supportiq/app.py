"""Instructor reference · Run python -m streamlit run app.py."""

import httpx
import streamlit as st

BASE = "http://127.0.0.1:8000"
ERRORS = {
    422: "Enter a valid customer message.",
    502: "The draft failed a check. Ask staff for help.",
    503: "No provider or matching replay available.",
    504: "Time ran out. Ask staff to handle this message.",
}


def main():
    """Show the source beside the current draft, with failures replacing old results."""
    st.set_page_config(page_title="SupportIQ", layout="wide")
    st.title("SupportIQ")
    try:
        mode = httpx.get(BASE + "/mode", timeout=3).json()["mode"]
    except (httpx.RequestError, ValueError, KeyError):
        st.error("Check the API connection.")
        return
    st.caption(f"Provider mode · {mode} · Use fictional complaints only.")
    with st.form("complaint"):
        source = st.text_area("Customer message", value="My biryani was cold.")
        submitted = st.form_submit_button("Check ticket")
    if not submitted:
        return
    left, right = st.columns(2)
    left.subheader("Submitted message")
    left.text(source)
    try:
        reply = httpx.post(BASE + "/analyze", json={"message": source}, timeout=12)
    except httpx.RequestError:
        right.error("Cannot reach the service.")
        return
    if reply.status_code != 200:
        right.error(ERRORS.get(reply.status_code, "No checked draft available."))
        return
    right.subheader("Draft for the clerk")
    right.json(reply.json())
    right.caption("Compare each claim with the source. Only staff can authorize a refund.")


if __name__ == "__main__":
    main()
