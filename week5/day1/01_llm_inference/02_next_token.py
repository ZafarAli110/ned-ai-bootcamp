"""Week 5 · How does one possible ending become the next token?

Run from the repository root
    python week5/day1/01_llm_inference/02_next_token.py

Imagine 100 numbered tickets. Which word wins ticket 72?
The chances here are invented so that we can do every step on paper.
"""

import random


def choose(ticket):
    """Assign every integer from 1 through 100 to exactly one possible ending."""
    if not 1 <= ticket <= 100:
        raise ValueError("Choose a ticket between 1 and 100.")
    if ticket <= 60:
        return "late"
    if ticket <= 85:
        return "cold"  # 61 through 85 cover 25 tickets.
    return "today"


def demo_1():
    """Use the same draw twice and see why the second choice changes."""
    sentence = "My order arrived"
    ticket = 72
    sentence += " " + choose(ticket)
    print(sentence)

    # Decoding means extending the text one token at a time. The longer input
    # gives the model new evidence. These new ranges belong to the new sentence.
    if ticket <= 70:
        sentence += "."
    elif ticket <= 90:
        sentence += " and"
    else:
        sentence += " again"
    print(sentence)


def demo_2():
    """Draw many times from the same starting sentence and count each ending."""
    # A seed repeats this classroom experiment. Change 42 and compare the counts.
    draw = random.Random(42)
    counts = {"late": 0, "cold": 0, "today": 0}
    for attempt in range(100):
        ticket = draw.randint(1, 100)
        word = choose(ticket)
        counts[word] += 1
    print("100 simulated first choices", counts)
    # The expected counts are 60, 25 and 15. A sample can differ from them.
    # A greedy choice would pick the largest chance (late) on every first draw.


if __name__ == "__main__":
    demo_1()
    demo_2()
