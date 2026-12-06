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
    # Arrange: start with a clean in-memory todo list and test client
    client = _fresh_client()

    # Act (POST): create a todo
    created = client.post("/todos", json={"title": "Practice FastAPI", "priority": "medium"})
    # Assert
    assert created.status_code == 200
    todo_id = created.json()["id"]
    assert created.json()["status"] == "open"

    # Act (PATCH): partial update (send ONLY status)
    patched = client.patch(f"/todos/{todo_id}", json={"status": "done"})
    # Assert: status changed while title & priority stayed intact
    assert patched.status_code == 200
    assert patched.json()["status"] == "done"
    assert patched.json()["title"] == "Practice FastAPI"
    assert patched.json()["priority"] == "medium"

    # Act (PUT with 1 field): full replacement without title & priority
    partial_put = client.put(f"/todos/{todo_id}", json={"status": "done"})
    # Assert: missing fields got wiped to None (proves PUT replaces the whole dict)
    assert partial_put.status_code == 200
    assert partial_put.json()["title"] is None
    assert partial_put.json()["priority"] is None

    # Act (PUT with full dict): replace all fields cleanly
    full_put = client.put(
        f"/todos/{todo_id}",
        json={"title": "Updated FastAPI", "priority": "high", "status": "done"},
    )
    # Assert
    assert full_put.status_code == 200
    assert full_put.json() == {
        "id": todo_id,
        "title": "Updated FastAPI",
        "priority": "high",
        "status": "done",
    }

    # Act (DELETE): remove the todo
    deleted = client.delete(f"/todos/{todo_id}")
    # Assert
    assert deleted.status_code == 200
    assert deleted.json()["id"] == todo_id
    assert client.get("/todos").json() == []


def test_missing_id_returns_error_message():
    # Arrange
    client = _fresh_client()

    # Act
    put_res = client.put("/todos/999", json={"status": "done"})
    patch_res = client.patch("/todos/999", json={"priority": "low"})
    delete_res = client.delete("/todos/999")

    # Assert
    assert put_res.json() == {"error": "Todo not found"}
    assert patch_res.json() == {"error": "Todo not found"}
    assert delete_res.json() == {"error": "Todo not found"}
