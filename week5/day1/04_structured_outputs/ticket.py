"""Week 5 · Lesson 2. Which fields can we accept?

Run from the repository root
    python week5/day1/04_structured_outputs/ticket.py

Read this file before importing Ticket in later exercises. One class keeps
the same contract across the examples and the independent exit challenge.
"""

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, ValidationError


class Ticket(BaseModel):
    """Describe the four fields that a model may supply to this shop."""

    # Reject surprise fields such as refund_approved. Trim spaces before checking.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    # The field is required. None is allowed when the customer gives no ID.
    # ^ and $ mark the ends. [0-9]+ means one or more digits. Keep leading zeros.
    order_id: str | None = Field(pattern=r"^[0-9]+$")
    category: Literal["delivery", "food_quality", "other"]
    refund_requested: StrictBool  # Reject quoted text like "false".
    summary: str = Field(min_length=1)


def needs_review(source, ticket):
    """Compare the source with the draft before applying the shop's review rule."""
    # The classroom shop marks each ID with #. Capture the digits without the #.
    # Compare lists so that two references cannot silently become one.
    ids = re.findall(r"#([0-9]+)", source)
    claimed = []
    if ticket.order_id is not None:
        claimed.append(ticket.order_id)
    if ids != claimed:
        raise ValueError("Ask staff to check the order number.")

    # Only Python sets this flag. A False result never approves a payment.
    return ticket.refund_requested or ticket.order_id is None


def demo_1():
    """Show why digit strings can pass validation and still misidentify an order."""
    source = "Order #0071 came 45 minutes late. I do not want a refund."
    record = {"order_id": "0071", "category": "delivery", "refund_requested": False,
              "summary": "Delivery was 45 minutes late. No refund wanted."}
    # model_validate checks the dictionary against the class above and gives
    # us a Ticket with named fields, or raises ValidationError if a rule fails.
    for number in ["0071", "71", 71]:
        record["order_id"] = number
        try:
            ticket = Ticket.model_validate(record)
            print("Shape accepted", repr(ticket.order_id))
            print("Needs staff review?", needs_review(source, ticket))
        except ValidationError:
            print("Wrong field type. The order ID needs to be text.")
        except ValueError as error:
            print(error)


def demo_2():
    """Remove a required field and identify it without dumping customer text."""
    try:
        Ticket.model_validate({"order_id": None, "refund_requested": False,
                               "summary": "Cold biryani."})
    except ValidationError as error:
        for issue in error.errors():
            print("Check field", issue["loc"], issue["type"])


if __name__ == "__main__":
    demo_1()
    demo_2()
