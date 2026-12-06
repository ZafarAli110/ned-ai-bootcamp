"""Full-Stack Todo Backend: FastAPI + Pydantic API (run in Terminal 1).

Terminal 1 (from inside `week1/day2/05_fullstack_inmemory/`):
    uvicorn api:app --reload

Or from inside `week1/day2/`:
    uvicorn api:app --app-dir 05_fullstack_inmemory --reload

Terminal 2 (start Streamlit UI):
    streamlit run ui.py                   # from inside 05_fullstack_inmemory/
    streamlit run 05_fullstack_inmemory/ui.py # from inside week1/day2/

Swagger UI:
    http://127.0.0.1:8000/docs
"""

from typing import Literal

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

# Allowed values (like TypeScript union types: "low" | "medium" | "high")
Priority = Literal["low", "medium", "high"]
Status = Literal["open", "in_progress", "done"]


# ---------------------------------------------------------------------------
# PYDANTIC MODELS (FastAPI validates incoming JSON automatically using these!)
# ---------------------------------------------------------------------------
class TodoCreate(BaseModel):
    """Rules for creating a new todo (POST /todos)."""

    title: str = Field(min_length=1, max_length=120)
    priority: Priority = "medium"


class TodoUpdate(BaseModel):
    """Rules for updating an existing todo (PATCH /todos/{todo_id})."""

    status: Status | None = None
    priority: Priority | None = None


class TodoOut(BaseModel):
    """Shape of every todo returned by our API."""

    id: int
    title: str
    priority: Priority
    status: Status


def create_app() -> FastAPI:
    """Create a fresh FastAPI app with an empty in-memory list."""
    application = FastAPI(title="Todo API (Full-Stack Demo)", version="1.0.0")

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
        # Pydantic already validated `payload` against `TodoCreate` before this line runs.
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

    @application.patch("/todos/{todo_id}", response_model=TodoOut)
    def update_todo(todo_id: int, payload: TodoUpdate) -> dict:
        # Pydantic already validated `payload` against `TodoUpdate` before this line runs.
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
        for todo in todos:
            if todo["id"] == todo_id:
                todos.remove(todo)
                return
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    return application


app = create_app()
