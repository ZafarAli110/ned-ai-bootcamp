"""Unit tests for 01_no_validation.py (GET, POST, PUT, PATCH, DELETE).

Run:
    pytest -v test_01_no_validation.py             # from inside 03_fastapi/
    pytest -v 03_fastapi/test_01_no_validation.py  # from inside week1/day2/
"""

import importlib
import sys
from pathlib import Path

from fastapi.testclient import TestClient

# `Path(__file__).resolve().parent` gets the absolute path of this `03_fastapi/` folder.
# Adding it to `sys.path` lets Python find `01_no_validation.py` even if you run pytest from `week1/day2/`.
FASTAPI_DIR = Path(__file__).resolve().parent
if str(FASTAPI_DIR) not in sys.path:
    sys.path.insert(0, str(FASTAPI_DIR))

# Python syntax does not allow `import 01_no_validation` because module names cannot start with a digit.
# `importlib.import_module(...)` lets us load a module by its string filename instead.
no_val = importlib.import_module("01_no_validation")


def _fresh_client() -> TestClient:
    # `.clear()` is Python's built-in `list` method: empties `no_val.todos` in place (`[]`)
    # so each test starts clean with no leftover todos from previous tests.
    no_val.todos.clear()
    # `TestClient` lets pytest call FastAPI routes directly in memory without starting `uvicorn`.
    return TestClient(no_val.app)


def test_create_patch_put_and_delete():
    client = _fresh_client()

    # POST: create a todo
    created = client.post("/todos", json={"title": "Practice FastAPI", "priority": "medium"})
    assert created.status_code == 200
    todo_id = created.json()["id"]
    assert created.json()["status"] == "open"

    # PATCH: partial update (send ONLY status -> title & priority stay intact)
    patched = client.patch(f"/todos/{todo_id}", json={"status": "done"})
    assert patched.status_code == 200
    assert patched.json()["status"] == "done"
    assert patched.json()["title"] == "Practice FastAPI"
    assert patched.json()["priority"] == "medium"

    # PUT with only one field wipes missing fields to None (proves PUT is a full replacement)
    partial_put = client.put(f"/todos/{todo_id}", json={"status": "done"})
    assert partial_put.status_code == 200
    assert partial_put.json()["title"] is None
    assert partial_put.json()["priority"] is None

    # PUT with the full dict replaces all fields cleanly
    full_put = client.put(
        f"/todos/{todo_id}",
        json={"title": "Updated FastAPI", "priority": "high", "status": "done"},
    )
    assert full_put.status_code == 200
    assert full_put.json() == {
        "id": todo_id,
        "title": "Updated FastAPI",
        "priority": "high",
        "status": "done",
    }

    # DELETE: remove todo
    deleted = client.delete(f"/todos/{todo_id}")
    assert deleted.status_code == 200
    assert deleted.json()["id"] == todo_id
    assert client.get("/todos").json() == []


def test_missing_id_returns_error_message():
    client = _fresh_client()
    assert client.put("/todos/999", json={"status": "done"}).json() == {"error": "Todo not found"}
    assert client.patch("/todos/999", json={"priority": "low"}).json() == {"error": "Todo not found"}
    assert client.delete("/todos/999").json() == {"error": "Todo not found"}
