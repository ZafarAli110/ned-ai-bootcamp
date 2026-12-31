"""Week 5 · Why are LLMs not truly random?

Run from the repository root
    python week5/day1/01_llm_inference/02_next_token.py

Prompt: "Pick a random number between 1 and 10. Reply with the number only."
Ask an LLM for a random number and it strongly favors "7".
These 60 / 25 / 15 chances are simplified for hand calculation.
"""

import random


def choose(ticket):
    """Map integers 1 through 100 to three candidate digit tokens."""
    if not 1 <= ticket <= 100:
        raise ValueError("Choose a ticket between 1 and 100.")
    if ticket <= 60:
        return "7"
    if ticket <= 85:
        return "3"  # 61 through 85 cover 25 tickets.
    return "4"


def demo_1():
    """Draw one ticket and read which candidate wins."""
    ticket = 72
    print("Prompt: Pick a random number between 1 and 10.")
    print(f"Ticket {ticket} lands on -> {choose(ticket)!r}")
    # Ticket 1..60 picks "7", 61..85 picks "3", 86..100 picks "4".
    # Even when "7" leads, sampling can still draw an underdog like "3".


def demo_2():
    """Simulate 100 draws from the same prompt and tally the winners."""
    rng = random.Random(42)
    counts = {"7": 0, "3": 0, "4": 0}
    for _ in range(100):
        counts[choose(rng.randint(1, 100))] += 1
    print("100 simulated draws:", counts)
    # Expected counts are 60, 25 and 15. Greedy decoding always picks "7".


if __name__ == "__main__":
    demo_1()
    demo_2()
