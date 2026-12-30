"""Week 5 · What if we receive half an answer?

Run from the repository root
    python week5/day1/02_build_a_chatbot/04_streaming.py

A stream sends pieces while generation continues. Use --live for a real stream.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import APIError, OpenAI


def inspect_parts(parts, reason):
    """Keep partial text away from the application until the stream ends safely."""
    # A chunk may contain several characters. It need not correspond to one token.
    combined = "".join(parts)
    print("Received pieces", parts)
    print("Finish reason", reason)
    if reason != "stop" or not combined.strip():
        print("Incomplete or empty. Ask staff to review.")
        return None
    return combined


def demo_1():
    """Compare a complete answer with a cutoff and a lost connection."""
    print("Illustrative chunks")
    print(inspect_parts(["48", "21"], "stop"))
    print(inspect_parts(["48"], "length"))
    print(inspect_parts(["48"], None))


def live():
    """Read text and the finish reason from separate events when needed."""
    # Read this week's ignored .env file. Existing terminal settings take priority.
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    client = OpenAI(base_url=os.environ["MODEL_URL"], api_key=os.environ["MODEL_KEY"],
                    timeout=45, max_retries=0)
    model = os.environ["MODEL_NAME"]
    stream = client.chat.completions.create(
        model=model, stream=True, temperature=0, max_tokens=16,
        messages=[{"role": "user", "content": "Reply with only the digits in order #4821."}],
    )
    parts = []
    reason = None
    for event in stream:
        if not event.choices:
            continue  # Some events carry usage information alone.
        first = event.choices[0]
        if first.delta.content:
            # delta means the new piece since the previous event.
            parts.append(first.delta.content)
        if first.finish_reason:
            reason = first.finish_reason

    text = inspect_parts(parts, reason)
    print("Complete and supported by the source?", text == "4821")


if __name__ == "__main__":
    demo_1()
    if "--live" in sys.argv:
        try:
            live()
        except KeyError as error:
            raise SystemExit(f"Missing {error}. See week5/.env.example.") from None
        except APIError:
            raise SystemExit("Model call failed. Check the server, settings and access.") from None
