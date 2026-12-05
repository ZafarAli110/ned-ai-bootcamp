"""FastAPI 02: Same as 01_no_validation.py, now WITH Pydantic validation.

Compare side-by-side with `01_no_validation.py`:
- The ONLY change is adding `class TodoCreate(BaseModel)` and changing
  `payload: dict` to `payload: TodoCreate`.
- FastAPI runs Pydantic automatically before `create_todo` starts and returns
  HTTP 422 on missing fields, wrong types, or invalid priority values.

Run (from inside `week1/day2/03_fastapi/`):
    uvicorn 02_with_pydantic:app --reload

Or run (from inside `week1/day2/`):
    uvicorn 02_with_pydantic:app --app-dir 03_fastapi --reload

Try sending the same bad curl request from 01_no_validation.py (now rejected with 422!):
    curl -X POST http://127.0.0.1:8000/todos \
      -H "Content-Type: application/json" \
      -d '{"title": 12345, "priority": "banana"}'
"""

from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Todo API (With Pydantic Validation)")


# Pydantic schema: defines the exact shape and rules for incoming JSON
class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    priority: Literal["low", "medium", "high"] = "medium"


todos: list[dict] = []


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/todos")
def list_todos():
    return todos


@app.post("/todos", status_code=201)
def create_todo(payload: TodoCreate):
    # FastAPI validates `payload` with Pydantic BEFORE this line runs.
    todo = {
        "id": len(todos) + 1,
        "title": payload.title.strip(),
        "priority": payload.priority,
        "status": "open",
    }
    todos.append(todo)
    return todo
