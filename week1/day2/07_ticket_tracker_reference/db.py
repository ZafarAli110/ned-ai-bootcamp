"""Parameterized SQLite persistence helpers for the Ticket Tracker API.

Keeping all SQL inside `db.py` means `main.py` (FastAPI) and `ui.py` (Streamlit)
never write raw SQL directly.
"""

import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _connect(db_path: Path) -> sqlite3.Connection:
    """Open a SQLite connection (creates the `.db` file if it does not exist yet)."""
    conn = sqlite3.connect(db_path)
    # `sqlite3.Row` lets us access columns by name (`row["title"]`) and convert with `dict(row)`.
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    """Create the `tickets` table if it does not already exist."""
    # Ensure parent folders exist before opening the `.db` file.
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'medium',
                status TEXT NOT NULL DEFAULT 'open',
                created_at TEXT NOT NULL
            )
            """
        )
        # Save table creation to disk.
        conn.commit()


def create_ticket(
    db_path: Path,
    title: str,
    description: str = "",
    priority: str = "medium",
) -> dict[str, Any]:
    """Insert a new ticket using parameterized `?` SQL and return the created row."""
    # Store timestamps in standard UTC ISO-8601 format (e.g. "2026-12-06T09:15:00+00:00").
    created_at = datetime.now(UTC).isoformat()
    with _connect(db_path) as conn:
        # `cursor` is the handle returned by `conn.execute(...)` that tracks the SQL statement.
        cursor = conn.execute(
            """
            INSERT INTO tickets (title, description, priority, status, created_at)
            VALUES (?, ?, ?, 'open', ?)
            """,
            (title.strip(), description.strip(), priority, created_at),
        )
        conn.commit()
        # `cursor.lastrowid` gives us the auto-incremented `id` SQLite just assigned.
        ticket_id = cursor.lastrowid
        # `(ticket_id,)` has a trailing comma to make a 1-item tuple.
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(row)


def list_tickets(
    db_path: Path,
    priority: str | None = None,
    status: str | None = None,
) -> list[dict[str, Any]]:
    """Return tickets ordered newest first, with optional priority/status filters."""
    # Build safe dynamic WHERE clauses: column names are hardcoded strings,
    # while user values always go into `params` for `?` placeholders.
    clauses: list[str] = []
    params: list[str] = []
    if priority is not None:
        clauses.append("priority = ?")
        params.append(priority)
    if status is not None:
        clauses.append("status = ?")
        params.append(status)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"SELECT * FROM tickets {where_sql} ORDER BY id DESC"

    with _connect(db_path) as conn:
        # `.fetchall()` reads all matching rows from the cursor into a list.
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def get_ticket(db_path: Path, ticket_id: int) -> dict[str, Any] | None:
    """Fetch a single ticket by ID, or return None if not found."""
    with _connect(db_path) as conn:
        # `.fetchone()` returns a single sqlite3.Row, or None if no row matched.
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(row) if row is not None else None


def update_ticket(
    db_path: Path,
    ticket_id: int,
    status: str | None = None,
    priority: str | None = None,
) -> dict[str, Any] | None:
    """Update status and/or priority for a ticket; return None if ticket is missing."""
    existing = get_ticket(db_path, ticket_id)
    if existing is None:
        return None

    # Keep the existing database value whenever the caller omitted that field in PATCH.
    new_status = status if status is not None else existing["status"]
    new_priority = priority if priority is not None else existing["priority"]

    with _connect(db_path) as conn:
        conn.execute(
            "UPDATE tickets SET status = ?, priority = ? WHERE id = ?",
            (new_status, new_priority, ticket_id),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(row)
