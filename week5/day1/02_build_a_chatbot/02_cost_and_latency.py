"""Week 5 · Which numbers belong in a model choice?

Run from the repository root
    python week5/day1/02_build_a_chatbot/02_cost_and_latency.py

Use the counts in the previous lesson, then substitute your own measurements.
These dollar rates are invented for arithmetic practice.
"""


def estimate_dollars(input_tokens, output_tokens):
    """Calculate input and output charges separately using fictional rates."""
    # The shop pays $1 per million input tokens and $4 per million output tokens.
    # Dividing by a million converts the quoted rates to prices for one token.
    input_cost = input_tokens * 1 / 1_000_000
    output_cost = output_tokens * 4 / 1_000_000
    return input_cost + output_cost


def demo_1():
    """Estimate a single bill and a month of identical requests."""
    cost = estimate_dollars(100, 25)
    print(f"One request costs ${cost:.4f}")
    print(f"1,000 requests cost ${1000 * cost:.2f}")

    # Apply the fictional prices to the actual counts from our local recording.
    # A local run uses electricity and hardware. This is a hypothetical hosted bill.
    print(f"25 input and 5 output tokens would cost ${estimate_dollars(25, 5):.6f}")


def demo_2():
    """Keep startup time separate from repeated waits on the same hardware."""
    # Latency is the wait from sending the request until the answer arrives.
    # These illustrative seconds are NOT measurements of your laptop.
    seconds = [4.8, 1.2, 1.4, 1.3]
    warm = seconds[1:]  # Skip the first request while the server warms up.
    print("Illustrative first request in seconds", seconds[0])
    print("Mean of later waits in seconds", round(sum(warm) / len(warm), 2))
    # A quick answer can still invent an order. Check quality and privacy too.


if __name__ == "__main__":
    demo_1()
    demo_2()
