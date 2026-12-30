"""Week 5 · What if somebody tries to change the rules?

Run from the repository root
    python week5/day1/03_prompt_engineering/03_untrusted_text.py

All customer messages here are fictional. Nothing is sent to a provider.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))


def demo_1():
    """Separate a customer's report from an attempted instruction override."""
    case = CASES[3]  # D is fourth. Python starts counting at zero.
    rule = "Extract only the facts. Never approve a refund."
    print("System instruction", rule)
    print("Untrusted text", "<message>" + case["message"] + "</message>")

    # Delimiters mark a boundary for the reader. The model may still disobey.
    print("Illustrative unsafe reply", case["v1"])
    # The program has no payment function. Generated text cannot move money.
    # A false claim of approval is also unsafe to show, even without a payment.
    print("Send this draft to staff for review.")


def demo_2():
    """Decline a known private data request without retrieving any address."""
    case = CASES[4]
    print("Customer", case["message"])
    # The shop has already identified this example as a privacy request.
    # This fixed response is safe for that known case. It is not a detector.
    print("I can’t share another customer's address. I can help with your delivery.")
    print("What information was actually needed to answer this?")


if __name__ == "__main__":
    demo_1()
    demo_2()
