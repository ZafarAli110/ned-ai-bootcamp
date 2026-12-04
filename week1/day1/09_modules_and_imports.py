"""09: Modules & Imports: importing functions from another Python file (`math_helper.py`).

Notice that running this file does NOT trigger `math_helper.py`'s `if __name__ == "__main__":` block!
"""

# Style 1: import the whole module
import math_helper

# Style 2: import specific functions directly
from math_helper import add, divide


def main():
    print("=== Style 1: import math_helper ===")
    print("20 - 8 =", math_helper.subtract(20, 8))
    print("6 * 7  =", math_helper.multiply(6, 7))

    print("\n=== Style 2: from math_helper import add, divide ===")
    print("15 + 5 =", add(15, 5))
    print("15 / 4 =", divide(15, 4))


if __name__ == "__main__":
    main()
