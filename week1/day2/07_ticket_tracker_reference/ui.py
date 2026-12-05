"""Streamlit UI calling the layered FastAPI + SQLite Ticket Tracker."""

import os

from dotenv import load_dotenv
import httpx  # HTTP client library used to call FastAPI endpoints
import streamlit as st

# Load `.env` variables (like API_URL) before calling `os.getenv(...)`.
load_dotenv()

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="Class 4 Ticket Tracker", layout="centered")
st.title("Mini Ticket Tracker (Class 4 Demo)")

# 1. Form to create a new ticket via POST /tickets
with st.form("create_ticket_form"):
    st.subheader("Create Ticket")
    title = st.text_input("Title", placeholder="Fix FastAPI 422 validation message")
    description = st.text_area("Description", placeholder="Optional details")
    priority = st.selectbox("Priority", options=["low", "medium", "high"], index=1)
    submitted = st.form_submit_button("Create Ticket")

    if submitted:
        try:
            response = httpx.post(
                f"{API_URL}/tickets",
                json={"title": title, "description": description, "priority": priority},
                timeout=5.0,  # 5 seconds timeout
            )
            if response.status_code == 201:
                st.success("Ticket created.")
            else:
                st.error(f"API error ({response.status_code}): {response.text}")
        except httpx.HTTPError as exc:
            st.error(f"Could not reach API at {API_URL}: {exc}")

# 2. Fetch and list all tickets via GET /tickets
st.subheader("Tickets")
try:
    tickets_response = httpx.get(f"{API_URL}/tickets", timeout=5.0)  # 5 seconds timeout
    tickets_response.raise_for_status()
    tickets = tickets_response.json()
except httpx.HTTPError as exc:
    st.warning(f"API unavailable ({exc}). Start uvicorn first.")
    tickets = []

# 3. Render each ticket with an inline status dropdown that calls PATCH /tickets/{id}
if not tickets:
    st.info("No tickets found.")
else:
    for ticket in tickets:
        # Split each row into a wider left column (3 parts) and narrower right column (1 part).
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**#{ticket['id']} {ticket['title']}** (`{ticket['priority']}`)")
            if ticket["description"]:
                st.caption(ticket["description"])
        with col2:
            # Each widget inside a loop needs a unique `key` so Streamlit can tell them apart.
            new_status = st.selectbox(
                "Status",
                options=["open", "in_progress", "done"],
                index=["open", "in_progress", "done"].index(ticket["status"]),
                key=f"status_{ticket['id']}",
            )
            # Only call PATCH if the user actually changed the status dropdown.
            if new_status != ticket["status"]:
                patch_resp = httpx.patch(
                    f"{API_URL}/tickets/{ticket['id']}",
                    json={"status": new_status},
                    timeout=5.0,  # 5 seconds timeout
                )
                if patch_resp.status_code == 200:
                    # `st.rerun()` restarts this script from line 1 so GET /tickets reloads the updated status.
                    st.rerun()
                else:
                    st.error(f"Update failed: {patch_resp.text}")
