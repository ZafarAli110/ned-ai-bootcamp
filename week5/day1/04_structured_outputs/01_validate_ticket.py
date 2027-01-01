"""Purpose: Test all 3 validation layers (JSON syntax, Pydantic schema, #ID evidence) and a 2-attempt cap.

Run from the repository root:
    python week5/day1/04_structured_outputs/01_validate_ticket.py
"""

import json

from pydantic import ValidationError

from ticket import Ticket, needs_review

SOURCE = "My biryani was cold."
GOOD = '{"order_id": null, "category": "food_quality", "refund_requested": false, "summary": "Customer reports cold biryani."}'


def inspect_replies(source, replies):
    """Allow at most 2 attempts for syntax/schema fixes; stop immediately on ID mismatch."""
    for reason, text in replies[:2]:
        if reason != "stop":
            print("Rejected cutoff:", reason)
            continue
        try:
            # Validates Layer 1 (JSON syntax) and Layer 2 (Pydantic schema) together.
            ticket = Ticket.model_validate_json(text)
        except ValidationError:
            print("Rejected syntax/schema.")
            continue
        try:
            review = needs_review(source, ticket)
        except ValueError:
            print("Rejected source ID mismatch.")
            return None
        return {**ticket.model_dump(), "requires_human_review": review}
    print("No usable reply. Route original message to staff.")
    return None


def main():
    """Demonstrate retry recovery, 2-attempt cap, and one fault per validation layer."""
    print("Valid:", inspect_replies(SOURCE, [("stop", GOOD)]))
    print("Recovered:", inspect_replies(SOURCE, [("length", GOOD[:-1]), ("stop", GOOD)]))
    print("Capped at 2:", inspect_replies(SOURCE, [("length", GOOD[:-1]), ("length", GOOD[:-1]), ("stop", GOOD)]))

    for field, bad_value in [("order_id", "9999"), ("refund_requested", "false"), ("refund_approved", True), ("summary", "   ")]:
        bad = json.loads(GOOD)
        bad[field] = bad_value
        print(f"\nFault {field}={bad_value!r} ->", inspect_replies(SOURCE, [("stop", json.dumps(bad))]))


if __name__ == "__main__":
    main()
