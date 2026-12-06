"""Full-Stack Todo Frontend (SQLite): Streamlit UI connected to FastAPI via httpx (run in Terminal 2).

Notice: this file has the EXACT same HTTP calls as `../05_fullstack_inmemory/ui.py`!
Because Streamlit only talks to FastAPI over HTTP, switching the backend from an
in-memory Python list to SQLite required ZERO frontend code changes.

Terminal 1 (start FastAPI + SQLite):
    uvicorn api:app --reload                            # from inside 06_fullstack_db/
    uvicorn api:app --app-dir 06_fullstack_db --reload  # from inside week1/day2/

Terminal 2 (start Streamlit):
    streamlit run ui.py                                 # from inside 06_fullstack_db/
    streamlit run 06_fullstack_db/ui.py                 # from inside week1/day2/
"""

import os

from dotenv import load_dotenv
import httpx  # HTTP client library (like `fetch()` in JS or `HttpClient` in C#)
import streamlit as st

# Load variables from `.env` (if present) before calling `os.getenv(...)`
load_dotenv()

# Backend base URL (configured in `.env`, defaults to local uvicorn on port 8000)
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.title("Mini Todo App (Full-Stack: Streamlit -> FastAPI -> SQLite)")
st.caption(f"Connected to backend: `{API_URL}` (persisted in SQLite `todos.db`)")

# ---------------------------------------------------------------------------
# 1. SIDEBAR FORM: Send POST /todos to FastAPI when user clicks "Add Task"
# ---------------------------------------------------------------------------
st.sidebar.header("Add a Task")
# `st.sidebar.form` batches inputs so typing does not rerun the script on every keystroke.
# `clear_on_submit=True` empties the text box automatically after clicking Submit.
with st.sidebar.form("add_todo_form", clear_on_submit=True):
    title = st.text_input("Task title", placeholder="e.g. Test restarting uvicorn!")
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=1)
    submitted = st.form_submit_button("Add Task")

if submitted:
    # `try / except httpx.HTTPError` prevents the UI from crashing if FastAPI is stopped or times out.
    try:
        # Send JSON body to FastAPI's POST /todos endpoint
        res = httpx.post(
            f"{API_URL}/todos",
            json={"title": title, "priority": priority},
            timeout=5.0,  # 5 seconds timeout so the UI never hangs forever
        )
        # HTTP 201 Created means FastAPI validated the task and saved it in SQLite
        if res.status_code == 201:
            st.sidebar.success("Saved in SQLite via FastAPI!")
            # `st.rerun()` stops this pass and restarts the script from line 1
            # so GET /todos below fetches and displays the newly saved task immediately.
            st.rerun()
        else:
            # e.g. HTTP 422 when Pydantic rejects an empty title
            st.sidebar.error(f"API rejected request ({res.status_code}): {res.text}")
    except httpx.HTTPError as exc:
        st.sidebar.error(f"Cannot reach FastAPI at {API_URL}: {exc}")

# ---------------------------------------------------------------------------
# 2. MAIN AREA: Fetch all saved tasks via GET /todos
# ---------------------------------------------------------------------------
try:
    response = httpx.get(f"{API_URL}/todos", timeout=5.0)  # 5 seconds timeout
    # `raise_for_status()` throws an HTTPError if the server returned 4xx or 5xx
    response.raise_for_status()
    # `.json()` parses the JSON array from FastAPI into a Python list of dicts
    todos = response.json()
except httpx.HTTPError as exc:
    st.error(f"FastAPI is not running at {API_URL}. Start it first! ({exc})")
    # `st.stop()` halts the rest of the script cleanly instead of crashing on undefined `todos`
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

# `st.columns(3)` splits the page into 3 equal side-by-side columns for KPI cards
col1, col2, col3 = st.columns(3)
col1.metric("Total", len(todos))
col2.metric("Open", open_count)
col3.metric("Done", done_count)

st.subheader("Tasks from FastAPI + SQLite")
if todos:
    # `st.dataframe` renders a plain Python list[dict] as a sortable table (no pandas needed)
    st.dataframe(todos, use_container_width=True)
else:
    st.info("No tasks yet. Add one from the sidebar.")

# ---------------------------------------------------------------------------
# 3. MARK A TASK DONE: Send PATCH /todos/{id} to FastAPI
# ---------------------------------------------------------------------------
st.subheader("Mark a Task Done (PATCH /todos/{id})")

# `open_todos` is a normal local variable (`: list[dict]` is a type hint for a list of dicts).
# Collect only tasks that are not done yet.
open_todos: list[dict] = []
for todo in todos:
    if todo["status"] != "done":
        open_todos.append(todo)

if open_todos:
    # Build a lookup dict from task ID -> readable label (e.g. 1 -> "#1 - Learn SQLite")
    labels_by_id: dict[int, str] = {}
    for todo in open_todos:
        labels_by_id[todo["id"]] = f"#{todo['id']} - {todo['title']}"

    # `options` holds the integer IDs (1, 2, ...), while `format_func` is a tiny 1-line
    # function (`lambda`) that tells Streamlit what text to display for each ID.
    selected_id = st.selectbox(
        "Pick an open task",
        options=list(labels_by_id.keys()),
        format_func=lambda tid: labels_by_id[tid],
    )
    if st.button("Mark Done"):
        res = httpx.patch(
            f"{API_URL}/todos/{selected_id}",
            json={"status": "done"},
            timeout=5.0,  # 5 seconds timeout
        )
        if res.status_code == 200:
            # `st.rerun()` restarts this script from line 1 so metrics, table, and dropdown refresh from FastAPI.
            st.rerun()
        else:
            st.error(f"Update failed ({res.status_code}): {res.text}")
else:
    st.success("All tasks are done!")
