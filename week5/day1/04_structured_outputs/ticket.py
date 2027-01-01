"""Purpose: Strict Pydantic Ticket schema, source #ID check, and Python-owned review flag.

Run from the repository root:
    python week5/day1/04_structured_outputs/ticket.py
"""

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, ValidationError


class Ticket(BaseModel):
    """Exact four fields the model may return (extra keys like refund_approved are rejected)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    # Leading zeros survive because order_id is text matching digits only.
    order_id: str | None = Field(pattern=r"^[0-9]+$")
    category: Literal["delivery", "food_quality", "other"]
    refund_requested: StrictBool  # Rejects quoted text like "false".
    summary: str = Field(min_length=1)


def needs_review(source, ticket):
    """Check #ID digits against the source text, then compute requires_human_review in Python."""
    ids = re.findall(r"#([0-9]+)", source)
    claimed = [] if ticket.order_id is None else [ticket.order_id]
    if ids != claimed:
        raise ValueError("Ask staff to check the order number.")
    return ticket.refund_requested or ticket.order_id is None


def main():
    """Compare '0071' (valid), '71' (wrong ID), and 71 (wrong type) on Ticket C."""
    source = "Order #0071 came 45 minutes late. I do not want a refund."
    base = {"category": "delivery", "refund_requested": False, "summary": "45 minutes late. No refund."}
    for order_id in ("0071", "71", 71):
        try:
            ticket = Ticket.model_validate({**base, "order_id": order_id})
            print(repr(order_id), "-> schema OK | review?", needs_review(source, ticket))
        except ValidationError:
            print(repr(order_id), "-> rejected by schema (must be digit string or None)")
        except ValueError as error:
            print(repr(order_id), "-> rejected by evidence check:", error)


if __name__ == "__main__":
    main()
