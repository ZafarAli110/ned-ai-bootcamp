"""Instructor Reference Solution: Lab 2 (CLI Ticket Tracker with filter_by_priority & mark_done).

Run quick check:
    python instructor-solutions/week1/lab2_cli_tracker_solution.py --demo

Run interactively:
    python instructor-solutions/week1/lab2_cli_tracker_solution.py
"""

import sys

VALID_PRIORITIES = ("low", "medium", "high")


def create_ticket(tickets, title, priority="medium"):
    cleaned_title = title.strip()
    if not cleaned_title:
        raise ValueError("Ticket title cannot be empty.")

    normalized_priority = priority.strip().lower()
    if normalized_priority not in VALID_PRIORITIES:
        raise ValueError(f"Priority must be one of {list(VALID_PRIORITIES)}.")

    ticket = {
        "id": len(tickets) + 1,
        "title": cleaned_title,
        "priority": normalized_priority,
        "status": "open",
    }
    tickets.append(ticket)
    return ticket


def search_tickets(tickets, keyword):
    query = keyword.strip().lower()
    return [t for t in tickets if query in t["title"].lower()]


# === NEW IN LAB 2 (Feature 1): filter_by_priority using a list comprehension ===
def filter_by_priority(tickets, priority):
    normalized = priority.strip().lower()
    if normalized not in VALID_PRIORITIES:
        raise ValueError(f"Priority must be one of {list(VALID_PRIORITIES)}.")
    return [t for t in tickets if t["priority"] == normalized]


# === NEW IN LAB 2 (Feature 2): mark_done by ticket ID (returns None if not found) ===
def mark_done(tickets, ticket_id):
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            ticket["status"] = "done"
            return ticket
    return None


def summarize_by_priority(tickets):
    return {
        level: sum(1 for t in tickets if t["priority"] == level)
        for level in VALID_PRIORITIES
    }


def format_ticket(ticket):
    return f"#{ticket['id']} [{ticket['priority'].upper()}] ({ticket['status']}) {ticket['title']}"


def run_demo():
    tickets = []
    create_ticket(tickets, "Install Python 3.12 and VS Code", "high")
    create_ticket(tickets, "Practice list comprehensions", "medium")
    create_ticket(tickets, "Review SQLite parameterized queries", "high")

    print("=== High Priority Tickets ===")
    for t in filter_by_priority(tickets, "high"):
        print(format_ticket(t))

    print("\n=== Mark Ticket #1 Done ===")
    updated = mark_done(tickets, 1)
    print("Updated:", format_ticket(updated))
    print("Missing #999:", mark_done(tickets, 999))


def run_interactive():
    tickets = []
    while True:
        print("\n[1] Add  [2] List  [3] Search  [4] Summary  [5] Filter  [6] Mark done  [7] Quit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            title = input("Title: ")
            priority = input("Priority (low/medium/high) [medium]: ") or "medium"
            try:
                print("Added:", format_ticket(create_ticket(tickets, title, priority)))
            except ValueError as exc:
                print(f"Error: {exc}")
        elif choice == "2":
            for t in tickets:
                print(format_ticket(t))
        elif choice == "3":
            for t in search_tickets(tickets, input("Search keyword: ")):
                print(format_ticket(t))
        elif choice == "4":
            print(summarize_by_priority(tickets))
        # === NEW IN LAB 2: menu options [5] Filter and [6] Mark done ===
        elif choice == "5":
            try:
                for t in filter_by_priority(tickets, input("Priority (low/medium/high): ")):
                    print(format_ticket(t))
            except ValueError as exc:
                print(f"Error: {exc}")
        elif choice == "6":
            try:
                ticket_id = int(input("Ticket ID to mark done: ").strip())
            except ValueError:
                print("Error: ticket ID must be an integer.")
                continue
            updated = mark_done(tickets, ticket_id)
            print(f"Updated: {format_ticket(updated)}" if updated else f"Ticket #{ticket_id} not found.")
        elif choice == "7":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Enter 1 to 7.")


if "--demo" in sys.argv:
    run_demo()
else:
    run_interactive()
