"""Unit tests for 01_no_validation.py (GET, POST, PUT, PATCH, DELETE)."""

import importlib
import sys
from pathlib import Path

from fastapi.testclient import TestClient

FASTAPI_DIR = Path(__file__).resolve().parent
if str(FASTAPI_DIR) not in sys.path:
    sys.path.insert(0, str(FASTAPI_DIR))

no_val = importlib.import_module("01_no_validation")


def _fresh_client() -> TestClient:
    no_val.todos.clear()
    return TestClient(no_val.app)


def test_create_put_done_patch_and_delete():
    client = _fresh_client()

    # POST: create a todo
    created = client.post("/todos", json={"title": "Practice FastAPI", "priority": "medium"})
    assert created.status_code == 200
    todo_id = created.json()["id"]
    assert created.json()["status"] == "open"

    # PUT: mark todo done
    marked = client.put(f"/todos/{todo_id}/done")
    assert marked.status_code == 200
    assert marked.json()["status"] == "done"

    # PATCH: partial update (changes priority, keeps title & status)
    patched = client.patch(f"/todos/{todo_id}", json={"priority": "high"})
    assert patched.status_code == 200
    assert patched.json()["priority"] == "high"
    assert patched.json()["title"] == "Practice FastAPI"
    assert patched.json()["status"] == "done"

    # DELETE: remove todo
    deleted = client.delete(f"/todos/{todo_id}")
    assert deleted.status_code == 200
    assert deleted.json()["id"] == todo_id
    assert client.get("/todos").json() == []


def test_missing_id_returns_error_message():
    client = _fresh_client()
    assert client.put("/todos/999/done").json() == {"error": "Todo not found"}
    assert client.patch("/todos/999", json={"priority": "low"}).json() == {"error": "Todo not found"}
    assert client.delete("/todos/999").json() == {"error": "Todo not found"}
