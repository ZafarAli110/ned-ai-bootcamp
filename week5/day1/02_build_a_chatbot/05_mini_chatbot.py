"""Week 5 · Mini chatbot + context boundary (tickets.csv).

Run from the repository root:
    python week5/day1/02_build_a_chatbot/05_mini_chatbot.py           # offline demo
    python week5/day1/02_build_a_chatbot/05_mini_chatbot.py --gemini  # interactive chat (Gemini)
    python week5/day1/02_build_a_chatbot/05_mini_chatbot.py --live    # interactive chat (local Qwen)

Inside live chat: type /new to clear memory before switching topics/customers, /quit to stop.
"""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def new_chat():
    """Start a fresh conversation with only the system instruction."""
    return [
        {
            "role": "system",
            "content": "You are a concise study and engineering assistant. Do not invent missing facts.",
        }
    ]


def actual_ticket_average(csv_path):
    """Compute the exact average hours per ticket in Python (never leave sums to guessing)."""
    with csv_path.open(encoding="utf-8", newline="") as file:
        hours = [float(row["hours"]) for row in csv.DictReader(file)]
    return round(sum(hours) / len(hours), 1)


def demo_1():
    """Show the context boundary: a filename alone gives the model zero file access."""
    csv_path = HERE / "tickets.csv"
    csv_text = csv_path.read_text(encoding="utf-8")
    exact_avg = actual_ticket_average(csv_path)

    print("=== Request A: Filename only (no file contents sent) ===")
    print("  user: What is the average time per ticket in tickets.csv?")
    print("  -> Without the file, the model can only guess (same guess every time at temperature=0).")

    print("\n=== Request B: File contents pasted into prompt ===")
    first_lines = "\n".join(csv_text.splitlines()[:4])
    print("  user: What is the average time per ticket?\n" + first_lines + "\n  ...")
    print(f"  -> Exact average computed by Python: {exact_avg} hours")
    # Even when the CSV is in context, Python arithmetic is exact and reliable.


def live():
    """Interactive multi-turn chatbot showing how history grows and resets with /new."""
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
    history = new_chat()
    print("\nInteractive chatbot ready. Type /new to clear memory or /quit to stop.")

    while True:
        question = input("You > ").strip()
        if question == "/quit":
            break
        if question == "/new":
            history = new_chat()
            print("(Memory cleared.)")
            continue
        if not question:
            continue

        user_turn = {"role": "user", "content": question}
        try:
            reply = client.chat.completions.create(
                model=model,
                messages=history + [user_turn],
                temperature=0,
                max_tokens=160,
            )
        except APIError as error:
            status = getattr(error, "status_code", "unreachable")
            raise SystemExit(f"Request failed ({status}). See week5/LIVE.md.") from None

        if not reply.choices or reply.choices[0].finish_reason != "stop":
            print("No complete reply. Try again.")
            continue

        answer = reply.choices[0].message.content or ""
        print("Assistant >", answer)
        # Only append completed turns so failed calls never pollute history.
        history.append(user_turn)
        history.append({"role": "assistant", "content": answer})
        if reply.usage:
            print(f"  [turns={len(history)} | prompt_tokens={reply.usage.prompt_tokens}]")


if __name__ == "__main__":
    demo_1()
    if "--gemini" in sys.argv or "--live" in sys.argv:
        live()
