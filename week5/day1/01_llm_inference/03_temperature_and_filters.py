"""Week 5 · What changes the choices available to a model?

Run from the repository root
    python week5/day1/01_llm_inference/03_temperature_and_filters.py

Keep the three illustrative starting chances fixed. Try one control at a time.
"""

# Our choices are already sorted from most likely to least likely.
CHANCES = {"late": 0.60, "cold": 0.25, "today": 0.15}


def adjust_temperature(temperature):
    """Rescale the three chances and return a fresh set that sums to one."""
    if temperature <= 0:
        raise ValueError("Use a positive temperature. Show greedy selection separately.")

    # At 0.5, 1 / 0.5 = 2. The ** operator raises a number to a power.
    # Late gets 0.60 ** 2 = 0.36. The new weights sum to 0.445.
    weights = {}
    for word, chance in CHANCES.items():
        weights[word] = chance ** (1 / temperature)

    # Dividing each weight by the same total restores a full 100%.
    # Late now gets 0.36 / 0.445, about 80.9% of the next draws.
    total = sum(weights.values())
    adjusted = {}
    for word, weight in weights.items():
        adjusted[word] = weight / total
    return adjusted


def demo_1():
    """Compare concentration while keeping the prompt and candidates unchanged."""
    for temperature in [1, 0.5, 2]:
        print("Temperature", temperature)
        for word, chance in adjust_temperature(temperature).items():
            print(word, f"{chance:.1%}")  # Round only for display.


def demo_2():
    """Compare a fixed number of choices with a probability threshold."""
    # Top-k keeps the first k words from our sorted list.
    print("Top-k of 2", list(CHANCES)[:2])

    # Top-p stops as soon as the running sum reaches the requested fraction.
    for threshold in [0.8, 0.5]:
        kept = []
        total = 0
        for word, chance in CHANCES.items():
            kept.append(word)
            total += chance
            if total >= threshold:
                break
        print("Top-p", threshold, "keeps", kept)
        print("New chance for late", f"{CHANCES['late'] / total:.1%}")
    # Removing choices cannot establish whether an order really arrived late.


if __name__ == "__main__":
    demo_1()
    demo_2()
