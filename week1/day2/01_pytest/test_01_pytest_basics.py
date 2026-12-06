"""Pytest 01 (START HERE): Basic pytest examples with detailed teaching comments.

How pytest works:
- pytest automatically finds any file named `test_*.py` (or `*_test.py`).
- Inside that file, pytest runs every function whose name starts with `test_`.
- A test PASSES if every `assert` is True and no unexpected exception is raised.
- A test FAILS if any `assert` is False or an unexpected exception crashes the function.

Run this file:
    pytest -v test_01_pytest_basics.py            # from inside 01_pytest/
    pytest -v 01_pytest/test_01_pytest_basics.py  # from inside week1/day2/

Note: `-v` stands for `--verbose` — it prints every test function name with
PASSED / FAILED on its own line instead of compact dots (`.....`).
"""

import pytest

# Because pytest_basics.py is colocated in this same `01_pytest/` folder and starts
# with a letter, we can import it directly with standard Python imports.
from pytest_basics import (
    add_numbers,
    divide_numbers,
    normalize_title,
    priority_weight,
)


# ---------------------------------------------------------------------------
# 1. NORMAL CASES (Happy Path)
# ---------------------------------------------------------------------------
def test_add_numbers_normal_case():
    # Arrange: set up inputs for the test
    a, b = 10, 5

    # Act: call the function we are testing
    result = add_numbers(a, b)

    # Assert: check that the actual output matches what we expect
    assert result == 15


def test_divide_numbers_returns_float():
    # Arrange & Act
    result = divide_numbers(10, 4)

    # Assert
    assert result == 2.5


# ---------------------------------------------------------------------------
# 2. EDGE CASES (Whitespace, case sensitivity, negative numbers, decimals)
# ---------------------------------------------------------------------------
def test_normalize_title_strips_whitespace_edge_case():
    # Arrange: valid title, but surrounded by accidental spaces/tabs/newlines
    raw = "   Build Task API \n "

    # Act
    result = normalize_title(raw)

    # Assert
    assert result == "Build Task API"



def test_priority_weight_is_case_insensitive():
    assert priority_weight("  HiGh ") == 3


# ---------------------------------------------------------------------------
# 3. INVALID INPUTS (Testing expected exceptions with `with pytest.raises`)
# ---------------------------------------------------------------------------
def test_normalize_title_rejects_blank_input():
    # WHY DO WE USE `with pytest.raises(...)` HERE?
    #
    # 1. If we called `normalize_title("   ")` directly without `with`, Python
    #    would raise ValueError, crash the test, and pytest would mark it FAILED.
    # 2. `with` starts a Python "context manager" (same `with` syntax you saw in
    #    Day 1 for `with open(...) as f:`). Here, `pytest.raises(ValueError)`
    #    temporarily watches the indented block and CATCHES a ValueError.
    # 3. Two ways this test can FAIL:
    #    - If `normalize_title("   ")` does NOT raise ValueError (bug: allowed blank title!)
    #    - If it raises ValueError, but the error message does NOT contain "empty"
    #      (`match="empty"` checks the exception message with regex/substring matching).
    #
    # TS / C# mental model:
    # - TypeScript (Vitest/Jest): expect(() => normalizeTitle("   ")).toThrow("empty")
    # - C# (xUnit):               Assert.Throws<ArgumentException>(() => NormalizeTitle("   "))
    with pytest.raises(ValueError, match="empty"):
        normalize_title("   ")


def test_divide_numbers_rejects_zero():
    # Same pattern: we EXPECT divide_numbers(10, 0) to raise ValueError with "zero" in the message.
    # You can also capture the exception object (`as exc_info`) if you want to inspect it further.
    with pytest.raises(ValueError, match="zero") as exc_info:
        divide_numbers(10, 0)

    # Optional extra check using the captured exception info:
    assert "Cannot divide by zero" in str(exc_info.value)


def test_priority_weight_rejects_unknown_label():
    with pytest.raises(ValueError, match="Unsupported priority"):
        priority_weight("urgent")


# ---------------------------------------------------------------------------
# 4. PARAMETRIZED TESTS (Test many input/output pairs without copy-pasting)
# ---------------------------------------------------------------------------
# @pytest.mark.parametrize runs this ONE test function 4 separate times,
# once for each tuple in the list. In `pytest -v`, you will see 4 individual test cases!
@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (0, 0, 0),          # zeros
        (-5, 5, 0),         # negative + positive
        (-3, -7, -10),      # two negatives
        (100, 250, 350),    # larger numbers
    ],
)
def test_add_numbers_many_cases(a, b, expected):
    assert add_numbers(a, b) == expected
