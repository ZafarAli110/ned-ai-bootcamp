"""Week 5 · A faster answer lost a fact. Would you switch?

Run from the repository root
    python week5/day2/02_model_providers/03_mini_provider_choice.py

All prices, waits and observations below are fictional, as on Sunday's slide.
"""


def estimate_dollars(input_tokens, output_tokens):
    """Apply Sunday's invented prices per million tokens."""
    input_dollars = input_tokens * 2 / 1_000_000
    output_dollars = output_tokens * 6 / 1_000_000
    return input_dollars + output_dollars


def demo_1():
    """Compare two answers for A with the same expected facts."""
    local_seconds = 3.2
    hosted_seconds = 1.4
    print("Illustrative local summary: Late by 45 minutes, cold food, refund requested.")
    print("Illustrative hosted summary: Late by 45 minutes, refund requested.")
    difference = local_seconds - hosted_seconds
    print("Illustrative time saved in seconds", round(difference, 1))
    print("Which fact did the second summary drop?")


def demo_2():
    """Calculate a hosted estimate without treating local hardware as free."""
    bill = estimate_dollars(100, 50)
    print(f"One hypothetical hosted request costs ${bill:.4f}")
    print("Local inference still consumes hardware time and electricity.")
    # TODO Use your own token counts only if the provider supplied them.
    # A missing measurement is unknown. It does not mean a zero-dollar bill.


if __name__ == "__main__":
    demo_1()
    demo_2()
