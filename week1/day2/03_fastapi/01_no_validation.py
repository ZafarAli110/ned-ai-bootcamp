"""FastAPI 01: Minimal FastAPI WITHOUT Pydantic validation.

Use this live demo to show what goes wrong when an endpoint accepts a raw dict:
- Missing fields succeed silently
- Wrong types (e.g. title: 12345) get stored
- Invalid priorities ("banana") slip straight into your data

Run (from inside `week1/day2/03_fastapi/`):
    uvicorn 01_no_validation:app --reload

Or run (from inside `week1/day2/`):
    uvicorn 01_no_validation:app --app-dir 03_fastapi --reload

Note on uvicorn syntax:
    uvicorn <filename_without_py>:<FastAPI_variable> --reload
    - Do NOT include `.py` (uvicorn imports it as a Python module).
    - `:app` matches `app = FastAPI(...)` below.
    - Open http://127.0.0.1:8000/docs in your browser.

Try breaking it with curl:
    curl -X POST http://127.0.0.1:8000/todos \
      -H "Content-Type: application/json" \
      -d '{"title": 12345, "priority": "banana"}'
"""

from fastapi import FastAPI

app = FastAPI(title="Todo API (No Validation Yet)")

todos: list[dict] = []


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/todos")
def list_todos():
    return todos


@app.post("/todos")
def create_todo(payload: dict):
    # DANGER: No validation! Empty dict, numbers, or bogus priority all pass.
    todo = {
        "id": len(todos) + 1,
        "title": payload.get("title"),
        "priority": payload.get("priority"),
        "status": "open",
    }
    todos.append(todo)
    return todo
