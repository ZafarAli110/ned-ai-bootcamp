# Instructor Reference Solution: Lab 4 (`GET /tickets/stats` + `pytest`)

## 1. `schemas.py`
```python
class TicketStats(BaseModel):
    """Aggregate ticket counts by status."""

    total: int
    open: int
    in_progress: int
    done: int
```

## 2. `db.py`
```python
def get_ticket_stats(db_path: Path) -> dict[str, int]:
    """Return total and per-status ticket counts using SQL GROUP BY."""
    counts = {"total": 0, "open": 0, "in_progress": 0, "done": 0}
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) AS count FROM tickets GROUP BY status"
        ).fetchall()
    for row in rows:
        status_name = str(row["status"])
        count = int(row["count"])
        counts["total"] += count
        if status_name in counts:
            counts[status_name] = count
    return counts
```

## 3. `main.py` (register ABOVE `GET /tickets/{ticket_id}`)
```python
    @application.get("/tickets/stats", response_model=TicketStats)
    def get_stats() -> dict[str, int]:
        return db.get_ticket_stats(application.state.db_path)
```

## 4. `test_api.py`
```python
def test_ticket_stats(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    client.post("/tickets", json={"title": "Open task"})
    t2 = client.post("/tickets", json={"title": "Finished task"}).json()
    client.patch(f"/tickets/{t2['id']}", json={"status": "done"})

    resp = client.get("/tickets/stats")
    assert resp.status_code == 200
    assert resp.json() == {"total": 2, "open": 1, "in_progress": 0, "done": 1}
```
