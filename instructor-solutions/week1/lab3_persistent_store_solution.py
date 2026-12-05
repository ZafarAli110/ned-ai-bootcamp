"""Instructor Reference Solution: Lab 3 (Persistent TicketStore with update_status & recovery)."""

import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

Priority = Literal["low", "medium", "high"]
Status = Literal["open", "in_progress", "done"]


@dataclass
class Ticket:
    id: int
    title: str
    priority: Priority = "medium"
    status: Status = "open"


class TicketStore:
    def __init__(self, json_path: Path) -> None:
        self._path = json_path

    def load(self) -> list[Ticket]:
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

    def save(self, tickets: list[Ticket]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = [asdict(ticket) for ticket in tickets]
        self._path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def add(self, title: str, priority: Priority = "medium") -> Ticket:
        cleaned = title.strip()
        if not cleaned:
            raise ValueError("Ticket title cannot be empty.")
        tickets = self.load()
        next_id = max((t.id for t in tickets), default=0) + 1
        ticket = Ticket(id=next_id, title=cleaned, priority=priority, status="open")
        tickets.append(ticket)
        self.save(tickets)
        return ticket

    # === NEW IN LAB 3 (Feature 1): update_status() persisted to JSON ===
    def update_status(self, ticket_id: int, new_status: Status) -> Ticket | None:
        """Lab 3 Solution: update a ticket's status on disk and return it, or None if missing."""
        tickets = self.load()
        for ticket in tickets:
            if ticket.id == ticket_id:
                ticket.status = new_status
                self.save(tickets)
                return ticket
        return None

    def export_csv(self, csv_path: Path) -> int:
        tickets = self.load()
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["id", "title", "priority", "status"])
            writer.writeheader()
            for ticket in tickets:
                writer.writerow(asdict(ticket))
        return len(tickets)


def main() -> None:
    json_file = Path("sample_data/lab3_solution_tickets.json")
    if json_file.exists():
        json_file.unlink()

    store = TicketStore(json_file)
    t1 = store.add("Practice pathlib and JSON", priority="high")
    store.add("Implement update_status", priority="medium")
    store.update_status(t1.id, "done")

    # Verify restart persistence with a brand-new TicketStore instance
    reloaded = TicketStore(json_file).load()
    print("=== After Restart ===")
    for t in reloaded:
        print(f"  - #{t.id} [{t.priority}] {t.title} ({t.status})")

    # === NEW IN LAB 3 (Feature 2): corrupt JSON recovery drill ===
    json_file.write_text("{broken json", encoding="utf-8")
    recovered = TicketStore(json_file).load()
    print("Recovered from corrupt JSON:", recovered)


if __name__ == "__main__":
    main()
