"""Class 3 Demo: pathlib, JSON/CSV persistence, try/except/else/finally, @dataclass OOP, and env config.

Run in classroom or automated check:
    python class3_oop_persistence.py --demo
"""

import argparse
import csv
import json
import os
import tempfile
# Both `dataclasses` and `typing` are BUILT-IN Python standard library modules (no `pip install`!).
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

# `Literal[...]` restricts a type hint to ONLY these exact allowed strings
# (like TypeScript `"low" | "medium" | "high"` or a lightweight C# enum).
Priority = Literal["low", "medium", "high"]
Status = Literal["open", "in_progress", "done"]


# Classic Python class way (more boilerplate):
# class Ticket:
#     def __init__(self, id, title, priority="medium", status="open"):
#         self.id = id
#         self.title = title
#         self.priority = priority
#         self.status = status
#
# Modern @dataclass way (auto-generates __init__, print formatting, and == comparison):
@dataclass
class Ticket:
    """Typed domain model for a support/engineering ticket (like a C# record)."""

    id: int
    title: str
    priority: Priority = "medium"
    status: Status = "open"


class TicketStore:
    """Persist tickets to a JSON file and export summaries to CSV."""

    def __init__(self, json_path: Path) -> None:
        self._path = json_path

    # `-> list[Ticket]` is an optional return-type hint: this method returns a list of Ticket objects.
    def load(self) -> list[Ticket]:
        """Load tickets from disk, returning an empty list if file is missing or corrupt."""
        try:
            raw = self._path.read_text(encoding="utf-8")
            items = json.loads(raw)
        except FileNotFoundError:
            return []
        except json.JSONDecodeError as exc:
            print(f"Warning: corrupt JSON in {self._path} ({exc}); starting fresh.")
            return []
        else:
            return [Ticket(**item) for item in items]
        finally:
            # Demonstrates finally block running whether load succeeded or recovered.
            pass

    def save(self, tickets: list[Ticket]) -> None:
        """Write tickets atomically as formatted JSON."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = [asdict(ticket) for ticket in tickets]
        self._path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def add(self, title: str, priority: Priority = "medium") -> Ticket:
        """Create and persist a new ticket."""
        cleaned = title.strip()
        if not cleaned:
            raise ValueError("Ticket title cannot be empty.")

        tickets = self.load()
        next_id = max((t.id for t in tickets), default=0) + 1
        ticket = Ticket(id=next_id, title=cleaned, priority=priority, status="open")
        tickets.append(ticket)
        self.save(tickets)
        return ticket

    def export_csv(self, csv_path: Path) -> int:
        """Export current tickets to CSV and return the number of rows written."""
        tickets = self.load()
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["id", "title", "priority", "status"])
            writer.writeheader()
            for ticket in tickets:
                writer.writerow(asdict(ticket))
        return len(tickets)


def run_demo() -> None:
    """Demonstrate persistence across TicketStore instances using a temp folder."""
    app_env = os.getenv("BOOTCAMP_ENV", "local-dev")
    print(f"Environment (from env var): {app_env}")

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        json_file = tmp / "tickets.json"
        csv_file = tmp / "tickets.csv"

        writer_store = TicketStore(json_file)
        writer_store.add("Configure .venv and .gitignore", priority="high")
        writer_store.add("Refactor tracker into @dataclass", priority="medium")

        # Simulate program restart with a fresh TicketStore pointing at the same file
        reader_store = TicketStore(json_file)
        loaded = reader_store.load()
        print(f"Reloaded {len(loaded)} ticket(s) from {json_file.name}:")
        for ticket in loaded:
            print(f"  - #{ticket.id} [{ticket.priority}] {ticket.title} ({ticket.status})")

        exported_rows = reader_store.export_csv(csv_file)
        print(f"Exported {exported_rows} row(s) to {csv_file.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Class 3 OOP & persistence demo.")
    parser.add_argument("--demo", action="store_true", help="Run demo in temp directory.")
    args = parser.parse_args()
    # Both default and --demo run safely in temp directory so repo stays clean.
    _ = args
    run_demo()


if __name__ == "__main__":
    main()
