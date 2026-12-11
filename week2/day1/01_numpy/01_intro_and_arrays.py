"""
Week 2, Day 1 — Class 1: What Is NumPy & Why Do We Need It?
============================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/01_numpy/01_intro_and_arrays.py

WHAT IS NUMPY?
- NumPy ("Numerical Python") is Python's core library for fast numeric arrays.
- Almost every AI/ML tool you will use (Pandas, scikit-learn, PyTorch,
  embeddings, image tensors) is built on top of NumPy arrays.

WHY DO WE NEED IT?
- A Python list can hold mixed objects scattered in memory, so math needs slow loops.
- A NumPy array stores numbers of ONE uniform type side-by-side in memory (C speed).

Further reading: https://numpy.org/doc/stable/user/quickstart.html
"""

import numpy as np


def demo_1_list_vs_array() -> None:
    print("=== Demo 1: Python List vs NumPy Array ===")
    # A normal Python list is a general-purpose container (can mix ints, strings, booleans).
    py_list = [10, 20, 30]
    mixed_py_list = [10, "hello", True]  # Python lists allow mixed types freely
    # np.array() converts a numeric list into a fast uniform array (numpy.ndarray).
    np_arr = np.array([10, 20, 30])

    print("Python list:      ", py_list,       "| type:", type(py_list))
    print("Mixed Python list:", mixed_py_list, "| type:", type(mixed_py_list))
    print("NumPy array:      ", np_arr,        "| type:", type(np_arr), "| element dtype:", np_arr.dtype)

    # Difference 1: Multiplying by 2
    # Python lists treat `* 2` as "repeat the list twice", NOT math!
    print("\nPython list * 2 (repeats items!):", py_list * 2)
    # NumPy arrays apply math to every single number automatically.
    print("NumPy array * 2 (real math!):   ", np_arr * 2)

    # Difference 2: Adding 5 to every item (Python list throws TypeError!)
    print("\nNumPy array + 5 (works!):       ", np_arr + 5)
    try:
        _ = py_list + 5  # Python does not know how to add an int to a list
    except TypeError as err:
        print("Python list + 5 -> ERROR:       ", err)

    # Difference 3: Mixed list inside NumPy (one stray string breaks NumPy math!)
    # NumPy does NOT crash on creation; it silently turns ALL numbers into strings (<U21).
    bad_np_arr = np.array([10, 20, "30"])
    print("\nMixed NumPy array:", bad_np_arr, "| dtype:", bad_np_arr.dtype)
    try:
        _ = bad_np_arr + 5  # Math now fails because every item became a string!
    except TypeError as err:
        print("Mixed NumPy + 5 -> ERROR:       ", err)

    # Uncomment either line below to see the full red traceback in your terminal:
    # print(py_list + 5)
    # print(bad_np_arr + 5)


def demo_2_shape_and_dtype() -> None:
    print("=== Demo 2: 1D Array — Shape, ndim & Dtype Widening Ladder ===")
    # shape = size along each axis; ndim = number of dimensions (1D=list, 2D=table, 3D=image)
    # dtype = ONE uniform type for every item. To avoid losing data, NumPy widens along:
    #   bool -> int -> float -> str
    np_prices = np.array([49999, 54999, 134999, 249999, 299999])
    print("np_prices:", np_prices)
    print("shape:", np_prices.shape, "| ndim:", np_prices.ndim, "| dtype:", np_prices.dtype)

    mixed_float = np.array([10, 20.5, 30])                     # Widens to float64 so .5 is not lost
    mixed_str = np.array([49999, 54999, "299999"])             # Silently turns ALL into strings!
    fixed_int = np.array([49999, 54999, "299999"], dtype=int)  # Explicit dtype converts safely
    print("int + float ->", mixed_float, "| dtype:", mixed_float.dtype)
    print("int + str   ->", mixed_str,   "| dtype:", mixed_str.dtype, "(math would fail!)")
    print("explicit int->", fixed_int,   "| dtype:", fixed_int.dtype)


def demo_3_2d_and_3d_tensors() -> None:
    print("=== Demo 3: 2D Matrix (Table) & 3D Tensor (RGB Image) ===")
    # WHAT IS A TENSOR?
    # "Tensor" is simply the AI/ML name for a multi-dimensional array of numbers:
    #   1D = vector (list) | 2D = matrix (table) | 3D+ = 3D/4D tensor (e.g., images in PyTorch)
    # 2D shape = (rows, columns) -> 3 phones x 3 specs [RAM, Storage, Battery]
    specs = np.array([
        [8,  256, 4000],
        [12, 256, 5000],
        [6,  128, 3349],
    ])
    print("2D table:\n", specs)
    print("2D shape (rows, cols):", specs.shape, "| ndim:", specs.ndim)

    # 3D shape = (height, width, channels) -> 2x2 pixel RGB color image (2*2*3 = 12 numbers)
    tiny_rgb = np.zeros((2, 2, 3), dtype=int)
    tiny_rgb[0, 0] = [255, 0, 0]  # Top-left pixel = pure Red
    tiny_rgb[0, 1] = [0, 255, 0]  # Top-right pixel = pure Green
    print("\n3D RGB shape:", tiny_rgb.shape, "| ndim:", tiny_rgb.ndim, "| total values:", tiny_rgb.size)
    print("Top-left pixel RGB:", tiny_rgb[0, 0])


def demo_4_indexing_and_masking() -> None:
    print("=== Demo 4: Indexing, Slicing & Boolean Filtering ===")
    np_prices = np.array([49999, 54999, 134999, 249999, 299999])
    specs = np.array([
        [8, 256, 4000], 
        [12, 256, 5000], 
        [6, 128, 3349]
    ])

    print("First price:", np_prices[0])
    print("Last two prices:", np_prices[-2:])
    print("Row 1, Col 2 (2nd phone battery):", specs[1, 2])
    print("All RAM values (col 0):", specs[:, 0])

    budget_mask = np_prices < 150000
    print("Boolean mask (< 150k PKR):", budget_mask)
    print("Filtered budget phones:   ", np_prices[budget_mask])


def main() -> None:
    # Uncomment ONE demo at a time so terminal output stays clear:
    demo_1_list_vs_array()
    # demo_2_shape_and_dtype()
    # demo_3_2d_and_3d_tensors()
    # demo_4_indexing_and_masking()


main()
