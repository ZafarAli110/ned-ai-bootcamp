"""Week 5 · Can the shop recover from a bad reply?

Run from the repository root
    python week5/day1/04_structured_outputs/04_mini_ticket_checker.py

Simulate provider replies so the class can reproduce failures without a key.
Predict every outcome before running. No action is taken on any ticket.
"""

import json

from pydantic import ValidationError

from ticket import Ticket, needs_review

SOURCE = "My biryani was cold."
GOOD = ('{"order_id": null, "category": "food_quality", '
        '"refund_requested": false, "summary": "Customer reports cold biryani."}')


def inspect_replies(source, replies):
    """Allow one correction for a broken shape and stop on unsupported evidence."""
    # Each pair contains the finish reason and the text of one simulated attempt.
    # The slice caps all attempts at two, even if a third reply would succeed.
    for reason, text in replies[:2]:
        if reason != "stop":
            print("No complete answer.")
            continue
        try:
            # A single call checks the JSON syntax and all four fields.
            ticket = Ticket.model_validate_json(text)
        except ValidationError:
            print("Need complete JSON with the required fields.")
            continue

        try:
            review = needs_review(source, ticket)
        except ValueError:
            # A different guess would not resolve an ambiguous source.
            print("Source mismatch. Ask staff to check the message.")
            return None

        # Keep the computed flag separate from the four generated fields.
        result = ticket.model_dump()
        result["requires_human_review"] = review
        return result

    print("No usable reply. Send the original message to staff.")
    return None


def demo_1():
    """Compare a valid reply, a corrected cutoff and repeated failures."""
    valid = ("stop", GOOD)
    cutoff = ("length", GOOD[:-1])
    print("First try", inspect_replies(SOURCE, [valid]))
    print("Correction", inspect_replies(SOURCE, [cutoff, valid]))
    print("Two failures", inspect_replies(SOURCE, [cutoff, cutoff, valid]))


def demo_2():
    """Break one field at a time while keeping the original complaint fixed."""
    for field, value in [("order_id", "9999"), ("refund_requested", "false"),
                         ("refund_approved", True), ("summary", "   ")]:
        record = json.loads(GOOD)
        record[field] = value
        print("Changed", field, "to", repr(value))
        print(inspect_replies(SOURCE, [("stop", json.dumps(record))]))
    # A plausible summary can still invent a refund. Compare every claim by hand.


if __name__ == "__main__":
    demo_1()
    demo_2()
