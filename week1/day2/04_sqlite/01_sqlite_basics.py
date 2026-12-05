"""SQLite 01: Standalone SQLite CRUD, parameterized queries (?), and .env config.

How to view the generated `.db` file:
- VS Code: install the "SQLite Viewer" extension (`qwtel.sqlite-viewer`),
  then click `demo_todos.db` in the Explorer to inspect tables and rows.
- Terminal CLI (macOS/Linux):
    sqlite3 -header -column demo_todos.db "SELECT * FROM todos;"

Run:
    python 01_sqlite_basics.py            # from inside 04_sqlite/
    python 04_sqlite/01_sqlite_basics.py  # from inside week1/day2/
"""

import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

# Load variables from .env (if present) before calling os.getenv(...)
load_dotenv()

# Read DB path from environment variable (never hardcode secrets or prod paths)
DB_PATH = Path(os.getenv("DEMO_SQLITE_PATH", "demo_todos.db"))


def main() -> None:
    # Start fresh for repeatable classroom demos
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        # 1. CREATE TABLE with PRIMARY KEY
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'medium',
                status TEXT NOT NULL DEFAULT 'open'
            )
            """
        )

        # 2. INSERT 4 rows using parameterized '?' placeholders (prevents SQL injection!)
        # NEVER do: f"INSERT INTO todos (title) VALUES ('{title}')"
        conn.execute(
            "INSERT INTO todos (title, priority) VALUES (?, ?)",
            ("Learn parameterized SQL", "high"),
        )
        conn.execute(
            "INSERT INTO todos (title, priority) VALUES (?, ?)",
            ("Temporary task to delete", "low"),
        )
        conn.execute(
            "INSERT INTO todos (title, priority) VALUES (?, ?)",
            ("Connect SQLite to FastAPI", "medium"),
        )
        conn.execute(
            "INSERT INTO todos (title, priority) VALUES (?, ?)",
            ("Write pytest tests with tmp_path", "high"),
        )

        # 3. SELECT with WHERE
        # Why ("open",) has a trailing comma: in Python, ("open") is just a plain string,
        # while ("open",) is a 1-item tuple (required by sqlite3 for '?' parameters).
        print("--- Open Todos ---")
        rows = conn.execute("SELECT id, title, priority, status FROM todos WHERE status = ?", ("open",)).fetchall()
        for row in rows:
            print(dict(row))

        # 4. UPDATE row #1 to "done"
        conn.execute("UPDATE todos SET status = ? WHERE id = ?", ("done", 1))

        # 5. DELETE row #2 (3 rows remain in demo_todos.db when you open it in SQLite Viewer!)
        # Note: (2,) is a 1-item tuple. Without the comma, (2) is just the int 2 and raises TypeError.
        conn.execute("DELETE FROM todos WHERE id = ?", (2,))

        print("\n--- After UPDATE #1 and DELETE #2 ---")
        remaining = conn.execute("SELECT id, title, priority, status FROM todos").fetchall()
        for row in remaining:
            print(dict(row))

    # Clean up demo file so repo stays clean
    # DB_PATH.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
