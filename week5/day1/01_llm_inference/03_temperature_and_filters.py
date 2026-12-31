"""Week 5 · How temperature, top-k and top-p reshape token choices.

Run from the repository root
    python week5/day1/01_llm_inference/03_temperature_and_filters.py

Same prompt: "Pick a random number between 1 and 10. Reply with the number only."
Temperature controls consistency, not truth. At 0, a wrong favorite is wrong every time.
"""

import random

# Simplified starting odds for our three top candidate digits (sorted high to low).
CHANCES = {"7": 0.60, "3": 0.25, "4": 0.15}


def adjust_temperature(temperature):
    """Rescale the candidate odds and return a fresh set summing to 1."""
    if temperature <= 0:
        raise ValueError("Use a positive temperature. Show greedy selection separately.")

    # At 0.5, 1 / 0.5 = 2. "7" gets 0.60 ** 2 = 0.36. Total weight = 0.445.
    # Rescaling gives "7" -> 0.36 / 0.445 ≈ 80.9%.
    weights = {token: prob ** (1 / temperature) for token, prob in CHANCES.items()}
    total = sum(weights.values())
    return {token: weight / total for token, weight in weights.items()}


def demo_1():
    """Compare how sharply the odds concentrate across three temperatures."""
    for temperature in [1, 0.5, 2]:
        print("Temperature", temperature)
        for token, prob in adjust_temperature(temperature).items():
            print(f"  {token!r}: {prob:.1%}")


def demo_2():
    """Compare top-k (a count) with top-p (a cumulative probability threshold)."""
    print("Top-k = 2 keeps:", list(CHANCES)[:2])
    for threshold in [0.8, 0.5]:
        kept = []
        total = 0.0
        for token, prob in CHANCES.items():
            kept.append(token)
            total += prob
            if total >= threshold:
                break
        print(f"Top-p = {threshold} keeps: {kept} (new chance for '7': {CHANCES['7'] / total:.1%})")


def demo_3():
    """Ask 10 times under each setting and tally the answers."""
    rng = random.Random(7)
    settings = [
        ("temperature=0 (greedy)", {"7": 1.0}),
        ("temperature=1.5", adjust_temperature(1.5)),
        ("temperature=1.5, top_k=2", {"7": 0.68, "3": 0.32}),
        ("temperature=1.5, top_p=0.5", {"7": 1.0}),
    ]
    for label, probs in settings:
        tokens = list(probs.keys())
        weights = list(probs.values())
        counts = {}
        for _ in range(10):
            pick = rng.choices(tokens, weights=weights, k=1)[0]
            counts[pick] = counts.get(pick, 0) + 1
        tally = "  ".join(f"{tok} x{n}" for tok, n in sorted(counts.items(), key=lambda item: -item[1]))
        print(f"{label:28} -> {tally}")


if __name__ == "__main__":
    demo_1()
    demo_2()
    demo_3()
