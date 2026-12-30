"""Week 5 Sunday · Lesson 3. Do the ordinary Python steps first.

Run from the repository root
    python week5/day2/01_langchain/lesson.py

A fixture is a saved example. Using the same reply twice lets us compare
our programs without introducing variation from a second model call.
"""

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool

MESSAGE = "Order #0071 came 45 minutes late. I do not want a refund."
RULE = "Draft a ticket using only the customer message."
RAW = ('{"order_id":"0071","category":"delivery","refund_requested":false,'
       '"summary":"45 minutes late. No refund wanted."}')


class Ticket(BaseModel):
    """Check the four fields that the model can supply."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    order_id: str | None = Field(pattern=r"^[0-9]+$")
    category: Literal["delivery", "food_quality", "other"]
    refund_requested: StrictBool
    summary: str = Field(min_length=1)


def check(source, draft):
    """Check the source first, then compute the review flag in ordinary Python."""
    ids = re.findall(r"#([0-9]+)", source)
    claimed = []
    if draft.order_id is not None:
        claimed.append(draft.order_id)
    if ids != claimed:
        # A wrong or ambiguous ID must never become a successful response.
        raise ValueError("Check the order number")
    # A missing ID on both sides is allowed, but a clerk must investigate.
    return draft.refund_requested or draft.order_id is None


def replay(messages):
    """Stand in for the provider only when we have a saved reply for this input."""
    if messages[-1]["content"] != MESSAGE:
        raise ValueError("No recording for this message")
    return RAW


def demo_1():
    """Trace the three different values returned along the way."""
    request = [{"role": "system", "content": RULE},
               {"role": "user", "content": MESSAGE}]
    text = replay(request)
    print("First, JSON text", text)
    # Read the text and check it against the declared fields.
    draft = Ticket.model_validate_json(text)
    print("Next, a Ticket", draft)
    print("Finally, a review decision", check(MESSAGE, draft))


if __name__ == "__main__":
    demo_1()
