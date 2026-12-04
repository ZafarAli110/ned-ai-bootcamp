"""08: Combined Day 1 Project: Plain Python CLI Task/Ticket Tracker.

Combines variables, strings, functions, validation, control flow, lists, dicts, and comprehensions.

Run non-interactively (quick walkthrough):
    python 08_ticket_tracker_combined.py --demo

Run interactively in class:
    python 08_ticket_tracker_combined.py
"""

import sys

VALID_PRIORITIES = ("low", "medium", "high")


def create_ticket(tickets, title, priority="medium"):
    """Validate inputs and append a new ticket dictionary to the list."""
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
    """Return tickets whose title contains keyword (case-insensitive)."""
    query = keyword.strip().lower()
    return [t for t in tickets if query in t["title"].lower()]


def summarize_by_priority(tickets):
    """Count tickets per priority using a dictionary comprehension."""
    return {
        level: sum(1 for t in tickets if t["priority"] == level)
        for level in VALID_PRIORITIES
    }


def format_ticket(ticket):
    """Format one ticket dictionary as a readable line."""
    return f"#{ticket['id']} [{ticket['priority'].upper()}] ({ticket['status']}) {ticket['title']}"


def run_demo():
    """Run non-interactive end-to-end demonstration."""
    tickets = []
    create_ticket(tickets, "Install Python 3.12 and VS Code", "high")
    create_ticket(tickets, "Practice list comprehensions", "medium")
    create_ticket(tickets, "Review SQLite parameterized queries", "high")

    print("=== All Tickets ===")
    for ticket in tickets:
        print(format_ticket(ticket))

    print("\n=== Search 'python' ===")
    for match in search_tickets(tickets, "python"):
        print(format_ticket(match))

    print("\n=== Priority Summary ===")
    print(summarize_by_priority(tickets))

    try:
        create_ticket(tickets, "   ", "low")
    except ValueError as exc:
        print(f"\nValidation caught empty title: {exc}")


def run_interactive():
    """Menu-driven CLI Task/Ticket Tracker."""
    tickets = []
    while True:
        print("\n[1] Add ticket  [2] List tickets  [3] Search  [4] Summary  [5] Quit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            title = input("Title: ")
            priority = input("Priority (low/medium/high) [medium]: ") or "medium"
            try:
                created = create_ticket(tickets, title, priority)
                print(f"Added: {format_ticket(created)}")
            except ValueError as exc:
                print(f"Error: {exc}")
        elif choice == "2":
            if not tickets:
                print("No tickets yet.")
            for ticket in tickets:
                print(format_ticket(ticket))
        elif choice == "3":
            keyword = input("Search keyword: ")
            matches = search_tickets(tickets, keyword)
            print(f"Found {len(matches)} match(es):")
            for ticket in matches:
                print(format_ticket(ticket))
        elif choice == "4":
            print(summarize_by_priority(tickets))
        elif choice == "5":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Enter 1 to 5.")


if "--demo" in sys.argv:
    run_demo()
else:
    run_interactive()
