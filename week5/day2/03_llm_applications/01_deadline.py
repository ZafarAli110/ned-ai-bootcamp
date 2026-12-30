"""Week 5 · How long can we wait before trying again?

Run from the repository root
    python week5/day2/03_llm_applications/01_deadline.py

All clocks are simulated. No calls are sent. Make a prediction before each run.
"""


def can_retry(elapsed, wait, attempts):
    """Allow one more attempt only if the required wait and call can both fit."""
    deadline = 8  # Seconds for the entire request, including any retry.
    minimum_call = 2  # Classroom assumption. Real models vary.
    remaining = deadline - elapsed
    print("Seconds available", remaining, "Seconds needed", wait + minimum_call)
    return attempts < 2 and wait + minimum_call <= remaining


def demo_1():
    """Compare provider wait instructions while keeping elapsed time fixed."""
    # After three seconds the provider says it has too many requests.
    # Its suggested wait is four seconds. We would finish at 3 + 4 + 2 = 9.
    print("Busy for four more seconds", can_retry(elapsed=3, wait=4, attempts=1))
    print("Busy for one more second", can_retry(elapsed=3, wait=1, attempts=1))
    # Backoff means waiting before a new attempt. With more retries we might
    # increase waits to 1, 2 and 4 seconds. Our policy allows only one retry.


def demo_2():
    """Count a JSON correction and a connection retry against the same limit."""
    # A model returns broken JSON twice. We have time, but both calls are gone.
    print("Another correction?", can_retry(elapsed=4, wait=0, attempts=2))
    # A wrong order number goes straight to review. A second guess cannot
    # establish the missing evidence. A blank form should never start a call.


if __name__ == "__main__":
    demo_1()
    demo_2()
