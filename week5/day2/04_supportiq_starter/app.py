"""In a second terminal run python -m streamlit run app.py."""

import httpx
import streamlit as st

URL = "http://127.0.0.1:8000/analyze"
EXAMPLE = "Order #0071 came 45 minutes late. I do not want a refund."


def main():
    """Start by proving the form can reach the local service."""
    st.title("SupportIQ")
    st.caption("Starter preview · No model decisions yet. Use fictional messages.")
    # TODO Switch to a free text form and show the source beside a checked ticket.
    st.write(EXAMPLE)
    if st.button("Send practice message"):
        try:
            reply = httpx.post(URL, json={"message": EXAMPLE}, timeout=12)
            if reply.status_code == 200:
                st.json(reply.json())
            else:
                st.error("No practice reply available.")
        except httpx.RequestError:
            st.error("Start the API in the other terminal.")
    # TODO Show distinct safe errors for blank input and unavailable service.
    # Test a failure immediately after success. Never keep the old result visible.


if __name__ == "__main__":
    main()
