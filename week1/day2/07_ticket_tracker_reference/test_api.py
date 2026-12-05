"""Automated pytest suite for the Ticket Tracker API using `tmp_path` isolation.

What is `tmp_path`?
- `tmp_path` is a built-in pytest fixture that automatically creates a brand-new,
  empty temporary folder for EACH test function and cleans it up afterward.
- Passing `tmp_path / "test_class4.db"` into `create_app(...)` ensures tests never
  modify or pollute your real `class4_tickets.db` file!
"""

import sys
from pathlib import Path

from fastapi.testclient import TestClient

# Add this folder (`07_ticket_tracker_reference/`) to `sys.path` so `from main import create_app`
# works whether pytest is run from `week1/day2/` or from inside `07_ticket_tracker_reference/`.
REF_DIR = Path(__file__).resolve().parent
if str(REF_DIR) not in sys.path:
    sys.path.insert(0, str(REF_DIR))

from main import create_app


def _make_client(tmp_path: Path) -> TestClient:
    """Create a TestClient backed by a fresh temporary SQLite file."""
    app = create_app(db_path=tmp_path / "test_class4.db")
    return TestClient(app)


def test_health(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_and_list_tickets(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    create_resp = client.post(
        "/tickets",
        json={"title": "Write pytest tests", "description": "Use tmp_path", "priority": "high"},
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["title"] == "Write pytest tests"
    assert created["status"] == "open"

    list_resp = client.get("/tickets")
    assert list_resp.status_code == 200
    items = list_resp.json()
    assert len(items) == 1
    assert items[0]["id"] == created["id"]


def test_filter_tickets_by_priority(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    client.post("/tickets", json={"title": "Low task", "priority": "low"})
    client.post("/tickets", json={"title": "High task", "priority": "high"})

    resp = client.get("/tickets", params={"priority": "high"})
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) == 1
    assert items[0]["title"] == "High task"


def test_update_ticket_status(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    created = client.post("/tickets", json={"title": "Deploy API"}).json()

    patch_resp = client.patch(f"/tickets/{created['id']}", json={"status": "done"})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "done"


def test_missing_ticket_returns_404(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    assert client.get("/tickets/999").status_code == 404
    assert client.patch("/tickets/999", json={"status": "done"}).status_code == 404


def test_invalid_payload_returns_422(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    bad_priority = client.post("/tickets", json={"title": "Bad", "priority": "urgent"})
    assert bad_priority.status_code == 422

    blank_title = client.post("/tickets", json={"title": "   ", "priority": "low"})
    assert blank_title.status_code == 422
