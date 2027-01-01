"""Purpose: First live call (latency, tokens, cost) plus 3 system roles on one question.

Run from the repository root:
    python week5/day1/02_build_a_chatbot/01_first_request.py           # Local Qwen (default)
    python week5/day1/02_build_a_chatbot/01_first_request.py --gemini  # Gemini API
"""

import sys
import time
from pathlib import Path

from openai import APIError, OpenAI

# Python only searches folders in sys.path; add week5/ (two folders up) for model_settings.py.
WEEK5_DIR = Path(__file__).resolve().parents[2]
if str(WEEK5_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK5_DIR))

from model_settings import connection, unreachable_message  # noqa: E402

PASSWORD_QUESTION = "Should I store passwords in my database?"
SYSTEM_ROLES = [
    ("Helper", "You are a helpful assistant."),
    ("Security reviewer", "Answer in max 2 sentences and name the specific hashing technique."),
    ("Binary", "Answer only with YES or NO."),
]


def estimate_dollars(input_tokens, output_tokens):
    """Estimate cost at fictional rates: $1 per 1M input and $4 per 1M output tokens."""
    return (input_tokens * 1.0 + output_tokens * 4.0) / 1_000_000


def ask(client, model, messages, max_tokens=80):
    """Send one non-retry request and return (reply, elapsed_seconds)."""
    start = time.perf_counter()
    reply = client.chat.completions.create(
        model=model, messages=messages, temperature=0, max_tokens=max_tokens
    )
    return reply, time.perf_counter() - start


def main():
    """Run one call for latency/cost, then compare three system roles."""
    settings = connection()
    client = OpenAI(base_url=settings["MODEL_URL"], api_key=settings["MODEL_KEY"], timeout=45, max_retries=0)
    model = settings["MODEL_NAME"]
    provider = "gemini" if "--gemini" in sys.argv else "local"

    try:
        reply, sec = ask(client, model, [{"role": "user", "content": "In one sentence: what is a token?"}])
        first = reply.choices[0]
        print(f"[{model}] ({sec:.2f}s, {first.finish_reason}) {first.message.content}")
        if reply.usage:
            cost = estimate_dollars(reply.usage.prompt_tokens, reply.usage.completion_tokens)
            print(f"  Tokens in/out: {reply.usage.prompt_tokens}/{reply.usage.completion_tokens} | ~$1/$4 est: ${cost * 1000:.4f} per 1,000 calls")

        print(f"\nQuestion: {PASSWORD_QUESTION}")
        for label, system_prompt in SYSTEM_ROLES:
            reply, sec = ask(client, model, [{"role": "system", "content": system_prompt}, {"role": "user", "content": PASSWORD_QUESTION}])
            print(f"  [{label}] ({sec:.2f}s) -> {reply.choices[0].message.content}")
    except APIError as error:
        raise SystemExit(unreachable_message(provider, True, str(getattr(error, "status_code", "unreachable")))) from None


if __name__ == "__main__":
    main()
