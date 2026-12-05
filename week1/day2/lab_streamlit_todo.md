# Day 2 Lab: Frontend-Only Todo UI in Streamlit (+ Home Exercise)

**Time Box:** 25 minutes  
**Reference Files:** `week1/day2/02_streamlit/05_basic_form.py` -> `06_todo_step1_add_list.py` -> `07_todo_step2_filter_done.py`

## Objective
Build a working Streamlit Todo UI stored in `st.session_state` (no backend or database yet), so you learn Streamlit's layout and rerun model and feel why we need FastAPI + SQLite next.

## Requirements
Create `my_labs/todo_ui.py` and run it with `streamlit run my_labs/todo_ui.py`:
1. **Header & Metrics:** Display a page title (`st.title`) and 3 metric columns (`Total`, `Open`, `Done`) using `st.columns(3)`.
2. **Sidebar Form:** Add a sidebar form (`st.sidebar.form`) with:
   - Task title (`st.text_input`)
   - Priority dropdown (`low`, `medium`, `high`)
   - Submit button that rejects empty titles (`st.sidebar.error`) and appends valid tasks to `st.session_state.todos`.
3. **Main Content Area:**
   - Filter tasks by status (`all`, `open`, `done`).
   - Display the filtered list using `st.dataframe(visible)` (plain Python `list[dict]`, no `pandas` needed).
   - Add a dropdown + button to mark an open task as `done` and call `st.rerun()`.
4. **Observation Test:** Add 2 tasks, then press **Refresh** in your browser.
   - With plain `st.session_state`, every task vanishes on Refresh (because it lives only in Python server RAM for that WebSocket tab).
   - With `sessionStorage` (see `06_` and `07_` using `browser_storage.py`), tasks survive Refresh in the same tab, but disappear when you close the tab or open a second tab (why we still need FastAPI + SQLite!).

---

## Take-Home Bonus Exercise: Registration & Login UI in Streamlit
Build a standalone `my_labs/auth_ui.py` with:
- A **sidebar** containing two tabs or a radio toggle: **Register** and **Login**.
- **Register form:** accepts username and password, validates both are non-empty, and saves them in `st.session_state.users` (a Python `dict`).
- **Login form:** checks credentials against `st.session_state.users` and stores the logged-in username in `st.session_state.current_user`.
- **Main content area:** displays `Welcome, <username>!` and a **Logout** button when logged in, or an info prompt when logged out.
