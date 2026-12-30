"""Week 5 · In another terminal in this folder run python -m streamlit run app.py."""

import httpx
import streamlit as st

URL = "http://127.0.0.1:8000/analyze"
EXAMPLE = "Order #0071 came 45 minutes late. I do not want a refund."


def main():
    """Send the form to our API and replace the last display on every submission."""
    st.set_page_config(page_title="Ticket C · Morning lab")
    st.title("Check a delivery complaint")
    st.caption("Morning replay · Only ticket C has a recorded reply.")
    with st.form("complaint"):
        text = st.text_area("Customer message", value=EXAMPLE)
        submitted = st.form_submit_button("Check ticket")

    # Streamlit runs this script again when the user submits the form.
    # A fresh display prevents an earlier answer surviving a failed request.
    result = st.empty()
    if not submitted:
        return
    try:
        # httpx sends one dictionary as JSON. The API holds any provider settings.
        reply = httpx.post(URL, json={"message": text}, timeout=25)
    except httpx.RequestError:
        result.error("Cannot reach the service. Check the API terminal.")
        return

    if reply.status_code == 200:
        result.json(reply.json())  # Read the five fields returned by our API.
    elif reply.status_code == 422:
        result.error("Enter a message.")
    elif reply.status_code == 400:
        result.error("Replay unavailable. Check ticket C.")
    else:
        result.error("No checked ticket. Ask staff to review.")


if __name__ == "__main__":
    main()
