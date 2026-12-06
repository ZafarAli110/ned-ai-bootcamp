# Week 1, Day 2: Student Guide (Git, pytest, Streamlit, FastAPI & SQLite)

Welcome to Day 2! Today you will turn plain Python scripts into a tested, full-stack **Mini Task/Ticket Tracker** (Streamlit UI + FastAPI backend + SQLite database + `pytest` suite).

---

## 0. Where to Run Every Command

**Run all commands in this guide from inside the `week1/day2/` folder:**

```bash
cd week1/day2
pwd   # macOS/Linux/Git Bash: should end with .../week1/day2
```

If you are already inside `week1/day2` (for example your prompt shows `day2 %`), stay right there!

---

## 1. Create `.venv` & Install Packages (One at a Time)

**What is `venv` and why use it?** `venv` is Python's built-in tool that creates a private `.venv/` folder for this project's packages so libraries you install today never clash with other Python projects on your laptop. Think of it like a separate toolbox for each project (and never commit `.venv/` to Git).

### Step 1: Create and activate a virtual environment (inside `week1/day2/`)
```bash
python -m venv .venv
```
*(On macOS/Linux, use `python3 -m venv .venv` if `python` is not found.)*

Activate `.venv`:
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```
- **Windows (Git Bash):**
  ```bash
  source .venv/Scripts/activate
  ```
- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
Confirm you see `(.venv)` at the start of your terminal prompt before installing anything.

### Step 2: Install each package one by one (and know why we use it)

1. **`pytest`** — Automated test runner that finds `test_*.py` files and runs `assert` checks.
   - *Used in:* `01_pytest/`, `03_fastapi/test_todo_pydantic_api.py`, `06_ticket_tracker_reference/test_api.py`, `07_class5_starter_repo/tests/`
   ```bash
   pip install pytest
   ```

2. **`streamlit`** — Turns plain Python files into interactive browser UIs (no HTML/CSS/JS needed).
   - *Used in:* `02_streamlit/` (`01_` through `07_`), `05_fullstack_todo/ui.py`, `06_ticket_tracker_reference/ui.py`, `07_class5_starter_repo/ui/`
   ```bash
   pip install streamlit
   ```

3. **`fastapi`** — Modern Python web framework for building REST APIs with automatic Swagger `/docs`.
   - *Used in:* `03_fastapi/`, `05_fullstack_todo/api.py`, `06_ticket_tracker_reference/main.py`, `07_class5_starter_repo/app/main.py`
   ```bash
   pip install fastapi
   ```

4. **`uvicorn`** — Local web server that runs your FastAPI application on `http://127.0.0.1:8000`.
   - *Used in:* Running every FastAPI app in Terminal 1 (`uvicorn ... --reload`)
   ```bash
   pip install "uvicorn[standard]"
   ```

5. **`pydantic`** — Validates incoming JSON payloads and returns automatic HTTP `422` errors on bad input.
   - *Used in:* `03_fastapi/todo_pydantic_api.py`, `05_fullstack_todo/api.py`, `06_ticket_tracker_reference/schemas.py`, `07_class5_starter_repo/app/schemas.py`
   ```bash
   pip install pydantic
   ```

6. **`httpx`** — HTTP client library used by Streamlit to call FastAPI and by FastAPI's `TestClient` inside `pytest`.
   - *Used in:* `03_fastapi/test_todo_pydantic_api.py`, `05_fullstack_todo/ui.py`, `06_ticket_tracker_reference/ui.py`, `07_class5_starter_repo/ui/`
   ```bash
   pip install httpx
   ```

7. **`python-dotenv`** — Reads `.env` files so database paths and secrets are never hardcoded in Python files.
   - *Used in:* `04_sqlite/`, `05_fullstack_todo/`, `06_ticket_tracker_reference/`, and `07_class5_starter_repo/`
   ```bash
   pip install python-dotenv
   ```

### Installing multiple packages in one command (space-separated)
You can also pass multiple package names to `pip install` separated by **spaces** (no commas):
```bash
pip install pytest streamlit fastapi "uvicorn[standard]" pydantic httpx python-dotenv
```

### Shortcut with `requirements.txt`
Once you know what each package does, you can install all 7 from the file inside `week1/day2/` with:
```bash
pip install -r requirements.txt
```
- **`-r` (short for `--requirement`)** tells `pip` to **read the list of package names from a file** (`requirements.txt`), instead of trying to install a package literally named `"requirements.txt"`.
*(Or with `uv`: `uv pip install -r requirements.txt`.)*

### Step 3: Create your local `.env` file (inside `week1/day2/`)
We commit `.env.example` as a template, while `.env` stays local (listed in `.gitignore` so secrets and local DB paths never get pushed to GitHub).

Create a new file named `.env` inside `week1/day2/` (in VS Code: right-click `week1/day2/` -> **New File** -> `.env`) and paste the values from `.env.example`:
```env
API_URL=http://127.0.0.1:8000
DB_PATH=class4_tickets.db
DEMO_SQLITE_PATH=demo_todos.db
```
*(Or copy it from the terminal: macOS/Linux/Git Bash `cp .env.example .env`, Windows PowerShell `Copy-Item .env.example .env`.)*

### Step 4: Verify your tools
```bash
pytest --version
streamlit --version
uvicorn --version
```

---

## 2. How to Proceed Through Day 2 (Run from `week1/day2/`)

Follow these steps in order during class:

| Order | Folder / File | What You Learn | Command (run inside `week1/day2/`) |
|---|---|---|---|
| **01** | `01_pytest/` | Unit tests with `pytest` (AAA, edge cases, `pytest.raises`, `@pytest.mark.parametrize`, and testing Day 1's `math_helper.py`) | `pytest -v 01_pytest/` |
| **02** | `02_streamlit/` (`01_` -> `07_`) | Streamlit basics, `st.session_state` vs browser storage (`04_`), basic `st.form` (`05_`), and Frontend-Only Todo Lab (`06_` -> `07_` with `sessionStorage`) | `streamlit run 02_streamlit/01_hello_text.py` *(then `02_`..`07_`)* |
| **03** | `03_fastapi/` | `01_no_validation.py` (break raw `dict`), `02_with_pydantic.py` (add Pydantic `422` validation), then `todo_pydantic_api.py` + `TestClient` tests | Inside `03_fastapi/`: `uvicorn 01_no_validation:app --reload`, `uvicorn 02_with_pydantic:app --reload`, `uvicorn todo_pydantic_api:app --reload` & `pytest -v` |
| **04** | `04_sqlite/` | Standalone SQLite CRUD, `?` parameterized queries (SQL injection prevention), and `.env` | `python 04_sqlite/01_sqlite_basics.py` |
| **05** | `05_fullstack_inmemory/` | **Full-Stack Todo (In-Memory):** Bind Streamlit UI (`ui.py`) to FastAPI + Pydantic (`api.py`) via `httpx` in two terminals (see `05_fullstack_inmemory/README.md`) | Terminal 1: `uvicorn api:app --app-dir 05_fullstack_inmemory --reload` <br> Terminal 2: `streamlit run 05_fullstack_inmemory/ui.py` |
| **06** | `06_fullstack_db/` | **Full-Stack Todo (SQLite DB):** Same Todo app, now backed by SQLite (`todos.db`) so tasks survive `uvicorn` restarts (see `06_fullstack_db/README.md`) | Terminal 1: `uvicorn api:app --app-dir 06_fullstack_db --reload` <br> Terminal 2: `streamlit run 06_fullstack_db/ui.py` |
| **07** | `07_ticket_tracker_reference/` | Complete layered trainer reference (**FastAPI + Pydantic + SQLite + `tmp_path` pytest + Streamlit**) | Terminal 1: `uvicorn main:app --app-dir 07_ticket_tracker_reference --reload` <br> Terminal 2: `streamlit run 07_ticket_tracker_reference/ui.py` <br> Tests: `pytest -v 07_ticket_tracker_reference/test_api.py` |
| **08** | `08_class5_starter_repo/` & `CLASS-5-PROJECT-BRIEF.md` | **Class 5 TA-Led Integration Sprint:** Implement `update_ticket()`, `PATCH /tickets/{ticket_id}`, Streamlit update UI, and 3+ tests | `cd 08_class5_starter_repo && pytest -v` |

---

## 2b. How to Run FastAPI with `uvicorn` (Beginner Guide)

Unlike `python file.py` or `streamlit run file.py`, **`uvicorn` does NOT take a `.py` filename**. It imports your file as a Python module and looks up the `app = FastAPI(...)` object inside it:

```bash
uvicorn <module_without_py>:<app_variable> --reload
```

- **No `.py` extension:** write `04_fastapi_no_validation:app`, **not** `04_fastapi_no_validation.py`.
- **`:app`** refers to the `app = FastAPI(...)` variable inside that file.
- **`--reload`** auto-restarts the server every time you save a file.
- **`--app-dir <folder>`** is only needed when the file lives inside a subfolder (for example, `test/`). If you are already inside `week1/day2/`, do **not** pass `--app-dir week1/day2`.

**Option A: Run from inside the folder itself (simplest, no `--app-dir` needed):**
```bash
cd 03_fastapi
uvicorn 01_no_validation:app --reload
uvicorn todo_pydantic_api:app --reload

# Full-stack Todo in-memory (inside 05_fullstack_inmemory/):
cd ../05_fullstack_inmemory
uvicorn api:app --reload

# Full-stack Todo with SQLite DB (inside 06_fullstack_db/):
cd ../06_fullstack_db
uvicorn api:app --reload

# Ticket Tracker Reference (inside 07_ticket_tracker_reference/):
cd ../07_ticket_tracker_reference
uvicorn main:app --reload
```

**Option B: Run from inside `week1/day2/` using `--app-dir`:**
```bash
# 03_fastapi: no validation yet
uvicorn 01_no_validation:app --app-dir 03_fastapi --reload

# 03_fastapi: Pydantic validation + REST CRUD
uvicorn todo_pydantic_api:app --app-dir 03_fastapi --reload

# 05_fullstack_inmemory: backend API (Terminal 1)
uvicorn api:app --app-dir 05_fullstack_inmemory --reload

# 06_fullstack_db: SQLite backend API (Terminal 1)
uvicorn api:app --app-dir 06_fullstack_db --reload

# 07_ticket_tracker_reference: full SQLite Ticket API (Terminal 1)
uvicorn main:app --app-dir 07_ticket_tracker_reference --reload
```

Once running, open:
- **Health check:** `http://127.0.0.1:8000/health`
- **Interactive Swagger UI:** `http://127.0.0.1:8000/docs`
- Press `Ctrl + C` in the terminal to stop the server.

---

## 3. Troubleshooting Guide

### `Import string "01_no_validation.py" must be in format "<module>:<attribute>"`
- Remove `.py` and add `:app` at the end:
  ```bash
  uvicorn 01_no_validation:app --app-dir 03_fastapi --reload
  ```

### `Error loading ASGI app. Could not import module "01_no_validation"`
- Check `pwd` (you should be inside `week1/day2/`). Do not repeat `week1/day2/` in `--app-dir`; use `--app-dir 03_fastapi`.

### `No such file or directory: 'week1/day2/requirements.txt'` (or file not found)
- You are **already inside `week1/day2/`**, so do not repeat `week1/day2/` in the path!
- Run `pwd` to check where you are. Inside `week1/day2/`, use `requirements.txt`, `test/test_01_pytest_basics.py`, `streamlit/01_hello_text.py`, etc.

### `pytest`, `streamlit`, or `uvicorn` says "command not found"
- Your virtual environment is not activated. Look for `(.venv)` at the start of your prompt.
- Re-run the activate command from Section 1, or run through Python directly: `python -m pytest -v` / `python -m streamlit run ...` / `python -m uvicorn ...`.

### Windows PowerShell blocks `.venv\Scripts\Activate.ps1`
- Switch to **Git Bash** and run `source .venv/Scripts/activate`, or allow local scripts once in PowerShell:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```

### `ModuleNotFoundError: No module named 'fastapi'` (or `streamlit` / `httpx`)
- Your terminal or VS Code is using a different Python than `.venv`.
- Run `which python` (Mac/Linux) or `where python` (Windows) and verify it points inside `.venv`. Then install the missing package (`pip install fastapi`).

### `Address already in use` (Port `8000` or `8501` busy)
- Another `uvicorn` or `streamlit` server is still running in another terminal. Stop it with `Ctrl + C`, run on another port (`--port 8001`), or run our helper script from inside `week1/day2/`:
  - **macOS / Linux:**
    ```bash
    ./scripts/kill_port.sh        # frees port 8000 (FastAPI)
    ./scripts/kill_port.sh 8501   # frees port 8501 (Streamlit)
    ```
  - **Windows (PowerShell):**
    ```powershell
    .\scripts\kill_port.ps1       # frees port 8000 (FastAPI)
    .\scripts\kill_port.ps1 8501  # frees port 8501 (Streamlit)
    ```

### Streamlit shows "Cannot reach FastAPI at `http://127.0.0.1:8000`"
- FastAPI and Streamlit must run in **two separate terminals** at the same time.
- Check Terminal 1 shows `Uvicorn running on http://127.0.0.1:8000` and open `http://127.0.0.1:8000/health` in your browser to confirm `{"status": "ok"}`.

### HTTP `422 Unprocessable Content` vs `404 Not Found`
- **`422`:** Pydantic rejected your JSON body (e.g., blank `title`, invalid `priority` not in `low`/`medium`/`high`, or missing required field). Read the response JSON `detail` field to see why.
- **`404`:** Your URL path or ID does not exist (e.g., `PATCH /todos/999` or a typo in the endpoint).

### Accidentally staged `.venv/`, `.env`, or `*.db` in Git
- Never commit virtual environments, secrets, or local database files. Keep `.venv/`, `.env`, `*.db`, and `__pycache__/` in `.gitignore`.
- If you already ran `git add .`, unstage everything before committing:
  ```bash
  git reset
  git status
  ```
