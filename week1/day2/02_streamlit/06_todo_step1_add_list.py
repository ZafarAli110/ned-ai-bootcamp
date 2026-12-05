"""Streamlit 06: Todo UI (Step 1) - Add and list tasks with sessionStorage persistence.

Builds directly on 05_basic_form.py by moving the form into `st.sidebar.form`.

Persistence note:
- `st.session_state.todos` lives in Python server RAM and normally resets on browser Refresh.
- Here we mirror `st.session_state.todos` into browser `sessionStorage` (key: `ned_todos_step1`).
- Refreshing this tab keeps your tasks! Closing the tab or opening a second tab starts fresh.
- Inspect in Chrome/Edge DevTools -> Application -> Session Storage.

Run:
    streamlit run 06_todo_step1_add_list.py               # from inside 02_streamlit/
    streamlit run 02_streamlit/06_todo_step1_add_list.py  # from inside week1/day2/
"""

import streamlit as st

from browser_storage import hydrate_from_browser, save_to_browser

st.title("Mini Todo App (Step 1: Add & List)")
st.caption("Persisted in browser sessionStorage (survives Refresh in this tab; cleared if you close the tab).")

DEFAULT_TODOS = [
    {"id": 1, "title": "Learn Git basics", "priority": "high", "status": "open"},
]

# Hydrate st.session_state.todos from browser sessionStorage once on page load / Refresh.
hydrate_from_browser("todos", "session", "ned_todos_step1", default=DEFAULT_TODOS)

# Sidebar form groups inputs so the script reruns once when Submit is clicked
st.sidebar.header("Add a Task")
with st.sidebar.form("add_todo_form", clear_on_submit=True):
    title = st.text_input("Task title", placeholder="e.g. Practice pytest")
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=1)
    submitted = st.form_submit_button("Add Task")

if submitted:
    if not title.strip():
        st.sidebar.error("Title cannot be empty.")
    else:
        next_id = max((t["id"] for t in st.session_state.todos), default=0) + 1
        st.session_state.todos.append(
            {"id": next_id, "title": title.strip(), "priority": priority, "status": "open"}
        )
        st.sidebar.success("Task added and saved to sessionStorage!")

st.subheader("Your Tasks")
st.dataframe(st.session_state.todos, use_container_width=True)

# Mirror the latest task list back to browser sessionStorage after every rerun.
save_to_browser("todos", "session", "ned_todos_step1")
