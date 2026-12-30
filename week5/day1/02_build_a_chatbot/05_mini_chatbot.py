"""Week 5 · Give a chatbot its own short history.

Run from the repository root
    python week5/day1/02_build_a_chatbot/05_mini_chatbot.py

The default replays a two-turn conversation. Add --live to type your own
fictional messages. Use /new to clear the chat and /quit to stop.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import APIError, OpenAI


def new_chat():
    """Start a fresh conversation with only the application's instruction."""
    rule = ("This is a fictional order ID extraction exercise. Copy any supplied ID. "
            "For 'Which order?' repeat the digits after # from earlier messages. "
            "If there is no #, reply unknown. Never invent an order.")
    return [{"role": "system", "content": rule}]


def demo_1():
    """Show exactly what an application stores between two example turns."""
    history = new_chat()
    print("Illustrative replay")
    examples = [
        ("My order is #4821.", "I see order #4821."),
        ("Which order?", "#4821"),
    ]
    for question, answer in examples:
        history.append({"role": "user", "content": question})
        print("Sent", history)
        history.append({"role": "assistant", "content": answer})
        print("Received", answer)


def live():
    """Keep one short conversation in memory without writing customer text to disk."""
    # Read this week's ignored .env file. Existing terminal settings take priority.
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    client = OpenAI(base_url=os.environ["MODEL_URL"], api_key=os.environ["MODEL_KEY"],
                    timeout=45, max_retries=0)
    model = os.environ["MODEL_NAME"]
    history = new_chat()
    print("Live model. Use fictional data only. Type /new or /quit.")
    while True:
        question = input("You > ").strip()
        if question == "/quit":
            break
        if question == "/new":
            history = new_chat()
            continue
        if not question:
            continue

        # Build a candidate turn first. A failed call must not pollute history.
        user = {"role": "user", "content": question}
        reply = client.chat.completions.create(
            model=model, messages=history + [user], temperature=0, max_tokens=128,
        )
        if not reply.choices:
            print("No answer available.")
            continue
        first = reply.choices[0]
        answer = first.message.content
        if first.finish_reason != "stop" or not answer:
            print("No complete reply. Please try again.")
            continue

        print("Assistant >", answer)
        history.append(user)
        history.append({"role": "assistant", "content": answer})
        # Each turn uses more tokens. Try /new before changing customers.


if __name__ == "__main__":
    demo_1()
    if "--live" in sys.argv:
        try:
            live()
        except KeyError as error:
            raise SystemExit(f"Missing {error}. See week5/.env.example.") from None
        except APIError:
            raise SystemExit("Model call failed. Check the server, settings and access.") from None
