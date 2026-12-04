"""Minimal Streamlit UI calling the Class 4 FastAPI Ticket Tracker."""

import os

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="Class 4 Ticket Tracker", layout="centered")
st.title("Mini Ticket Tracker (Class 4 Demo)")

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
                timeout=5.0,
            )
            if response.status_code == 201:
                st.success("Ticket created.")
            else:
                st.error(f"API error ({response.status_code}): {response.text}")
        except httpx.HTTPError as exc:
            st.error(f"Could not reach API at {API_URL}: {exc}")

st.subheader("Tickets")
try:
    tickets_response = httpx.get(f"{API_URL}/tickets", timeout=5.0)
    tickets_response.raise_for_status()
    tickets = tickets_response.json()
except httpx.HTTPError as exc:
    st.warning(f"API unavailable ({exc}). Start uvicorn first.")
    tickets = []

if not tickets:
    st.info("No tickets found.")
else:
    for ticket in tickets:
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**#{ticket['id']} {ticket['title']}** (`{ticket['priority']}`)")
            if ticket["description"]:
                st.caption(ticket["description"])
        with col2:
            new_status = st.selectbox(
                "Status",
                options=["open", "in_progress", "done"],
                index=["open", "in_progress", "done"].index(ticket["status"]),
                key=f"status_{ticket['id']}",
            )
            if new_status != ticket["status"]:
                patch_resp = httpx.patch(
                    f"{API_URL}/tickets/{ticket['id']}",
                    json={"status": new_status},
                    timeout=5.0,
                )
                if patch_resp.status_code == 200:
                    st.rerun()
                else:
                    st.error(f"Update failed: {patch_resp.text}")
