"""Week 5 · Same complaint, different provider.

Run from the repository root
    python week5/day2/02_model_providers/live.py

Default is a replay. Add --live to measure two requests after reading LIVE.md.
"""

import os
import re
import sys
import time
from pathlib import Path
from typing import Literal

from dotenv import dotenv_values
from langchain_openai import ChatOpenAI
from openai import APIError
from pydantic import BaseModel, ConfigDict, Field, StrictBool, ValidationError

SOURCE = ("Order #4821 came 45 minutes late. "
          "My biryani was cold. I want my money back.")
RULES = (
    "Draft a ticket. Delays take priority as delivery. "
    "Cold food alone is food_quality. Otherwise use other. "
    "Keep ID digits without # or use null if absent. "
    "Only affirmative refund requests count. Never approve. "
    "Summarize the customer's facts."
)


class Ticket(BaseModel):
    """Use the same four fields for both providers."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    order_id: str | None = Field(pattern=r"^[0-9]+$")
    category: Literal["delivery", "food_quality", "other"]
    refund_requested: StrictBool
    summary: str = Field(min_length=1)


def inspect_draft(draft):
    """Check A's number and ask the reader to inspect the rest against the source."""
    if re.findall(r"#([0-9]+)", SOURCE) != [draft.order_id]:
        raise ValueError("Check the original order number.")
    print("ID and category", draft.order_id, draft.category)
    print("Review", draft.refund_requested or draft.order_id is None)
    print("Compare every claim with A", draft.summary)


def demo_1():
    """Check the recorded example without pretending to measure a provider."""
    print("Replay. No measured latency or token usage.")
    draft = Ticket(order_id="4821", category="delivery", refund_requested=True,
                   summary="Cold biryani arrived 45 minutes late. Refund requested.")
    inspect_draft(draft)


def live():
    """Change the connection while holding the message, rules and checks fixed."""
    # Take the three settings together. Never mix a hosted key with a local URL.
    settings = dotenv_values(Path(__file__).resolve().parents[2] / ".env")
    if any(name in os.environ for name in ["MODEL_URL", "MODEL_KEY", "MODEL_NAME"]):
        settings = os.environ
    for name in ["MODEL_URL", "MODEL_KEY", "MODEL_NAME"]:
        if not settings.get(name):
            raise SystemExit(f"Missing {name}. Check week5/LIVE.md.")

    chat = ChatOpenAI(base_url=settings["MODEL_URL"], model=settings["MODEL_NAME"],
                      api_key=settings["MODEL_KEY"], temperature=0, timeout=20, max_retries=0)
    # Ask for the schema directly. include_raw lets us inspect token counts too.
    extract = chat.with_structured_output(Ticket, method="json_schema", include_raw=True)
    request = [("system", RULES), ("human", SOURCE)]
    for run in ["First request", "Repeat"]:
        start = time.perf_counter()
        reply = extract.invoke(request)
        seconds = time.perf_counter() - start
        print(run, settings["MODEL_NAME"], round(seconds, 3), "seconds")
        print("Usage", reply["raw"].usage_metadata or "unavailable")
        if reply["parsed"] is None or reply["parsing_error"]:
            print("No checked draft. Ask staff for help.")
            continue
        inspect_draft(reply["parsed"])  # Already a Ticket. No second text parser.


if __name__ == "__main__":
    if "--live" in sys.argv:
        try:
            live()
        except (APIError, ValidationError, ValueError):
            raise SystemExit("No verified answer. Check access, schema support and evidence.") from None
    else:
        demo_1()
