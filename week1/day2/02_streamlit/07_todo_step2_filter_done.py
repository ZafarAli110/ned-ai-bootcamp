"""Streamlit 07: Todo UI (Step 2) - Add metrics, status filter, Mark Done, and sessionStorage.

Builds directly on 06_todo_step1_add_list.py.
- Tasks are mirrored to browser `sessionStorage` (key: `ned_todos_step2`), so Refresh
  in the same tab keeps your tasks and "done" updates.
- Closing the tab or opening a second tab starts fresh (data is still trapped in one
  browser tab, not shared or stored in a database). That motivates FastAPI + SQLite in Step 3!
- Inspect in Chrome/Edge DevTools -> Application -> Session Storage.

Run:
    streamlit run 07_todo_step2_filter_done.py               # from inside 02_streamlit/
    streamlit run 02_streamlit/07_todo_step2_filter_done.py  # from inside week1/day2/
"""

import streamlit as st

from browser_storage import hydrate_from_browser, save_to_browser

st.title("Mini Todo App (Step 2: Filter & Mark Done)")
st.caption("Frontend-only (st.session_state + browser sessionStorage). Survives Refresh in this tab, not a new tab.")

DEFAULT_TODOS = [
    {"id": 1, "title": "Learn Git basics", "priority": "high", "status": "done"},
    {"id": 2, "title": "Write first pytest tests", "priority": "medium", "status": "open"},
]

# Hydrate st.session_state.todos from browser sessionStorage once on page load / Refresh.
# Normal Python variables reset on every rerun, st.session_state resets on Refresh,
# and sessionStorage survives Refresh inside the same browser tab.
hydrate_from_browser("todos", "session", "ned_todos_step2", default=DEFAULT_TODOS)

# Sidebar: Add Task form
st.sidebar.header("Add a Task")
with st.sidebar.form("add_todo_form", clear_on_submit=True):
    title = st.text_input("Task title", placeholder="e.g. Build FastAPI backend")
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=1)
    submitted = st.form_submit_button("Add Task")

# Handle form submission and validate non-empty title
if submitted:
    if not title.strip():
        st.sidebar.error("Title cannot be empty.")
    else:
        # Pick max existing ID + 1 (default=0 handles an empty list safely)
        next_id = max((t["id"] for t in st.session_state.todos), default=0) + 1
        st.session_state.todos.append(
            {"id": next_id, "title": title.strip(), "priority": priority, "status": "open"}
        )
        st.sidebar.success("Task added and saved to sessionStorage!")

# Main area: Metrics
todos = st.session_state.todos

# Count open and done tasks explicitly with a for loop (beginner-friendly)
open_count = 0
for t in todos:
    if t["status"] != "done":
        open_count += 1

done_count = 0
for t in todos:
    if t["status"] == "done":
        done_count += 1

# Shorter equivalent (generator expression: sums 1s one by one without building a list):
# open_count = sum(1 for t in todos if t["status"] != "done")
# done_count = sum(1 for t in todos if t["status"] == "done")
#
# Also works as a list comprehension (builds a list of 1s in memory first, then sums it):
# open_count = sum([1 for t in todos if t["status"] != "done"])
# done_count = sum([1 for t in todos if t["status"] == "done"])

col1, col2, col3 = st.columns(3)
col1.metric("Total", len(todos))
col2.metric("Open", open_count)
col3.metric("Done", done_count)

# Filter + Table
status_filter = st.selectbox("Filter by status", ["all", "open", "done"])
# List comprehension filters matching rows; when "all" is selected, show every item
visible = todos if status_filter == "all" else [t for t in todos if t["status"] == status_filter]
st.dataframe(visible, use_container_width=True)

# Mark an open task done
st.subheader("Mark a Task Done")
open_todos = [t for t in todos if t["status"] != "done"]

if open_todos:
    # Store task IDs as option values and use format_func to show "#id - title" in the dropdown
    selected_id = st.selectbox(
        "Pick an open task",
        options=[t["id"] for t in open_todos],
        format_func=lambda tid: next(f"#{t['id']} - {t['title']}" for t in open_todos if t["id"] == tid),
    )
    if st.button("Mark Done"):
        for todo in st.session_state.todos:
            if todo["id"] == selected_id:
                todo["status"] = "done"
        # st.rerun() stops the current pass and immediately re-executes this script from line 1.
        # Without it, the metrics and table above (which already rendered earlier in the script)
        # would still show the old status until the user clicked another button.
        st.rerun()
else:
    st.success("All tasks are done!")

# Mirror the latest task list (including any Mark Done updates) to browser sessionStorage.
save_to_browser("todos", "session", "ned_todos_step2")
