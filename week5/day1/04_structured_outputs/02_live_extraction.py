"""Purpose: Compare offline PydanticOutputParser against live with_structured_output(Ticket) + source check.

Run from the repository root:
    python week5/day1/04_structured_outputs/02_live_extraction.py           # Local Qwen (default)
    python week5/day1/04_structured_outputs/02_live_extraction.py --gemini  # Gemini API
    python week5/day1/04_structured_outputs/02_live_extraction.py --offline # parser check only
"""

import sys
from pathlib import Path

from langchain_core.output_parsers import PydanticOutputParser
from pydantic import ValidationError

from ticket import Ticket, needs_review

SOURCE = "My biryani was cold."
SAMPLE_JSON = '{"order_id": null, "category": "food_quality", "refund_requested": false, "summary": "Customer reports cold biryani."}'


def parse_text(raw):
    """Parse completed JSON text into a Ticket via LangChain's PydanticOutputParser."""
    return PydanticOutputParser(pydantic_object=Ticket).invoke(raw)


def main():
    """Verify parser offline, then call Local Qwen or Gemini with JSON schema mode."""
    parsed = parse_text(SAMPLE_JSON)
    print("Offline parser:", parsed.category, "| review?", needs_review(SOURCE, parsed))
    if "--offline" in sys.argv:
        return

    from langchain_openai import ChatOpenAI
    from openai import APIError

    # Python only searches folders in sys.path; add week5/ (two folders up) for model_settings.py.
    week5_dir = Path(__file__).resolve().parents[2]
    if str(week5_dir) not in sys.path:
        sys.path.insert(0, str(week5_dir))
    from model_settings import connection, unreachable_message

    settings = connection()
    provider = "gemini" if "--gemini" in sys.argv else "local"
    chat = ChatOpenAI(
        model=settings["MODEL_NAME"], base_url=settings["MODEL_URL"],
        api_key=settings["MODEL_KEY"], temperature=0, timeout=45, max_retries=0,
    )
    extract = chat.with_structured_output(Ticket, method="json_schema")
    rules = "Cold food is food_quality. Use null if no ID. Explicit refund requests only. Summarize facts."
    try:
        result = extract.invoke([("system", rules), ("human", SOURCE)])
    except APIError as error:
        raise SystemExit(unreachable_message(provider, True, str(getattr(error, "status_code", "unreachable")))) from None
    except (ValidationError, ValueError) as error:
        raise SystemExit(f"Validation failed: {error}") from None

    print("Live Ticket:", result.model_dump(), "| review?", needs_review(SOURCE, result))


if __name__ == "__main__":
    main()
