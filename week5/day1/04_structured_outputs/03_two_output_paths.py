"""Week 5 · How does a returned message become a Ticket?

Run from the repository root
    python week5/day1/04_structured_outputs/03_two_output_paths.py

The parser works offline. With --live the second path requests a schema from
an endpoint that supports it. The shop must check the source on both paths.
Choose --live for the configured server or --gemini for Google. See week5/LIVE.md.
"""

import sys
from pathlib import Path

from langchain_core.output_parsers import PydanticOutputParser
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
    try:
        from langchain_openai import ChatOpenAI
        from openai import APIError
    except ModuleNotFoundError:
        raise SystemExit(
            "Missing Week 5 packages. Activate week5/.venv or run: "
            "python -m pip install -r week5/requirements.txt"
        ) from None

    # Find the shared connection settings in week5 when run from any folder.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from model_settings import connection
    settings = connection()
    chat = ChatOpenAI(
        model=settings["MODEL_NAME"], base_url=settings["MODEL_URL"],
        api_key=settings["MODEL_KEY"], temperature=0, timeout=45, max_retries=0,
    )
    # JSON mode asks for readable JSON. Schema mode also specifies field rules.
    extract = chat.with_structured_output(Ticket, method="json_schema")
    instructions = (
        "Cold food means food_quality. Use null for a missing ID. "
        "Only an explicit refund request counts. Summarize the facts."
    )
    try:
        result = extract.invoke([("system", instructions), ("human", SOURCE)])
    except APIError as error:
        status = getattr(error, "status_code", "unreachable")
        raise SystemExit(f"Request failed ({status}). See week5/LIVE.md.") from None
    except (ValidationError, ValueError):
        raise SystemExit("No verified result. Check schema support and the input.") from None
    if not isinstance(result, Ticket):
        print("No ticket. Ask staff to review.")
        return
    print("Live B", result.order_id, result.category, result.refund_requested)
    print("Review", needs_review(SOURCE, result))
    print("Read this draft against the message", result.summary)


if __name__ == "__main__":
    demo_1()
    if "--live" in sys.argv or "--gemini" in sys.argv:
        live()
