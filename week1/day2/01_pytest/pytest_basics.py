"""Pytest 01 (START HERE): Plain Python functions to practice pytest and debugging.

Colocated inside `01_pytest/` right next to `test_01_pytest_basics.py`.

Run directly:
    python pytest_basics.py               # from inside 01_pytest/
    python 01_pytest/pytest_basics.py     # from inside week1/day2/

Run tests:
    pytest -v test_01_pytest_basics.py            # from inside 01_pytest/
    pytest -v 01_pytest/test_01_pytest_basics.py  # from inside week1/day2/
"""


def add_numbers(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return a + b


def divide_numbers(a: float, b: float) -> float:
    """Divide a by b, raising ValueError if b is zero."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def normalize_title(raw_title: str) -> str:
    """Strip outer whitespace from a task title and reject blank titles."""
    cleaned = raw_title.strip()
    if not cleaned:
        raise ValueError("Title cannot be empty")
    return cleaned


def priority_weight(priority: str) -> int:
    """Convert a priority label to a numeric sort weight (high=3, medium=2, low=1)."""
    weights = {"low": 1, "medium": 2, "high": 3}
    normalized = priority.strip().lower()
    if normalized not in weights:
        raise ValueError(f"Unsupported priority: {priority}")
    return weights[normalized]


if __name__ == "__main__":
    print("add_numbers(2, 3) ->", add_numbers(4, 2))
    # try:
    #  print("divide_numbers(10, 0) ->", divide_numbers(10, 0))
    # except ValueError as e:
    #     print("Caught an error:", e)
    print("normalize_title('  Fix login  ') ->", repr(normalize_title("  Fix login  ")))
    print("priority_weight('HIGH') ->", priority_weight("HIGH"))
