"""SupportIQ model connection. Only fictional messages belong in this exercise."""

import json
import os
from pathlib import Path

from dotenv import dotenv_values
from openai import OpenAI

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "fixtures.json").read_text(encoding="utf-8"))
# Use a single source for all live settings. A partial configuration must fail.
SETTINGS = dotenv_values(HERE / ".env")
if "SUPPORTIQ_MODE" in os.environ:
    SETTINGS = os.environ
MODE = SETTINGS.get("SUPPORTIQ_MODE", "replay")


class Unavailable(Exception):
    """The current configuration cannot answer this request."""


def ask_once(source, rules, seconds):
    """Return a finish reason and text from one replay or compatible live call."""
    # In replay mode we use only the matching input. No actual inference occurs.
    if MODE == "replay":
        for case in CASES:
            if case["message"] == source:
                return "stop", json.dumps(case["reply"])
        raise Unavailable("No matching recording")

    # Keep the Google key separate from the laptop's connection settings.
    if MODE == "gemini":
        key = SETTINGS.get("GEMINI_API_KEY")
        if not key or not key.strip():
            raise Unavailable("Missing Gemini key")
        url = "https://generativelanguage.googleapis.com/v1beta/openai/"
        model = "gemini-3.1-flash-lite"
    elif MODE == "live":
        for name in ["MODEL_URL", "MODEL_KEY", "MODEL_NAME"]:
            if not SETTINGS.get(name):
                raise Unavailable("Missing model setting")
        url = SETTINGS["MODEL_URL"]
        key = SETTINGS["MODEL_KEY"]
        model = SETTINGS["MODEL_NAME"]
    else:
        raise Unavailable("Unknown mode")

    # Keep automatic retries off so your app counts every attempt against the deadline.
    with OpenAI(base_url=url, api_key=key.strip(),
                timeout=seconds, max_retries=0) as client:
        reply = client.chat.completions.create(
            model=model, temperature=0, max_tokens=200,
            messages=[{"role": "system", "content": rules},
                      {"role": "user", "content": source}],
        )
    if not reply.choices:
        return "empty", ""
    first = reply.choices[0]
    return first.finish_reason, first.message.content or ""


# Student work starts here. Read the replay branch of ask_once first.
RULES = "Draft a ticket."


def analyze(source):
    """Show a transport preview until the team implements the ticket checks."""
    # TODO Replace RULES with a constrained prompt. Keep customer text separate.
    # TODO Replace this preview with a call to ask_once(source, RULES, seconds).
    # Reject a cutoff before reading JSON. Validate with the schema in schemas.py.
    # TODO Check IDs against the source and calculate review in Python.
    # TODO Allow at most two attempts within one deadline. Stop on a mismatch.
    if source == CASES[2]["message"]:
        return {"preview": "Ticket C reached the service. No draft has been checked."}
    raise Unavailable("The preview accepts only ticket C")
