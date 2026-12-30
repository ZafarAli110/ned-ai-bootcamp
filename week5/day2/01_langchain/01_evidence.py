"""Week 5 Sunday · What went wrong with ticket C?

Run from the repository root
    python week5/day2/01_langchain/01_evidence.py

Our customer wrote #0071. Predict whether Python will reject "71".
"""

import json
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool


class Ticket(BaseModel):
    """Repeat Saturday's four-field contract before we build a chain."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    order_id: str | None = Field(pattern=r"^[0-9]+$")
    category: Literal["delivery", "food_quality", "other"]
    refund_requested: StrictBool
    summary: str = Field(min_length=1)


MESSAGE = "Order #0071 came 45 minutes late. I do not want a refund."
RAW = ('{"order_id":"71","category":"delivery","refund_requested":false,'
       '"summary":"45 minutes late. No refund wanted."}')


def demo_1():
    """Separate readable JSON from acceptable fields and truthful values."""
    record = json.loads(RAW)  # A string becomes a dictionary.
    print("Readable JSON", record)
    draft = Ticket.model_validate(record)  # Both 71 and 0071 are strings of digits.
    print("Schema accepted", draft.order_id)

    # The pattern looks for # followed by digits. Parentheses keep just the digits.
    found = re.findall(r"#([0-9]+)", MESSAGE)
    print("Source", found, "Claim", [draft.order_id])
    print("Can the clerk trust the ID?", found == [draft.order_id])


def demo_2():
    """Show how converting an identifier to a quantity hides this mistake."""
    print("As numbers", int("0071") == int("71"))
    print("As text", "0071" == "71")
    # Try changing only the ID in RAW. Why must we still read the summary?


if __name__ == "__main__":
    demo_1()
    demo_2()
