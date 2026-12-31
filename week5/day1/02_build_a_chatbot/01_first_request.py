"""Week 5 · First API request and the power of system instructions.

Run from the repository root:
    python week5/day1/02_build_a_chatbot/01_first_request.py           # offline replay
    python week5/day1/02_build_a_chatbot/01_first_request.py --gemini  # Gemini free tier (primary)
    python week5/day1/02_build_a_chatbot/01_first_request.py --live    # optional local Qwen

See week5/LIVE.md for API key setup. Always use fictional text on free hosted tiers.
"""

import sys
import time
from pathlib import Path

SIMPLE_QUESTION = "In one sentence: what is a token in a language model?"
PASSWORD_QUESTION = "Should I store passwords in my database?"
SYSTEM_ROLES = [
    ("Generic helper", "You are a helpful assistant."),
    (
        "Senior security reviewer",
        "You are a senior security reviewer. Answer in at most two sentences and name the specific technique.",
    ),
    ("Strict binary", "Answer only with YES or NO."),
]


def demo_1():
    """Inspect selected fields inside a recorded chat-completion response."""
    messages = [{"role": "user", "content": SIMPLE_QUESTION}]
    print("Recorded request:", messages)
    reply = {
        "choices": [
            {
                "message": {
                    "content": "A token is a small piece of text (a word, subword, or symbol) that a model processes as a numeric ID."
                },
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 18, "completion_tokens": 25},
    }
    first = reply["choices"][0]
    print("Reply:", first["message"]["content"])
    print("finish_reason:", first["finish_reason"], "| usage:", reply["usage"])


def demo_2():
    """Same user question, three very different system instructions (illustrative replay)."""
    print("\nQuestion:", PASSWORD_QUESTION)
    replays = [
        "No, you should never store plain-text passwords directly in your database. Always hash them first.",
        "Never store plain-text passwords; hash them with a slow salted algorithm such as Argon2id or bcrypt.",
        "NO",
    ]
    for (label, system_prompt), answer in zip(SYSTEM_ROLES, replays, strict=True):
        print(f"\n[{label}] system={system_prompt!r}")
        print("  -> Illustrative reply:", answer)


def live():
    """Send both experiments live using --gemini (primary) or --live (optional local Qwen)."""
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
    print("\nLive model:", model)

    print("\n--- Part 1: One question, one answer ---")
    start = time.perf_counter()
    try:
        reply = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": SIMPLE_QUESTION}],
            temperature=0,
            max_tokens=80,
        )
    except APIError as error:
        status = getattr(error, "status_code", "unreachable")
        raise SystemExit(f"Request failed ({status}). See week5/LIVE.md.") from None
    seconds = time.perf_counter() - start
    if reply.choices:
        first = reply.choices[0]
        print(f"({seconds:.2f}s, {first.finish_reason}) {first.message.content}")
        if reply.usage:
            print("Tokens in/out:", reply.usage.prompt_tokens, "/", reply.usage.completion_tokens)

    print("\n--- Part 2: Same question, three system roles ---")
    for label, system_prompt in SYSTEM_ROLES:
        try:
            reply = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": PASSWORD_QUESTION},
                ],
                temperature=0,
                max_tokens=80,
            )
        except APIError as error:
            status = getattr(error, "status_code", "unreachable")
            raise SystemExit(f"Request failed ({status}). See week5/LIVE.md.") from None
        if reply.choices:
            print(f"[{label}] -> {reply.choices[0].message.content}")


if __name__ == "__main__":
    demo_1()
    demo_2()
    if "--gemini" in sys.argv or "--live" in sys.argv:
        live()
