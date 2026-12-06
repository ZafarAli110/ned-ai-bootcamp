"""FastAPI 03 Tests: Endpoint tests using TestClient (Arrange-Act-Assert).

Why TestClient?
- TestClient lets pytest send fake HTTP requests (GET, POST, PATCH, DELETE)
  directly to our FastAPI app in memory, WITHOUT starting `uvicorn` or opening a port.
- Calling `create_app()` inside each test gives every test a brand-new, empty
  in-memory list so tests never leak data into each other.

Run:
    pytest -v test_todo_pydantic_api.py             # from inside 03_fastapi/
    pytest -v 03_fastapi/test_todo_pydantic_api.py  # from inside week1/day2/
"""

from fastapi.testclient import TestClient

from todo_pydantic_api import create_app


def test_health_endpoint():
    # Arrange: create a fresh in-memory client
    client = TestClient(create_app())

    # Act: send GET /health
    response = client.get("/health")

    # Assert: check HTTP status code and JSON body
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_list_todos():
    client = TestClient(create_app())

    # POST /todos should return HTTP 201 Created with the new record
    created = client.post("/todos", json={"title": "Learn FastAPI", "priority": "high"})
    assert created.status_code == 201
    body = created.json()
    assert body["id"] == 1
    assert body["title"] == "Learn FastAPI"
    assert body["status"] == "open"

    # GET /todos should now contain the 1 created item
    listed = client.get("/todos")
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_create_todo_rejects_invalid_priority_with_422():
    # Pydantic validates the request JSON before our route function even runs.
    # "banana" is not in Literal["low", "medium", "high"], so FastAPI returns 422.
    client = TestClient(create_app())
    response = client.post("/todos", json={"title": "Bad priority", "priority": "banana"})
    assert response.status_code == 422


def test_create_todo_rejects_blank_whitespace_title_with_422():
    client = TestClient(create_app())
    response = client.post("/todos", json={"title": "   ", "priority": "medium"})
    assert response.status_code == 422


def test_put_replaces_entire_todo_and_missing_id_returns_404():
    # Arrange: create a todo and mark it done
    client = TestClient(create_app())
    created = client.post("/todos", json={"title": "Old title", "priority": "low"}).json()
    client.patch(f"/todos/{created['id']}", json={"status": "done"})

    # Act: PUT replaces the entire resource with new title & priority
    replaced = client.put(
        f"/todos/{created['id']}",
        json={"title": "Replaced title", "priority": "high"},
    )
    missing = client.put("/todos/999", json={"title": "Nope", "priority": "low"})

    # Assert: full replacement resets status to "open", missing ID returns 404
    assert replaced.status_code == 200
    assert replaced.json()["title"] == "Replaced title"
    assert replaced.json()["priority"] == "high"
    assert replaced.json()["status"] == "open"
    assert missing.status_code == 404


def test_update_todo_and_missing_id_returns_404():
    client = TestClient(create_app())
    created = client.post("/todos", json={"title": "Wire Streamlit"}).json()

    # Happy path: updating an existing ID returns 200 OK
    updated = client.patch(f"/todos/{created['id']}", json={"status": "done"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "done"

    # Missing resource: updating a non-existent ID must return 404 Not Found
    missing = client.patch("/todos/999", json={"status": "done"})
    assert missing.status_code == 404


def test_delete_todo_removes_item_and_returns_204():
    client = TestClient(create_app())
    created = client.post("/todos", json={"title": "Temporary task"}).json()

    # HTTP 204 means "No Content" (succeeded, nothing to return in body)
    deleted = client.delete(f"/todos/{created['id']}")
    assert deleted.status_code == 204

    # Confirm the list is now empty
    assert client.get("/todos").json() == []
