"""Week 5 · Can a model see the first turn?

Run from the repository root
    python week5/day1/02_build_a_chatbot/03_conversation_history.py

Predict the evidence in each request. Add --live to compare model answers.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import APIError, OpenAI

# The application supplies the rule. The user supplies the facts.
# In one local run, "Use only this chat. Answer with the ID or unknown."
# produced unknown even with the history. Try that rule after the first comparison.
RULE = {
    "role": "system",
    "content": ("This is a fictional order ID extraction exercise. For 'Which order?' "
                "copy the digits after # from earlier messages. If there is no #, "
                "reply unknown. Return digits or unknown only."),
}
QUESTION = {"role": "user", "content": "Which order?"}


def requests():
    """Construct two requests with identical instructions and follow-up text."""
    alone = [RULE, QUESTION]
    history = [RULE]
    history.append({"role": "user", "content": "My order is #4821."})
    # We supply the previous assistant turn, just as a chat app would.
    history.append({"role": "assistant", "content": "I see order #4821."})
    history.append(QUESTION)
    return [alone, history]


def demo_1():
    """Inspect the words that will reach the model before sending anything."""
    for messages in requests():
        print("New request")
        for turn in messages:
            print(turn["role"], turn["content"])
        # A chat template formats the messages into text for this model.
        # A file on the laptop is also invisible unless we supply its contents.


def practice():
    """Lab 3. Complete a fresh conversation, then inspect it before sending."""
    turns = [RULE, {"role": "user", "content": "My order is #0368."}]
    # TODO Append the assistant's reply "I see order #0368." with the right role.
    # TODO Append the same follow-up question used in the controlled comparison.
    print("Your practice request", turns)


def live():
    """Measure the extra input tokens needed to include the previous turns."""
    # Read this week's ignored .env file. Existing terminal settings take priority.
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    client = OpenAI(base_url=os.environ["MODEL_URL"], api_key=os.environ["MODEL_KEY"],
                    timeout=45, max_retries=0)
    model = os.environ["MODEL_NAME"]
    for messages in requests():
        reply = client.chat.completions.create(
            model=model, messages=messages, temperature=0, max_tokens=32,
        )
        if not reply.choices:
            print("No answer available.")
            continue
        first = reply.choices[0]
        print("Live answer", first.message.content, "| finish", first.finish_reason)
        if reply.usage:
            print("Input tokens", reply.usage.prompt_tokens)
    # A lucky guess in the first reply still has no evidence. Never mix chats.


if __name__ == "__main__":
    demo_1()
    # practice()  # Uncomment for Lab 3. This function only prints the request.
    if "--live" in sys.argv:
        try:
            live()
        except KeyError as error:
            raise SystemExit(f"Missing {error}. See week5/.env.example.") from None
        except APIError:
            raise SystemExit("Model call failed. Check the server, settings and access.") from None
