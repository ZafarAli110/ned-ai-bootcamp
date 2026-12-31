"""Week 5 · Context budget and the three ways a reply stops.

Run from the repository root
    python week5/day1/01_llm_inference/04_mini_reply_budget.py

demo_1 calculates remaining space in a 128-token context window.
demo_2 compares the three stop cases for "Describe a cat in three sentences."
"""


def demo_1():
    """Budget the shared space for input tokens and generated output tokens."""
    window = 128
    instructions_and_formatting = 18
    history = 50
    question = 20
    requested = 50

    used = instructions_and_formatting + history + question
    free = window - used
    print(f"Used {used} tokens. Free {free} tokens.")
    if requested > free:
        print(f"Short by {requested - free} tokens.")
    else:
        print("The requested reply fits.")


def demo_2():
    """Compare natural stop, stop text, and hitting max_tokens."""
    print('Prompt: "Describe a cat in three sentences."')
    runs = [
        ("Default (natural end)", "Cats love warm sunny spots. They nap often. They purr when happy.", "stop"),
        ('stop=["."]', "Cats love warm sunny spots", "stop"),
        ("max_tokens=8", "Cats love warm sunny spots. They", "length"),
    ]
    for setting, text, reason in runs:
        print(f"\nSetting: {setting}")
        print(f"  Text: {text!r}")
        print(f"  finish_reason: {reason}")
        if reason != "stop":
            print("  -> Truncated mid-sentence! Do not treat this as a finished answer.")


if __name__ == "__main__":
    demo_1()
    demo_2()
