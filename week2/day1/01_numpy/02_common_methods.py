"""
Week 2, Day 1 — Class 1: Top NumPy Methods You Will Use Every Week
==================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/01_numpy/02_common_methods.py

Remember: in 2D shapes like (2, 3), the first number is ROWS and the second is COLUMNS.
Further reading: https://numpy.org/doc/stable/reference/routines.html
"""

import numpy as np


def demo_1_zeros_and_ones() -> None:
    print("=== Demo 1: np.zeros & np.ones ===")
    # (2, 3) = 2 rows x 3 columns = 6 elements total
    print("np.zeros((2, 3)):\n", np.zeros((2, 3)))
    print("np.ones((2, 3), dtype=int):\n", np.ones((2, 3), dtype=int))


def demo_2_arange_and_linspace() -> None:
    print("=== Demo 2: np.arange & np.linspace ===")
    print("np.arange(0, 10, 2): ", np.arange(0, 10, 2))   # stops before 10
    print("np.linspace(0, 1, 5):", np.linspace(0, 1, 5))  # 5 evenly spaced points, includes 1


def demo_3_reshape() -> None:
    print("=== Demo 3: arr.reshape(rows, cols) ===")
    flat = np.arange(6)        # [0, 1, 2, 3, 4, 5]
    grid = flat.reshape(2, 3)  # 2 rows x 3 columns
    print("1D flat:", flat)
    print("Reshaped to (2, 3):\n", grid)


def demo_4_stats_and_axis() -> None:
    print("=== Demo 4: mean, median, std & axis=0 vs axis=1 ===")
    # Rows = 3 students, Cols = [Quiz 1, Quiz 2, Lab 1]
    scores = np.array([
        [80, 90, 85],
        [70, 75, 80],
        [95, 92, 98],
    ])
    print("Overall mean:", round(float(scores.mean()), 1), "| median:", float(np.median(scores)), "| std:", round(float(scores.std()), 1))
    print("Per-assignment average (axis=0, down columns):", scores.mean(axis=0).round(1))
    print("Per-student average    (axis=1, across rows): ", scores.mean(axis=1).round(1))


def demo_5_argmax_and_where() -> None:
    print("=== Demo 5: np.argmax, np.argmin & np.where ===")
    prices = np.array([49999, 249999, 54999, 299999, 134999])
    max_idx = int(np.argmax(prices))
    min_idx = int(np.argmin(prices))
    print("prices:", prices)
    print(f"argmax -> index {max_idx} (PKR {prices[max_idx]:,})")
    print(f"argmin -> index {min_idx} (PKR {prices[min_idx]:,})")
    print("np.where (< 150k):", np.where(prices < 150000, "Budget", "Flagship"))


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    demo_1_zeros_and_ones()
    # demo_2_arange_and_linspace()
    # demo_3_reshape()
    # demo_4_stats_and_axis()
    # demo_5_argmax_and_where()


main()
