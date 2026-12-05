# Ticket Tracker Reference (Layered FastAPI + Pydantic + SQLite + pytest + Streamlit)

Complete trainer reference app showing clean separation of concerns:
- `schemas.py` — Pydantic validation models (`TicketCreate`, `TicketUpdate`, `TicketOut`)
- `db.py` — Parameterized SQLite queries (`?` placeholders)
- `main.py` — FastAPI routes + `@asynccontextmanager` `lifespan` startup hook
- `ui.py` — Streamlit frontend calling FastAPI over HTTP (`httpx`)
- `test_api.py` — 6 automated `pytest` tests using `tmp_path` isolation
- `__init__.py` — Marks this folder as a Python package (allows dotted imports)

You need **two terminals** running at the same time. **Activate `.venv` in every new terminal first.**

### Activate `.venv` in each terminal
- **From inside `07_ticket_tracker_reference/`:**
  - macOS / Linux: `source ../.venv/bin/activate`
  - Windows (Git Bash): `source ../.venv/Scripts/activate`
  - Windows (PowerShell): `..\.venv\Scripts\Activate.ps1`
- **From inside `week1/day2/`:**
  - macOS / Linux: `source .venv/bin/activate`
  - Windows (Git Bash): `source .venv/Scripts/activate`
  - Windows (PowerShell): `.venv\Scripts\Activate.ps1`

## Option A: Run from inside `07_ticket_tracker_reference/`

**Terminal 1 (FastAPI Backend):**
```bash
uvicorn main:app --reload
```
- Swagger API docs: `http://127.0.0.1:8000/docs`

**Terminal 2 (Streamlit Frontend):**
```bash
streamlit run ui.py
```
- Browser UI: `http://localhost:8501`

**Run Tests:**
```bash
pytest -v test_api.py
```

## Option B: Run from inside `week1/day2/`
```bash
# Terminal 1
uvicorn main:app --app-dir 07_ticket_tracker_reference --reload

# Terminal 2
streamlit run 07_ticket_tracker_reference/ui.py

# Tests
pytest -v 07_ticket_tracker_reference/test_api.py
```

## Inspect the SQLite Database
- **VS Code:** install **SQLite Viewer** (`qwtel.sqlite-viewer`) and click `class4_tickets.db`.
- **Terminal CLI (macOS/Linux):**
  ```bash
  sqlite3 -header -column class4_tickets.db "SELECT * FROM tickets;"
  ```
