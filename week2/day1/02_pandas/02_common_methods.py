"""
Week 2, Day 1 — Class 1: Pandas Common Methods (CSV, JSON, loc, Filter, Derive)
================================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/02_pandas/02_common_methods.py

WHAT IS PANDAS & WHY DO WE NEED IT?
- NumPy handles fast numbers, but real datasets have column names, text, dates,
  and mixed types (like an Excel sheet or SQL table).
- Pandas sits on top of NumPy and gives you labeled tables (DataFrames) and
  columns (Series) for loading, filtering, cleaning, and summarizing real data.

Further reading: https://pandas.pydata.org/docs/user_guide/10min.html
"""

from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    return pd.read_csv(DATA_DIR / "phones_raw.csv"), pd.read_json(DATA_DIR / "brands.json")


def demo_1_load_and_inspect() -> None:
    print("=== Demo 1: Load CSV & JSON, Inspect head(), info(), describe() ===")
    phones, brands = load_data()
    print(f"phones shape: {phones.shape[0]} rows x {phones.shape[1]} cols")
    print(phones.head(5).to_string(index=False))
    print("\nbrands.json (first 4 rows):")
    print(brands.head(4).to_string(index=False))
    print("\nphones.info():")
    phones.info()


def demo_2_loc_and_iloc() -> None:
    print("=== Demo 2: Selecting with loc (label) & iloc (position) ===")
    phones, _ = load_data()
    print("First row via iloc[0]:", phones.iloc[0]["model"], "|", phones.iloc[0]["price_pkr"])
    print("\nRows 0..2, selected columns via loc:")
    print(phones.loc[0:2, ["model", "brand", "price_pkr", "ram_gb"]].to_string(index=False))


def demo_3_filter_and_sort() -> None:
    print("=== Demo 3: Filtering & Sorting ===")
    phones, _ = load_data()
    mid_range = phones[(phones["price_pkr"] >= 50000) & (phones["price_pkr"] <= 150000)]
    mid_range = mid_range.sort_values(by="price_pkr", ascending=True)
    print(f"Mid-range phones (50k - 150k PKR): {len(mid_range)} found")
    print(mid_range[["model", "brand", "price_pkr", "ram_gb", "camera_mp"]].to_string(index=False))


def demo_4_derived_cols_and_quality() -> None:
    print("=== Demo 4: Derived Columns & Spotting Quality Bugs Early ===")
    phones, _ = load_data()
    df = phones.copy()
    df["price_usd"] = (df["price_pkr"] / 280.0).round(0).astype(int)
    df["pkr_per_gb_ram"] = (df["price_pkr"] / df["ram_gb"]).round(0).astype(int)
    print(df[["model", "price_pkr", "price_usd", "ram_gb", "pkr_per_gb_ram"]].head(6).to_string(index=False))
    # isna() = "is Not Available" -> returns True where a cell is missing (NaN/None).
    # .sum() counts how many True (missing) values exist in each column.
    print("\nMissing values (isna().sum()):\n", phones.isna().sum()[phones.isna().sum() > 0].to_string())
    print("Unique brand strings (spot whitespace!):", phones["brand"].unique().tolist())


def demo_5_merge_with_json() -> None:
    print("=== Demo 5: Merge CSV + JSON (pd.merge) ===")
    phones, brands = load_data()
    phones = phones.copy()
    # Notice Samsung Galaxy A15 gets NaN for country & warranty because its raw brand is " Samsung "!
    # Uncomment the line below to strip whitespace and watch the NaN turn into South Korea / True:
    # phones["brand"] = phones["brand"].str.strip()
    merged = pd.merge(phones, brands, on="brand", how="left")
    print(merged[["model", "brand", "country", "official_pta_warranty", "price_pkr"]].head(6).to_string(index=False))


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    demo_1_load_and_inspect()
    # demo_2_loc_and_iloc()
    # demo_3_filter_and_sort()
    # demo_4_derived_cols_and_quality()
    # demo_5_merge_with_json()


main()
