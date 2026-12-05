# Full-Stack Todo App with SQLite (FastAPI + SQLite + Streamlit)

This folder upgrades `../05_fullstack_inmemory/` so FastAPI stores todos in a **SQLite database** (`todos.db`) instead of an in-memory Python list. Notice that `ui.py` stays almost identical: the frontend does not care how the backend stores data!

You need **two terminals** running at the same time. **Each new terminal must activate `.venv` first** (look for `(.venv)` at the start of your prompt before running `uvicorn` or `streamlit`).

### Activate `.venv` in each terminal
- **From inside `06_fullstack_db/`:**
  - macOS / Linux: `source ../.venv/bin/activate`
  - Windows (Git Bash): `source ../.venv/Scripts/activate`
  - Windows (PowerShell): `..\.venv\Scripts\Activate.ps1`
- **From inside `week1/day2/`:**
  - macOS / Linux: `source .venv/bin/activate`
  - Windows (Git Bash): `source .venv/Scripts/activate`
  - Windows (PowerShell): `.venv\Scripts\Activate.ps1`

## Option A: Run from inside `06_fullstack_db/`

**Terminal 1 (FastAPI + SQLite Backend):**
```bash
uvicorn api:app --reload
```
- API health check: `http://127.0.0.1:8000/health`
- Swagger API docs: `http://127.0.0.1:8000/docs`

**Terminal 2 (Streamlit Frontend):**
```bash
streamlit run ui.py
```
- Browser UI: `http://localhost:8501`

---

## Option B: Run from inside `week1/day2/`

**Terminal 1 (FastAPI + SQLite Backend):**
```bash
uvicorn api:app --app-dir 06_fullstack_db --reload
```

**Terminal 2 (Streamlit Frontend):**
```bash
streamlit run 06_fullstack_db/ui.py
```

---

## What to Try in Class
1. Add 2 tasks in Streamlit and mark 1 task done.
2. **Stop `uvicorn` (`Ctrl + C`) and start it again**, then refresh Streamlit: **your tasks are still there!**
3. Inspect the saved `todos.db` file:
   - **VS Code:** install **SQLite Viewer** (`qwtel.sqlite-viewer`) and click `todos.db`.
   - **Terminal CLI (macOS/Linux):**
     ```bash
     sqlite3 -header -column todos.db "SELECT * FROM todos;"
     ```
