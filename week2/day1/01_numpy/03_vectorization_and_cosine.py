"""
Week 2, Day 1 — Class 1: Vectorization, Vector Basics & Cosine Similarity
=========================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/01_numpy/03_vectorization_and_cosine.py

Further reading:
- np.dot():         https://numpy.org/doc/stable/reference/generated/numpy.dot.html
- np.linalg.norm(): https://numpy.org/doc/stable/reference/generated/numpy.linalg.norm.html
"""

import time
import numpy as np


def demo_1_vectorized_math() -> None:
    print("=== Demo 1: Vectorized Math (Zero Loops) ===")
    prices_pkr = np.array([49999, 54999, 134999, 249999, 299999])
    print("Prices in USD:", np.round(prices_pkr / 280.0, 2))
    print("10% discount: ", np.round(prices_pkr * 0.90, 0))


def demo_2_loop_vs_numpy_benchmark() -> None:
    print("=== Demo 2: Python Loop vs NumPy Vectorized (100,000 items) ===")
    n = 100_000
    py_list = list(range(1, n + 1))
    np_arr = np.arange(1, n + 1, dtype=np.float64)

    t0 = time.perf_counter()
    py_result = [x * 1.15 + 500 for x in py_list]
    t_loop = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    np_result = np_arr * 1.15 + 500
    t_vec = (time.perf_counter() - t0) * 1000

    print(f"Python loop:      {t_loop:.2f} ms (first={py_result[0]:.1f})")
    print(f"NumPy vectorized: {t_vec:.2f} ms (first={np_result[0]:.1f})")
    print(f"Speedup:          ~{t_loop / max(t_vec, 0.001):.1f}x faster")


def demo_3_vector_basics_2d() -> None:
    print("=== Demo 3: Vector Basics Practical (2D [x, y] Arrows) ===")
    v = np.array([3.0, 4.0])   # x = 3, y = 4
    w = np.array([1.0, 2.0])   # x = 1, y = 2

    print("v + w =", v + w, "  ([3+1, 4+2] = [4, 6])")
    print("2 * v =", 2 * v, "  ([2*3, 2*4] = [6, 8])")

    length_v = np.linalg.norm(v)
    print(f"Length of [3, 4]: sqrt(3^2 + 4^2) = sqrt(25) = {length_v:.1f}")

    unit_v = v / length_v
    print(f"Unit vector of [3, 4]: {unit_v} (new length = {np.linalg.norm(unit_v):.1f})")

    dot_vw = np.dot(v, w)
    print(f"Dot product [3, 4] · [1, 2]: (3*1) + (4*2) = {dot_vw:.1f}")


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """
    Measure how similar two numeric vectors are on a 0.0 (different) to 1.0 (identical) scale.
    - np.dot(a, b): multiplies matching elements and sums them (overlap).
    - np.linalg.norm(a): computes length sqrt(a0^2 + a1^2 + ...).
    - Dividing removes raw size differences so we compare direction / proportions.
    """
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def demo_4_cosine_similarity() -> None:
    print("=== Demo 4: Cosine Similarity on Phone Vectors ===")
    # [ram_gb, battery_k, camera_score]
    phone_a = np.array([8.0, 5.0, 10.8])   # Redmi Note 13
    phone_b = np.array([8.0, 5.0, 10.8])   # Infinix Zero 30
    phone_c = np.array([4.0, 3.2, 1.2])    # iPhone 13

    print(f"Phone A vs Phone B similarity: {cosine_similarity(phone_a, phone_b) * 100:.1f}%")
    print(f"Phone A vs Phone C similarity: {cosine_similarity(phone_a, phone_c) * 100:.1f}%")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    demo_1_vectorized_math()
    # demo_2_loop_vs_numpy_benchmark()
    # demo_3_vector_basics_2d()
    # demo_4_cosine_similarity()


main()
