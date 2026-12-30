"""Week 5 · How does a returned message become a Ticket?

Run from the repository root
    python week5/day1/04_structured_outputs/03_two_output_paths.py

The parser works offline. With --live the second path requests a schema from
an endpoint that supports it. The shop must check the source on both paths.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
from langchain_openai import ChatOpenAI
from openai import APIError
from pydantic import ValidationError

from ticket import Ticket, needs_review

SOURCE = "My biryani was cold."


def demo_1():
    """Read complete text with a parser configured for Saturday's Ticket class."""
    raw = ('{"order_id": null, "category": "food_quality", '
           '"refund_requested": false, "summary": "Customer reports cold biryani."}')
    # Ask LangChain to read JSON text and check the resulting fields with Pydantic.
    parser = PydanticOutputParser(pydantic_object=Ticket)
    parsed = parser.invoke(raw)
    print("Recorded B", parsed.category, "review", needs_review(SOURCE, parsed))
    # Check finish reasons before using a parser. Some parsers repair broken text.
    # The mini-project uses strict JSON reading to reject any incomplete reply.


def live():
    """Request a Ticket directly and inspect it without parsing the object twice."""
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    chat = ChatOpenAI(
        model=os.environ["MODEL_NAME"], base_url=os.environ["MODEL_URL"],
        api_key=os.environ["MODEL_KEY"], temperature=0, timeout=45, max_retries=0,
    )
    # JSON mode asks for readable JSON. Schema mode also specifies field rules.
    extract = chat.with_structured_output(Ticket, method="json_schema")
    instructions = (
        "Cold food means food_quality. Use null for a missing ID. "
        "Only an explicit refund request counts. Summarize the facts."
    )
    result = extract.invoke([("system", instructions), ("human", SOURCE)])
    if not isinstance(result, Ticket):
        print("No ticket. Ask staff to review.")
        return
    print("Live B", result.order_id, result.category, result.refund_requested)
    print("Review", needs_review(SOURCE, result))
    print("Read this draft against the message", result.summary)


if __name__ == "__main__":
    demo_1()
    if "--live" in sys.argv:
        try:
            live()
        except KeyError as error:
            raise SystemExit(f"Missing {error}. See week5/.env.example.") from None
        except (APIError, ValidationError, ValueError):
            raise SystemExit("No verified result. Check schema support and the input.") from None
