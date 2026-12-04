"""Helper module with basic math functions.

Run directly as main:
    python week1/day1/math_helper.py

Or import from another file (like 09_modules_and_imports.py):
    import math_helper
    from math_helper import add, multiply
"""


def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b


# Only runs when you execute `python math_helper.py` directly (__name__ == "__main__").
# Skipped automatically when another file imports this module (__name__ == "math_helper").
if __name__ == "__main__":
    print("Running math_helper.py directly:")
    print("10 + 5 =", add(10, 5))
    print("10 - 5 =", subtract(10, 5))
    print("10 * 5 =", multiply(10, 5))
    print("10 / 5 =", divide(10, 5))
