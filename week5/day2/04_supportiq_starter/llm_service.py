"""SupportIQ model connection. Only fictional messages belong in this exercise."""

import json
import os
from pathlib import Path

from dotenv import dotenv_values
from openai import AsyncOpenAI

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "fixtures.json").read_text(encoding="utf-8"))
# Use a single source for all live settings. A partial configuration must fail.
SETTINGS = dotenv_values(HERE / ".env")
if "SUPPORTIQ_MODE" in os.environ:
    SETTINGS = os.environ
MODE = SETTINGS.get("SUPPORTIQ_MODE", "replay")


class Unavailable(Exception):
    """The current configuration cannot answer this request."""


async def ask_once(source, rules, seconds):
    """Return a finish reason and text from one replay or compatible live call."""
    # In replay mode we use only the matching input. No actual inference occurs.
    if MODE == "replay":
        for case in CASES:
            if case["message"] == source:
                return "stop", json.dumps(case["reply"])
        raise Unavailable("No matching recording")

    if MODE != "live":
        raise Unavailable("Unknown mode")
    for key in ["MODEL_URL", "MODEL_KEY", "MODEL_NAME"]:
        if not SETTINGS.get(key):
            raise Unavailable("Missing model setting")

    # async lets the API stop waiting at its deadline. await means we need the
    # returned value before continuing. The SDK must not retry behind our backs.
    async with AsyncOpenAI(base_url=SETTINGS["MODEL_URL"], api_key=SETTINGS["MODEL_KEY"],
                           timeout=seconds, max_retries=0) as client:
        reply = await client.chat.completions.create(
            model=SETTINGS["MODEL_NAME"], temperature=0, max_tokens=200,
            messages=[{"role": "system", "content": rules},
                      {"role": "user", "content": source}],
        )
    if not reply.choices:
        return "empty", ""
    first = reply.choices[0]
    return first.finish_reason, first.message.content or ""


# Student work starts here. Read the replay branch of ask_once first.
RULES = "Draft a ticket."


async def analyze(source):
    """Show a transport preview until the team implements the ticket checks."""
    # TODO Replace RULES with a constrained prompt. Keep customer text separate.
    # TODO Replace this preview with a call to await ask_once(source, RULES, seconds).
    # Reject a cutoff before reading JSON. Validate with the schema in schemas.py.
    # TODO Check IDs against the source and calculate review in Python.
    # TODO Allow at most two attempts within one deadline. Stop on a mismatch.
    if source == CASES[2]["message"]:
        return {"preview": "Ticket C reached the service. No draft has been checked."}
    raise Unavailable("The preview accepts only ticket C")
