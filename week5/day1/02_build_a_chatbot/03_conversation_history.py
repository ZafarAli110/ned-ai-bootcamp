"""Week 5 · Stateless APIs: every call starts from zero unless you resend history.

Run from the repository root:
    python week5/day1/02_build_a_chatbot/03_conversation_history.py           # offline replay
    python week5/day1/02_build_a_chatbot/03_conversation_history.py --gemini  # Gemini free tier
    python week5/day1/02_build_a_chatbot/03_conversation_history.py --live    # optional local Qwen

"Memory" in a chatbot is simply your Python app storing earlier turns in a list
and resending that whole list on every new request.
"""

import sys
from pathlib import Path

SYSTEM = {"role": "system", "content": "You are a concise, friendly assistant."}


def requests():
    """Compare asking a follow-up with NO history vs. WITH prior turns."""
    without_memory = [
        SYSTEM,
        {"role": "user", "content": "What is my name?"},
    ]
    with_memory = [
        SYSTEM,
        {"role": "user", "content": "My name is Zafar."},
        {"role": "assistant", "content": "Nice to meet you, Zafar."},
        {"role": "user", "content": "What is my name?"},
    ]
    return [("No history (broken memory)", without_memory), ("With history (fixed)", with_memory)]


def demo_1():
    """Print the exact message list sent on both requests."""
    for label, messages in requests():
        print(f"\n=== {label} ===")
        for turn in messages:
            print(f"  {turn['role']:9}: {turn['content']}")
    # Call 1 has zero evidence of the name. Call 2 includes both earlier turns.


def practice():
    """Lab 3 TODO: build your own two-turn conversation and inspect it."""
    my_name = "Ayesha"
    turns = [SYSTEM, {"role": "user", "content": f"My name is {my_name}."}]
    # TODO Append {"role": "assistant", "content": f"Nice to meet you, {my_name}."}
    # TODO Append {"role": "user", "content": "What is my name?"}
    print("\nPractice request:", turns)


def live():
    """Run both requests live and watch prompt_tokens grow when history is included."""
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
    for label, messages in requests():
        try:
            reply = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0,
                max_tokens=40,
            )
        except APIError as error:
            status = getattr(error, "status_code", "unreachable")
            raise SystemExit(f"Request failed ({status}). See week5/LIVE.md.") from None
        if reply.choices:
            print(f"\n[{label}] -> {reply.choices[0].message.content}")
            if reply.usage:
                print("  prompt_tokens:", reply.usage.prompt_tokens)


if __name__ == "__main__":
    demo_1()
    # practice()  # Uncomment for Lab 3.
    if "--gemini" in sys.argv or "--live" in sys.argv:
        live()
