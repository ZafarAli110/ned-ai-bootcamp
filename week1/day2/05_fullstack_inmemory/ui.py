"""Full-Stack Todo Frontend: Streamlit UI connected to FastAPI via httpx (run in Terminal 2).

Compare with 02_streamlit/07_todo_step2_filter_done.py:
- `st.session_state.todos` and `sessionStorage` are replaced with live HTTP calls to FastAPI!
- Refreshing the browser (or opening a second tab) shows the same tasks from the API.

Terminal 1 (start FastAPI):
    uvicorn api:app --reload                       # from inside 05_fullstack_inmemory/
    uvicorn api:app --app-dir 05_fullstack_inmemory --reload  # from inside week1/day2/

Terminal 2 (start Streamlit):
    streamlit run ui.py                            # from inside 05_fullstack_inmemory/
    streamlit run 05_fullstack_inmemory/ui.py          # from inside week1/day2/
"""

import os

from dotenv import load_dotenv
import httpx
import streamlit as st

# Load variables from .env (if present) before calling os.getenv(...)
load_dotenv()

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.title("Mini Todo App (Step 3: Streamlit -> FastAPI)")
st.caption(f"Connected to backend: `{API_URL}`")

# Sidebar: Add Task via POST /todos
st.sidebar.header("Add a Task")
with st.sidebar.form("add_todo_form", clear_on_submit=True):
    title = st.text_input("Task title", placeholder="e.g. Add SQLite persistence")
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=1)
    submitted = st.form_submit_button("Add Task")

if submitted:
    try:
        res = httpx.post(
            f"{API_URL}/todos",
            json={"title": title, "priority": priority},
            timeout=5.0,  # 5 seconds timeout for the HTTP request // 5 seconds timeout for the request
        )
        if res.status_code == 201:
            st.sidebar.success("Saved in FastAPI!")
            # st.rerun() restarts this script from line 1 so GET /todos fetches the new task immediately.
            st.rerun()
        else:
            st.sidebar.error(f"API rejected request ({res.status_code}): {res.text}")
    except httpx.HTTPError as exc:
        st.sidebar.error(f"Cannot reach FastAPI at {API_URL}: {exc}")

# Main area: Fetch tasks via GET /todos
try:
    response = httpx.get(f"{API_URL}/todos", timeout=5.0)  # 5 seconds timeout
    response.raise_for_status()
    todos = response.json()
except httpx.HTTPError as exc:
    st.error(f"FastAPI is not running at {API_URL}. Start it first! ({exc})")
    st.stop()

# Count open and done tasks with a plain for loop
open_count = 0
done_count = 0
for todo in todos:
    if todo["status"] == "done":
        done_count += 1
    else:
        open_count += 1

# Shorter equivalent (generator expression: adds 1 for each matching todo without building a list):
# open_count = sum(1 for t in todos if t["status"] != "done")
# done_count = sum(1 for t in todos if t["status"] == "done")

col1, col2, col3 = st.columns(3)
col1.metric("Total", len(todos))
col2.metric("Open", open_count)
col3.metric("Done", done_count)

st.subheader("Tasks from FastAPI")
if todos:
    st.dataframe(todos, use_container_width=True)
else:
    st.info("No tasks yet. Add one from the sidebar.")

st.subheader("Mark a Task Done (PATCH /todos/{id})")
open_todos = [t for t in todos if t["status"] != "done"]
if open_todos:
    selected_id = st.selectbox(
        "Pick an open task",
        options=[t["id"] for t in open_todos],
        format_func=lambda tid: next(f"#{t['id']} - {t['title']}" for t in open_todos if t["id"] == tid),
    )
    if st.button("Mark Done"):
        res = httpx.patch(f"{API_URL}/todos/{selected_id}", json={"status": "done"}, timeout=5.0)  # 5 seconds timeout
        if res.status_code == 200:
            # st.rerun() restarts this script from line 1 so metrics, table, and dropdown refresh from FastAPI.
            st.rerun()
        else:
            st.error(f"Update failed ({res.status_code}): {res.text}")
