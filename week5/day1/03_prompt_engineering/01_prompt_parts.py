"""Week 5 · Can a keyword tell us what the customer wants?

Run from the repository root
    python week5/day1/03_prompt_engineering/01_prompt_parts.py

Predict the result before reading demo_2. We inspect prompts without making calls.
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
MESSAGES = [
    "Order #0912 came late. Please refund me.",
    "Order #0912 came late. Please do not refund me.",
]


def demo_1():
    """Break the tempting keyword rule by changing only the customer's request."""
    for message in MESSAGES:
        print(message)
        print("Contains refund?", "refund" in message.lower())
    # Both contain the word. Only the first actually asks for the money back.


def demo_2():
    """Compare instructions alone with instructions that include examples."""
    # A prompt is what we give the model. A template is a reusable pattern.
    rule = "Return yes only for a refund request. Else return no."
    template = "Customer text: {message}"
    message = "I want my money back."

    # Zero-shot means no worked examples. Few-shot includes a few demonstrations.
    print("Zero-shot")
    print(rule)
    print(template.format(message=message))
    print("Few-shot")
    print(rule)
    print(MESSAGES[0], "=> yes")
    print(MESSAGES[1], "=> no")
    print(template.format(message=message))
    # Now predict the answer even though the word refund is absent.


def demo_3():
    """Read the complete prompts that the shop will compare on separate cases."""
    for filename in ["v1.txt", "v2.txt"]:
        prompt = (HERE / filename).read_text(encoding="utf-8")
        print(filename, prompt)
    # In V2, mark the role, task, context, constraints and output format.
    # A baseline is the starting version we use for comparison.


if __name__ == "__main__":
    demo_1()
    demo_2()
    demo_3()
