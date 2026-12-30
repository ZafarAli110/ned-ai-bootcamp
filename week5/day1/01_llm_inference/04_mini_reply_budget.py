"""Week 5 · Will the whole order number fit?

Run from the repository root
    python week5/day1/01_llm_inference/04_mini_reply_budget.py

The first calculation is hypothetical. The second uses two real local Qwen runs.
"""


def demo_1():
    """Budget the shared space for the input and the generated answer."""
    # The context window is the total number of tokens this example can hold.
    # Actual server limits vary. Formatting and earlier messages take space too.
    window = 128
    instructions_and_formatting = 18
    history = 50
    question = 20
    requested = 50

    used = instructions_and_formatting + history + question
    free = window - used
    print("Used", used, "tokens. Free", free, "tokens.")
    if requested > free:
        print("Short by", requested - free, "tokens.")
    else:
        print("The requested reply fits.")
    # Change history to 40. Which earlier fact might you lose by shortening it?


def demo_2():
    """Replay one prompt at two output caps and inspect the finish reason."""
    print("Recorded Qwen question: Reply with only the digits in order #4821.")
    # The keys are maximum output token counts. Each value holds text and a reason.
    runs = {2: ("48", "length"), 16: ("4821", "stop")}
    for limit, response in runs.items():
        text, reason = response
        print("Limit", limit, "returned", text, "with reason", reason)
        if reason != "stop":
            print("Incomplete. Keep this out of the ticket.")
            continue
        # Even a natural stop cannot prove that the generated digits are correct.
        print("Matches the source?", text == "4821")


if __name__ == "__main__":
    demo_1()
    demo_2()
