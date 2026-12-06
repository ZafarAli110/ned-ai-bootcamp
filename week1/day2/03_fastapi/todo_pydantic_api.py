"""FastAPI 03: Full RESTful Todo CRUD API with Pydantic validation (in-memory list).

Where does Pydantic validation happen?
- You do NOT call a `validate()` function manually!
- FastAPI reads the type hints (`payload: TodoCreate`, `payload: TodoUpdate`) and
  automatically validates incoming JSON with Pydantic BEFORE your endpoint function runs.
- If the JSON is invalid (missing title, wrong type, priority="banana"), FastAPI
  automatically rejects the request with HTTP 422 and exact field error details.

Run (from inside `week1/day2/03_fastapi/`):
    uvicorn todo_pydantic_api:app --reload

Or run (from inside `week1/day2/`):
    uvicorn todo_pydantic_api:app --app-dir 03_fastapi --reload

Open Swagger UI:
    http://127.0.0.1:8000/docs

Run tests:
    pytest -v test_todo_pydantic_api.py             # from inside 03_fastapi/
    pytest -v 03_fastapi/test_todo_pydantic_api.py  # from inside week1/day2/
"""

from typing import Literal

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

# Allowed values (like TypeScript union types: "low" | "medium" | "high")
Priority = Literal["low", "medium", "high"]
Status = Literal["open", "in_progress", "done"]


# ---------------------------------------------------------------------------
# PYDANTIC MODELS (Input & Output Validation Schemas)
# ---------------------------------------------------------------------------
class TodoCreate(BaseModel):
    """Rules for creating a new todo (POST /todos)."""

    # Required string, at least 1 character and at most 120 characters.
    # Sending `{"title": ""}` or `{"title": 12345}` automatically returns HTTP 422.
    title: str = Field(min_length=1, max_length=120)

    # Optional field: defaults to "medium". Only "low", "medium", or "high" allowed.
    # Sending `{"priority": "banana"}` automatically returns HTTP 422.
    priority: Priority = "medium"


class TodoUpdate(BaseModel):
    """Rules for updating an existing todo (PATCH /todos/{todo_id})."""

    # Both fields are optional so the caller can update status, priority, or both.
    status: Status | None = None
    priority: Priority | None = None


class TodoOut(BaseModel):
    """Shape of every todo returned by our API."""

    id: int
    title: str
    priority: Priority
    status: Status


# ---------------------------------------------------------------------------
# FASTAPI APP FACTORY
# ---------------------------------------------------------------------------
def create_app() -> FastAPI:
    """Create a fresh FastAPI app with an empty in-memory list (clean for pytest)."""
    application = FastAPI(title="Todo API (Pydantic + In-Memory)", version="1.0.0")

    # In-memory storage (resets when uvicorn restarts; SQLite fixes this in 04_sqlite/)
    todos: list[dict] = []
    # Keep next_id inside a dict so inner functions can update it cleanly
    counter = {"next_id": 1}

    @application.get("/health")
    def health() -> dict[str, str]:
        # `-> dict[str, str]` is a return type hint: this function returns a dict with string keys and values.
        return {"status": "ok"}

    @application.get("/todos", response_model=list[TodoOut])
    def list_todos(status_filter: Status | None = None) -> list[dict]:
        # `status_filter: Status | None = None` is an optional query parameter (e.g. /todos?status_filter=open).
        if status_filter is None:
            return todos

        # `matching` is just a normal local variable initialized to an empty list `[]`.
        # `: list[dict]` is a type hint saying this list will store dictionary items.
        matching: list[dict] = []
        for todo in todos:
            if todo["status"] == status_filter:
                matching.append(todo)
        return matching

    @application.post("/todos", response_model=TodoOut, status_code=status.HTTP_201_CREATED)
    def create_todo(payload: TodoCreate) -> dict:
        # Notice: by the time Python reaches this line, Pydantic has ALREADY validated
        # `payload` against `TodoCreate` (non-empty string title, valid priority).
        # We only add one extra check for whitespace-only titles like "   ".
        cleaned = payload.title.strip()
        if not cleaned:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Title cannot be blank whitespace.",
            )

        todo = {
            "id": counter["next_id"],
            "title": cleaned,
            "priority": payload.priority,
            "status": "open",
        }
        counter["next_id"] += 1
        todos.append(todo)
        return todo

    # PUT vs PATCH (Live Swagger /docs demo):
    # 1. POST /todos    -> {"title": "Learn FastAPI", "priority": "high"}
    # 2. PATCH /todos/1 -> {"status": "done"}
    #    Only `status` changes; `title` and `priority` stay untouched (partial update).
    # 3. PUT /todos/1   -> {"status": "done"}
    #    Rejected with 422 because PUT requires the full object (`title` is required).
    # 4. PUT /todos/1   -> {"title": "Brand New Task"}
    #    Replaces the whole todo: `priority` resets to "medium" and `status` resets to "open".
    @application.put("/todos/{todo_id}", response_model=TodoOut)
    def replace_todo(todo_id: int, payload: TodoCreate) -> dict:
        cleaned = payload.title.strip()
        if not cleaned:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Title cannot be blank whitespace.",
            )
        for todo in todos:
            if todo["id"] == todo_id:
                todo["title"] = cleaned
                todo["priority"] = payload.priority
                todo["status"] = "open"
                return todo
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    @application.patch("/todos/{todo_id}", response_model=TodoOut)
    def update_todo(todo_id: int, payload: TodoUpdate) -> dict:
        # Pydantic already validated `payload` against `TodoUpdate` before this line runs.
        # Partial update: only fields provided in `payload` are modified.
        for todo in todos:
            if todo["id"] == todo_id:
                if payload.status is not None:
                    todo["status"] = payload.status
                if payload.priority is not None:
                    todo["priority"] = payload.priority
                return todo
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    @application.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_todo(todo_id: int) -> None:
        # Loop over todos; if we find the matching ID, remove it from the list.
        for todo in todos:
            if todo["id"] == todo_id:
                todos.remove(todo)
                return
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    return application


app = create_app()
