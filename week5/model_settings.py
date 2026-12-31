"""Choose one destination before building a client. No request happens here."""

import os
import sys
from pathlib import Path

from dotenv import dotenv_values

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
GEMINI_MODEL = "gemini-3.1-flash-lite"


def connection():
    """Keep Google's key paired with Google's address and leave local settings intact."""
    # Read the private file next to this script without changing the terminal.
    saved = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
    if "--gemini" in sys.argv:
        if "--live" in sys.argv:
            raise SystemExit("Choose one destination. Use --gemini or --live.")
        key = os.environ.get("GEMINI_API_KEY", saved.get("GEMINI_API_KEY"))
        if not key or not key.strip():
            raise SystemExit("Missing GEMINI_API_KEY. See week5/LIVE.md or run without flags.")
        print("Sending fictional messages to Google using", GEMINI_MODEL)
        # The OpenAI client knows the message format. The URL selects the server.
        return {"MODEL_URL": GEMINI_URL, "MODEL_NAME": GEMINI_MODEL, "MODEL_KEY": key.strip()}

    # Use one complete set. A terminal override must supply all three values.
    names = ["MODEL_URL", "MODEL_NAME", "MODEL_KEY"]
    settings = saved
    if any(name in os.environ for name in names):
        settings = os.environ
    for name in names:
        if not settings.get(name):
            raise SystemExit(f"Missing {name}. See week5/LIVE.md.")
    return {name: settings[name] for name in names}
