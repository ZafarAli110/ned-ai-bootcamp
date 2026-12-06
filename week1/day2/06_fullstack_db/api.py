"""Full-Stack Todo Backend (SQLite): FastAPI + Pydantic + SQLite (run in Terminal 1).

Compare with `../05_fullstack_inmemory/api.py`:
- The endpoints and Pydantic models are identical.
- Only the storage changed: instead of a Python list in RAM, every todo is saved
  in a SQLite `.db` file using parameterized `?` queries.
- Result: restarting `uvicorn` no longer wipes your todos!

Terminal 1 (from inside `week1/day2/06_fullstack_db/`):
    source ../.venv/bin/activate
    uvicorn api:app --reload

Or from inside `week1/day2/`:
    uvicorn api:app --app-dir 06_fullstack_db --reload

Terminal 2 (start Streamlit UI):
    streamlit run ui.py                  # from inside 06_fullstack_db/
    streamlit run 06_fullstack_db/ui.py  # from inside week1/day2/

Swagger UI:
    http://127.0.0.1:8000/docs

Inspect the `.db` file:
    - VS Code extension: "SQLite Viewer" (`qwtel.sqlite-viewer`)
    - Terminal CLI: sqlite3 -header -column todos.db "SELECT * FROM todos;"
"""

import os
import sqlite3
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

# `load_dotenv()` reads key=value lines from a local `.env` file (if one exists)
# and loads them so `os.getenv(...)` can read them.
load_dotenv()

# `os.getenv("TODO_DB_PATH", "todos.db")` looks up TODO_DB_PATH in `.env` or your OS;
# if it is not set, it uses the fallback value "todos.db".
# `Path(...)` wraps the filename in a cross-platform path object (works on Windows & macOS/Linux).
DEFAULT_DB_PATH = Path(os.getenv("TODO_DB_PATH", "todos.db"))

# `Literal[...]` restricts a string to ONLY these exact allowed values.
# Sending anything else (like "banana") triggers an automatic HTTP 422 validation error.
Priority = Literal["low", "medium", "high"]
Status = Literal["open", "in_progress", "done"]


# ---------------------------------------------------------------------------
# PYDANTIC MODELS (Schemas)
# Any class inheriting from `BaseModel` defines the exact fields and types
# expected in JSON requests and responses. FastAPI runs Pydantic automatically
# BEFORE entering your route function.
# ---------------------------------------------------------------------------
class TodoCreate(BaseModel):
    """Expected JSON body for POST /todos."""

    # `Field(min_length=1, max_length=120)` requires a non-empty string up to 120 chars.
    title: str = Field(min_length=1, max_length=120)
    # Default value is "medium" if the caller does not send `priority`.
    priority: Priority = "medium"


class TodoUpdate(BaseModel):
    """Expected JSON body for PATCH /todos/{todo_id}."""

    # `Status | None = None` means this field is OPTIONAL (can be a valid Status, or omitted/None).
    status: Status | None = None
    priority: Priority | None = None


class TodoOut(BaseModel):
    """JSON shape returned by our API for every todo item."""

    id: int
    title: str
    priority: Priority
    status: Status


# ---------------------------------------------------------------------------
# SQLITE DATABASE HELPERS
# ---------------------------------------------------------------------------
def _connect(db_path: Path) -> sqlite3.Connection:
    """Open a connection to the SQLite `.db` file (creates the file if it does not exist)."""
    conn = sqlite3.connect(db_path)
    # By default, SQLite returns each row as a plain tuple: (1, "Buy milk", "high", "open").
    # Setting `row_factory = sqlite3.Row` lets us read columns by name (`row["title"]`)
    # and convert a row into a normal Python dict with `dict(row)`.
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    """Create the `todos` table on startup if it does not exist yet."""
    # `with _connect(db_path) as conn:` opens the DB connection and automatically
    # saves (commits) all changes when the `with` block exits without errors.
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,   -- unique number assigned automatically (1, 2, 3...)
                title TEXT NOT NULL,                    -- required text column
                priority TEXT NOT NULL DEFAULT 'medium',-- defaults to 'medium' if omitted
                status TEXT NOT NULL DEFAULT 'open'     -- defaults to 'open' if omitted
            )
            """
        )


# ---------------------------------------------------------------------------
# FASTAPI APP FACTORY
# Putting app setup inside `create_app(db_path)` lets automated tests pass a
# temporary database path so tests never modify your real `todos.db`.
# ---------------------------------------------------------------------------
def create_app(db_path: Path | None = None) -> FastAPI:
    # If caller passed a custom `db_path` (like in pytest), use it; otherwise use DEFAULT_DB_PATH.
    resolved_db = db_path or DEFAULT_DB_PATH
    init_db(resolved_db)

    application = FastAPI(title="Todo API (Full-Stack + SQLite)", version="1.0.0")

    # `@application.get("/health")` is a decorator that maps HTTP GET /health to this function.
    @application.get("/health")
    def health() -> dict[str, str]:
        """Quick check to verify the API server is running."""
        return {"status": "ok"}

    # `response_model=list[TodoOut]` tells FastAPI this route returns a JSON array of TodoOut objects
    # and documents that exact shape in Swagger `/docs`.
    @application.get("/todos", response_model=list[TodoOut])
    def list_todos(status_filter: Status | None = None) -> list[dict]:
        """Return all todos, or filter with a query param like `/todos?status_filter=open`."""
        with _connect(resolved_db) as conn:
            if status_filter is None:
                # `conn.execute(sql)` runs the SQL and returns a Cursor object (a handle to the query results).
                # `.fetchall()` reads ALL matching rows from that cursor into a Python list.
                rows = conn.execute(
                    "SELECT id, title, priority, status FROM todos ORDER BY id"
                ).fetchall()
            else:
                # Always pass user values via `?` placeholders (never f-strings) to prevent SQL injection.
                # `(status_filter,)` has a trailing comma because Python needs a comma to make a 1-item tuple.
                rows = conn.execute(
                    "SELECT id, title, priority, status FROM todos WHERE status = ? ORDER BY id",
                    (status_filter,),
                ).fetchall()

        # `result` is a normal local variable (`: list[dict]` is a type hint for a list of dicts).
        # Convert each `sqlite3.Row` into a plain Python `dict` so FastAPI can serialize it to JSON.
        result: list[dict] = []
        for row in rows:
            result.append(dict(row))
        return result

    # `status_code=status.HTTP_201_CREATED` returns HTTP 201 (Created) instead of the default 200.
    @application.post("/todos", response_model=TodoOut, status_code=status.HTTP_201_CREATED)
    def create_todo(payload: TodoCreate) -> dict:
        """Create a new todo in SQLite. FastAPI validates `payload` with TodoCreate before this runs."""
        cleaned = payload.title.strip()
        if not cleaned:
            # `HTTPException` stops this function immediately and sends an HTTP error + JSON detail.
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Title cannot be blank whitespace.",
            )

        with _connect(resolved_db) as conn:
            # A `cursor` is the object returned by `conn.execute(...)` that tracks the SQL statement
            # we just ran. It lets us fetch rows OR read metadata like `lastrowid` and `rowcount`.
            cursor = conn.execute(
                "INSERT INTO todos (title, priority, status) VALUES (?, ?, ?)",
                (cleaned, payload.priority, "open"),
            )
            # `cursor.lastrowid` holds the auto-generated `id` SQLite just assigned to the inserted row.
            new_id = cursor.lastrowid

            # `.fetchone()` reads a single matching row from the cursor (or returns None if not found).
            row = conn.execute(
                "SELECT id, title, priority, status FROM todos WHERE id = ?",
                (new_id,),
            ).fetchone()
        return dict(row)

    # `{todo_id}` in the URL is a path parameter: `/todos/3` passes `todo_id=3` (as an int).
    @application.patch("/todos/{todo_id}", response_model=TodoOut)
    def update_todo(todo_id: int, payload: TodoUpdate) -> dict:
        """Update status and/or priority for one todo, or return HTTP 404 if the ID does not exist."""
        with _connect(resolved_db) as conn:
            existing = conn.execute(
                "SELECT id, title, priority, status FROM todos WHERE id = ?",
                (todo_id,),
            ).fetchone()
            if existing is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

            # If the caller only sent `{"status": "done"}`, `payload.priority` is None,
            # so we keep `existing["priority"]` unchanged.
            new_status = payload.status if payload.status is not None else existing["status"]
            new_priority = payload.priority if payload.priority is not None else existing["priority"]

            conn.execute(
                "UPDATE todos SET status = ?, priority = ? WHERE id = ?",
                (new_status, new_priority, todo_id),
            )
            updated = conn.execute(
                "SELECT id, title, priority, status FROM todos WHERE id = ?",
                (todo_id,),
            ).fetchone()
        return dict(updated)

    # `status.HTTP_204_NO_CONTENT` is the standard REST status for a successful DELETE (empty body).
    @application.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_todo(todo_id: int) -> None:
        """Delete a todo by ID, or return HTTP 404 if that ID does not exist."""
        with _connect(resolved_db) as conn:
            cursor = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
            # `cursor.rowcount` is the number of rows affected by DELETE/UPDATE (0 means ID was not found).
            if cursor.rowcount == 0:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    return application


# Default FastAPI instance that `uvicorn api:app --reload` imports and serves.
app = create_app()
