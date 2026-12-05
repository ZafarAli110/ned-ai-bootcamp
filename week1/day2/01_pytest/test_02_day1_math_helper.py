"""Pytest 02: Testing a real Day 1 script (`week1/day1/math_helper.py`).

This shows students how to write automated pytest tests for code they already wrote
yesterday on Day 1, without modifying the original Day 1 file.

Run:
    pytest -v test_02_day1_math_helper.py            # from inside 01_pytest/
    pytest -v 01_pytest/test_02_day1_math_helper.py  # from inside week1/day2/
"""

from pathlib import Path
import sys

import pytest

# Add `week1/day1/` to Python's module search path (`sys.path`) so we can import
# Saturday's `math_helper.py` cleanly from inside `week1/day2/test/`.
DAY1_DIR = Path(__file__).resolve().parents[2] / "day1"
if str(DAY1_DIR) not in sys.path:
    sys.path.insert(0, str(DAY1_DIR))

import math_helper  # noqa: E402


def test_day1_add_and_subtract():
    assert math_helper.add(10, 5) == 15
    assert math_helper.subtract(10, 5) == 5
    assert math_helper.subtract(5, 10) == -5


def test_day1_multiply_normal_and_zero_edge_case():
    assert math_helper.multiply(6, 7) == 42
    assert math_helper.multiply(99, 0) == 0


def test_day1_divide_normal_case():
    assert math_helper.divide(10, 5) == 2.0
    assert math_helper.divide(1, 3) == pytest.approx(0.333333, rel=1e-4)


def test_day1_divide_by_zero_raises_value_error():
    # `with pytest.raises(...)` catches the expected ValueError raised by Day 1's divide().
    # If divide(10, 0) did NOT raise ValueError, this test would FAIL.
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        math_helper.divide(10, 0)
