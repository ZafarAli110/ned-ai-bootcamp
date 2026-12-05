"""Instructor Reference Solution: Lab 1 (Ticket Effort Estimator).

Run interactively:
    python instructor-solutions/week1/lab1_estimator_solution.py

Run quick non-interactive check:
    python instructor-solutions/week1/lab1_estimator_solution.py --demo
"""

import sys


def print_estimate(title, hours, rate, priority):
    subtotal = hours * rate
    buffer_amount = subtotal * 0.15
    total = subtotal + buffer_amount

    print("\n=== Estimate Summary ===")
    print(f"Ticket:   {title} [{priority}]")
    print(f"Hours:    {hours:.1f} hrs")
    print(f"Subtotal: PKR {subtotal:,.2f}")
    print(f"Buffer:   PKR {buffer_amount:,.2f} (15%)")
    print(f"Total:    PKR {total:,.2f}")


def main():
    if "--demo" in sys.argv:
        print_estimate("Build FastAPI health endpoint", 3.0, 4000.0, "HIGH")
        return

    title = input("Ticket title: ").strip() or "Untitled ticket"
    raw_hours = input("Estimated hours: ").strip()
    raw_rate = input("Hourly rate (PKR): ").strip()
    priority = input("Priority (low/medium/high): ").strip().upper() or "MEDIUM"

    # === NEW IN LAB 1: safe try/except ValueError around float() conversion ===
    try:
        hours = float(raw_hours)
        rate = float(raw_rate)
    except ValueError:
        print("Error: hours and rate must be valid numbers.")
        return

    # === NEW IN LAB 1: 15% buffer breakdown + formatted f-string summary ===
    print_estimate(title, hours, rate, priority)


main()
