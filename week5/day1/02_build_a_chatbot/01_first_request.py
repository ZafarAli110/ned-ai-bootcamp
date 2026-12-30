"""Week 5 · Can Python ask the model a question?

Run from the repository root
    python week5/day1/02_build_a_chatbot/01_first_request.py

Use --live after setup to send two real requests. Otherwise inspect a replay.
"""

import time
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import APIError, OpenAI

QUESTION = "Reply with only the digits in order #4821."
# A role tells the chat server who supplied the words in content.
MESSAGES = [{"role": "user", "content": QUESTION}]


def demo_1():
    """Find the answer inside selected fields from a recorded local response."""
    print("Recorded Qwen example. Request messages", MESSAGES)
    reply = {
        "choices": [{"message": {"content": "4821"}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 25, "completion_tokens": 5},
    }
    # The surrounding record carries more than the answer. Lists start at zero.
    first = reply["choices"][0]
    print(first["message"]["content"], first["finish_reason"], reply["usage"])


def live():
    """Ask the same question twice, changing only the maximum reply length."""
    # Read this week's ignored .env file. Existing terminal settings take priority.
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    client = OpenAI(base_url=os.environ["MODEL_URL"], api_key=os.environ["MODEL_KEY"],
                    timeout=45, max_retries=0)
    model = os.environ["MODEL_NAME"]
    print("Live model", model)  # Never print MODEL_KEY.

    for limit in [2, 16]:
        # The SDK sends our settings and messages to the server's chat endpoint.
        # The clock difference measures how long we waited for the whole reply.
        start = time.perf_counter()
        reply = client.chat.completions.create(
            model=model, messages=MESSAGES, temperature=0, max_tokens=limit,
        )
        seconds = time.perf_counter() - start

        # The SDK gives us Python objects. The first choice holds a message.
        if not reply.choices:
            print("No answer available.")
            continue
        first = reply.choices[0]
        print("Cap", limit, "| seconds", round(seconds, 3))
        print("Text", first.message.content, "| reason", first.finish_reason)
        if reply.usage:
            print("Input tokens", reply.usage.prompt_tokens)
            print("Output tokens", reply.usage.completion_tokens)
        if first.finish_reason == "stop":
            print("Matches the source?", first.message.content == "4821")
        else:
            print("Do not use this incomplete response.")


if __name__ == "__main__":
    demo_1()
    if "--live" in sys.argv:
        try:
            live()
        except KeyError as error:
            raise SystemExit(f"Missing {error}. See week5/.env.example.") from None
        except APIError:
            raise SystemExit("Model call failed. Check the server, settings and access.") from None
