# Lab 4: FastAPI Endpoint, Parameterized SQLite & `pytest` (Class 4)

**Goal:** Practice Git branching, FastAPI + Pydantic schemas, parameterized SQLite queries, and `pytest` tests using `tmp_path`.
**Time Box:** 30 minutes.
**Starting Point:** Work in a copy of `day2/class4_ticket_api/` (or directly in a new branch after Class 4 live coding).

---

## Step-by-Step Tasks

1. Create a feature branch in Git before editing:
   ```bash
   git checkout -b feat/ticket-stats
   ```
2. In `schemas.py`, add a `TicketStats` Pydantic model:
   - `total: int`
   - `open: int`
   - `in_progress: int`
   - `done: int`
3. In `db.py`, implement `get_ticket_stats(db_path: Path) -> dict[str, int]`:
   - Query `SELECT status, COUNT(*) AS count FROM tickets GROUP BY status`.
   - Build a dictionary initialized with `{"total": 0, "open": 0, "in_progress": 0, "done": 0}` and fill counts from the query rows.
4. In `main.py`, add `GET /tickets/stats` (placed **before** `GET /tickets/{ticket_id}` so FastAPI does not try to parse `"stats"` as an integer `ticket_id`!):
   - `response_model=TicketStats`
   - Returns `db.get_ticket_stats(application.state.db_path)`.
5. In `test_api.py`, write a `pytest` test `test_ticket_stats(tmp_path: Path)` following **Arrange -> Act -> Assert**:
   - **Arrange:** Create 2 `"open"` tickets and update 1 of them to `"done"`.
   - **Act:** Call `client.get("/tickets/stats")`.
   - **Assert:** Status code is `200`, `total == 2`, `open == 1`, `in_progress == 0`, `done == 1`.
6. Run `pytest -v` and inspect `http://127.0.0.1:8000/docs` to verify `/tickets/stats` appears in OpenAPI docs.

---

## Expected Output

```json
{
  "total": 2,
  "open": 1,
  "in_progress": 0,
  "done": 1
}
```

---

## Check Your Work
- Why must `/tickets/stats` be registered above `/tickets/{ticket_id}` in `main.py`?
- Does `pytest -v` pass with zero writes to the real database file (using `tmp_path`)?
- Does `git status` show only code/test changes (no `.db`, `.env`, or `.venv/`)?

<details>
<summary>Instructor Reference Solution</summary>

In `schemas.py`:
```python
class TicketStats(BaseModel):
    """Aggregate ticket counts by status."""

    total: int
    open: int
    in_progress: int
    done: int
```

In `db.py`:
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

In `main.py` (above `/tickets/{ticket_id}`):
```python
    @application.get("/tickets/stats", response_model=TicketStats)
    def get_stats() -> dict[str, int]:
        return db.get_ticket_stats(application.state.db_path)
```

In `test_api.py`:
```python
def test_ticket_stats(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    t1 = client.post("/tickets", json={"title": "Open task"}).json()
    t2 = client.post("/tickets", json={"title": "Finished task"}).json()
    client.patch(f"/tickets/{t2['id']}", json={"status": "done"})
    _ = t1

    resp = client.get("/tickets/stats")
    assert resp.status_code == 200
    assert resp.json() == {"total": 2, "open": 1, "in_progress": 0, "done": 1}
```

</details>
