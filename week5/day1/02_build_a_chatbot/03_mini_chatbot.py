"""Purpose: Show the tickets.csv file boundary live and run a /new + /quit terminal chatbot.

Run from the repository root:
    python week5/day1/02_build_a_chatbot/03_mini_chatbot.py           # Local Qwen (default)
    python week5/day1/02_build_a_chatbot/03_mini_chatbot.py --gemini  # Gemini API
"""

import csv
import sys
from pathlib import Path

from openai import APIError, OpenAI

HERE = Path(__file__).resolve().parent
# Python only searches folders in sys.path; add week5/ (two folders up) for model_settings.py.
WEEK5_DIR = Path(__file__).resolve().parents[2]
if str(WEEK5_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK5_DIR))

from model_settings import connection, unreachable_message  # noqa: E402


def new_chat():
    """Start a fresh message list containing only the system instruction."""
    return [{"role": "system", "content": "Be concise. Do not invent missing facts."}]


def actual_ticket_average(csv_path):
    """Calculate the exact mean ticket hours in Python (never leave math to guessing)."""
    with csv_path.open(encoding="utf-8", newline="") as file:
        hours = [float(row["hours"]) for row in csv.DictReader(file)]
    return round(sum(hours) / len(hours), 1)


def main():
    """Compare filename-only vs pasted tickets.csv, then start interactive chat."""
    settings = connection()
    client = OpenAI(base_url=settings["MODEL_URL"], api_key=settings["MODEL_KEY"], timeout=45, max_retries=0)
    model = settings["MODEL_NAME"]
    provider = "gemini" if "--gemini" in sys.argv else "local"

    csv_path = HERE / "tickets.csv"
    question = "What is the average time per ticket in tickets.csv? Reply in one sentence."
    try:
        for label, content in [
            ("Filename only", question),
            ("CSV pasted", f"{question}\n\ntickets.csv:\n{csv_path.read_text(encoding='utf-8')}"),
        ]:
            reply = client.chat.completions.create(model=model, messages=[{"role": "user", "content": content}], temperature=0, max_tokens=80)
            print(f"[{label}] -> {reply.choices[0].message.content}")
        print(f"[Exact Python] -> {actual_ticket_average(csv_path)} hours")

        history = new_chat()
        print(f"\nChat ready on {model}. Type /new to reset memory, /quit to exit.")
        while True:
            text = input("You > ").strip()
            if text == "/quit":
                break
            if text == "/new":
                history = new_chat()
                print("(Memory cleared.)")
                continue
            if not text:
                continue
            user_turn = {"role": "user", "content": text}
            reply = client.chat.completions.create(model=model, messages=history + [user_turn], temperature=0, max_tokens=160)
            first = reply.choices[0]
            if first.finish_reason != "stop":
                print("Incomplete reply. Try again.")
                continue
            answer = first.message.content or ""
            print("Assistant >", answer)
            history.extend([user_turn, {"role": "assistant", "content": answer}])
            if reply.usage:
                print(f"  [turns={len(history)} | prompt_tokens={reply.usage.prompt_tokens}]")
    except APIError as error:
        raise SystemExit(unreachable_message(provider, True, str(getattr(error, "status_code", "unreachable")))) from None


if __name__ == "__main__":
    main()
