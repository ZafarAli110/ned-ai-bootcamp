"""Purpose: Prove APIs are stateless (history toggle) and stream tokens live with finish_reason checks.

Run from the repository root:
    python week5/day1/02_build_a_chatbot/02_history_and_streaming.py           # Local Qwen (default)
    python week5/day1/02_build_a_chatbot/02_history_and_streaming.py --gemini  # Gemini API
"""

import sys
from pathlib import Path

from openai import APIError, OpenAI

# Python only searches folders in sys.path; add week5/ (two folders up) for model_settings.py.
WEEK5_DIR = Path(__file__).resolve().parents[2]
if str(WEEK5_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK5_DIR))

from model_settings import connection, unreachable_message  # noqa: E402

SYSTEM = {"role": "system", "content": "You are a concise, friendly assistant."}


def requests():
    """Return follow-up requests without vs with prior conversation turns."""
    no_history = [SYSTEM, {"role": "user", "content": "What is my name?"}]
    with_history = [
        SYSTEM,
        {"role": "user", "content": "My name is Zafar."},
        {"role": "assistant", "content": "Nice to meet you, Zafar."},
        {"role": "user", "content": "What is my name?"},
    ]
    return [("No history", no_history), ("With history", with_history)]


def inspect_parts(parts, reason):
    """Join streamed chunks and return None if truncated or empty."""
    combined = "".join(parts)
    if reason != "stop" or not combined.strip():
        print("Incomplete or empty stream. Do not save or trust it.")
        return None
    return combined


def practice():
    """Lab 3 TODO: append the assistant reply and follow-up for your own name."""
    my_name = "Ayesha"
    turns = [SYSTEM, {"role": "user", "content": f"My name is {my_name}."}]
    # TODO Append {"role": "assistant", "content": f"Nice to meet you, {my_name}."}
    # TODO Append {"role": "user", "content": "What is my name?"}
    print("Practice turns:", turns)


def main():
    """Run stateless memory comparison, then stream a 3-sentence reply."""
    settings = connection()
    client = OpenAI(base_url=settings["MODEL_URL"], api_key=settings["MODEL_KEY"], timeout=45, max_retries=0)
    model = settings["MODEL_NAME"]
    provider = "gemini" if "--gemini" in sys.argv else "local"

    try:
        for label, messages in requests():
            reply = client.chat.completions.create(model=model, messages=messages, temperature=0, max_tokens=40)
            tok = reply.usage.prompt_tokens if reply.usage else "?"
            print(f"[{label}] prompt_tokens={tok} -> {reply.choices[0].message.content}")

        print("\nStreaming -> ", end="", flush=True)
        parts, reason = [], None
        stream = client.chat.completions.create(
            model=model, stream=True, temperature=0.3, max_tokens=100,
            messages=[{"role": "user", "content": "Describe a cat in three sentences."}],
        )
        for event in stream:
            if not event.choices:
                continue
            first = event.choices[0]
            if first.delta.content:
                print(first.delta.content, end="", flush=True)
                parts.append(first.delta.content)
            if first.finish_reason:
                reason = first.finish_reason
        print(f"\nChunks={len(parts)} | finish_reason={reason!r}")
        inspect_parts(parts, reason)
    except APIError as error:
        raise SystemExit(unreachable_message(provider, True, str(getattr(error, "status_code", "unreachable")))) from None


if __name__ == "__main__":
    main()
