"""Week 5 · Streaming: receive an answer piece by piece as decoding happens.

Run from the repository root:
    python week5/day1/02_build_a_chatbot/04_streaming.py           # offline replay
    python week5/day1/02_build_a_chatbot/04_streaming.py --gemini  # Gemini free tier
    python week5/day1/02_build_a_chatbot/04_streaming.py --live    # optional local Qwen

A stream sends chunks while the model writes each token. Always check finish_reason.
"""

import sys
from pathlib import Path

CAT_PROMPT = "Describe a cat in three sentences."


def inspect_parts(parts, reason):
    """Combine streamed chunks and reject incomplete or empty responses."""
    combined = "".join(parts)
    print("Received pieces:", parts)
    print("finish_reason:", reason)
    if reason != "stop" or not combined.strip():
        print("Incomplete or empty. Do not treat this as a finished answer.")
        return None
    return combined


def demo_1():
    """Compare a complete stream with a length cutoff and a dropped stream."""
    print("Illustrative chunks for:", CAT_PROMPT)
    print("Result:", inspect_parts(["Cats ", "love warm ", "sunny spots."], "stop"))
    print("Result:", inspect_parts(["Cats ", "love"], "length"))
    print("Result:", inspect_parts(["Cats ", "love"], None))


def live():
    """Stream tokens live and check the final finish_reason."""
    try:
        from openai import APIError, OpenAI
    except ModuleNotFoundError:
        raise SystemExit(
            "Missing Week 5 packages. Activate week5/.venv or run: "
            "python -m pip install -r week5/requirements.txt"
        ) from None

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from model_settings import connection

    settings = connection()
    client = OpenAI(
        base_url=settings["MODEL_URL"],
        api_key=settings["MODEL_KEY"],
        timeout=45,
        max_retries=0,
    )
    model = settings["MODEL_NAME"]
    parts = []
    reason = None
    try:
        stream = client.chat.completions.create(
            model=model,
            stream=True,
            temperature=0.3,
            max_tokens=100,
            messages=[{"role": "user", "content": CAT_PROMPT}],
        )
        print("Streaming -> ", end="", flush=True)
        for event in stream:
            if not event.choices:
                continue
            first = event.choices[0]
            if first.delta.content:
                print(first.delta.content, end="", flush=True)
                parts.append(first.delta.content)
            if first.finish_reason:
                reason = first.finish_reason
        print()
    except APIError as error:
        status = getattr(error, "status_code", "unreachable")
        raise SystemExit(f"Request failed ({status}). See week5/LIVE.md.") from None

    inspect_parts(parts, reason)


if __name__ == "__main__":
    demo_1()
    if "--gemini" in sys.argv or "--live" in sys.argv:
        live()
