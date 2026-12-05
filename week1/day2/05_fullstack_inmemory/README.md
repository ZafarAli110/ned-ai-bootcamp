# Full-Stack Todo App (FastAPI + Streamlit)

This folder connects a **FastAPI + Pydantic backend** (`api.py`) to a **Streamlit frontend** (`ui.py`) over HTTP using `httpx`.

You need **two terminals** running at the same time. **Each new terminal must activate `.venv` first** (look for `(.venv)` at the start of your prompt before running `uvicorn` or `streamlit`).

### Activate `.venv` in each terminal
- **From inside `05_fullstack_inmemory/`:**
  - macOS / Linux: `source ../.venv/bin/activate`
  - Windows (Git Bash): `source ../.venv/Scripts/activate`
  - Windows (PowerShell): `..\.venv\Scripts\Activate.ps1`
- **From inside `week1/day2/`:**
  - macOS / Linux: `source .venv/bin/activate`
  - Windows (Git Bash): `source .venv/Scripts/activate`
  - Windows (PowerShell): `.venv\Scripts\Activate.ps1`

## Option A: Run from inside `05_fullstack_inmemory/`

**Terminal 1 (FastAPI Backend):**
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

**Terminal 1 (FastAPI Backend):**
```bash
uvicorn api:app --app-dir 05_fullstack_inmemory --reload
```

**Terminal 2 (Streamlit Frontend):**
```bash
streamlit run 05_fullstack_inmemory/ui.py
```

---

## What to Try in Class
1. Add 2 tasks in Streamlit and mark 1 task done.
2. **Refresh the browser** (or open a second tab at `http://localhost:8501`): your tasks stay because FastAPI owns the data now!
3. Open `http://127.0.0.1:8000/todos` to see the raw JSON returned by FastAPI.
4. Stop and restart `uvicorn` (`Ctrl + C` then re-run): tasks reset because `api.py` still uses an in-memory Python list. See `../06_fullstack_db/` to add SQLite persistence so data survives server restarts too.
