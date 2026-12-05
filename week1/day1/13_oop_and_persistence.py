"""13: Class 3 Demo: pathlib, JSON/CSV persistence, try/except/else/finally, @dataclass OOP, and env config.

Saves real files inside `sample_data/` (ignored by .gitignore) so you can open
`sample_data/oop_tickets.json` and `sample_data/oop_tickets.csv` in VS Code and run this script
twice to see tickets persist across program restarts!

Run in classroom:
    python week1/day1/13_oop_and_persistence.py
"""

import csv
import json
import os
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
# Modern @dataclass way (auto-generates __init__, __repr__ for print, and == comparison):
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
            # `finally` always runs whether load succeeded or recovered from an error.
            pass

    def save(self, tickets: list[Ticket]) -> None:
        """Write tickets to disk as formatted JSON."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        # `asdict(ticket)` (from built-in `dataclasses`) converts a Ticket object into a plain dict
        # because `json.dumps()` cannot serialize custom class objects directly.
        # On load, `Ticket(**item)` does the exact reverse (dict -> Ticket).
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


def main() -> None:
    """Persist tickets in `sample_data/` so data survives program restarts."""
    app_env = os.getenv("BOOTCAMP_ENV", "local-dev")
    print(f"Environment (from env var): {app_env}")

    data_dir = Path("sample_data")
    json_file = data_dir / "oop_tickets.json"
    csv_file = data_dir / "oop_tickets.csv"

    writer_store = TicketStore(json_file)
    writer_store.add("Practice pathlib and JSON", priority="high")
    writer_store.add("Refactor tracker into @dataclass", priority="medium")

    # Simulate program restart with a fresh TicketStore pointing at the same file
    reader_store = TicketStore(json_file)
    loaded = reader_store.load()
    print(f"Loaded {len(loaded)} ticket(s) from {json_file}:")
    for ticket in loaded:
        print(f"  - #{ticket.id} [{ticket.priority}] {ticket.title} ({ticket.status})")

    exported_rows = reader_store.export_csv(csv_file)
    print(f"Exported {exported_rows} row(s) to {csv_file}")


if __name__ == "__main__":
    main()
