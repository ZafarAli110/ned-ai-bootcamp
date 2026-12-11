"""
Week 2, Day 1 — Class 2: Data Cleaning Basics with Pandas
==========================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/03_data_cleaning/01_cleaning_basics.py

Further reading: https://pandas.pydata.org/docs/user_guide/missing_data.html
"""

import pandas as pd


def make_raw_df() -> pd.DataFrame:
    return pd.DataFrame([
        {"order_id": "ORD-1", "city": " karachi ", "date": "2026-11-05", "total": "1450", "rating": 4.5},
        {"order_id": "ORD-1", "city": " karachi ", "date": "2026-11-05", "total": "1450", "rating": 4.5},  # dupe
        {"order_id": "ORD-2", "city": "KHI",       "date": "06/11/2026", "total": "2100", "rating": None}, # unrated
        {"order_id": "ORD-3", "city": "lhr",       "date": "2026-11-07", "total": "N/A",  "rating": 5.0},  # bad price
        {"order_id": "ORD-4", "city": "Islamabad ","date": "08/11/2026", "total": "1800", "rating": None},
    ])


def demo_1_profile_and_dedupe() -> None:
    print("=== Demo 1: Profile Raw Data & Remove Exact Duplicates ===")
    df = make_raw_df()
    print(df.to_string(index=False))
    # isna() = "is Not Available" -> True for missing/NaN cells; .sum() counts them per column.
    print("\nMissing counts (isna().sum()):\n", df.isna().sum().to_string())
    print("Exact duplicates found:", int(df.duplicated().sum()))
    deduped = df.drop_duplicates()
    print(f"Rows after drop_duplicates(): {len(df)} -> {len(deduped)}")


def demo_2_strings_and_types() -> None:
    print("=== Demo 2: String Cleanup, Numeric Coercion & Mixed Dates ===")
    df = make_raw_df().drop_duplicates().copy()
    city_map = {
        "karachi": "Karachi", "khi": "Karachi",
        "lahore": "Lahore",   "lhr": "Lahore",
        "islamabad": "Islamabad", "isb": "Islamabad",
    }
    df["city"] = df["city"].str.strip().str.lower().map(city_map)
    df["total"] = pd.to_numeric(df["total"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], format="mixed", dayfirst=True)
    print(df.to_string(index=False))


def demo_3_avoid_silent_data_loss() -> None:
    print("=== Demo 3: Avoid Silent Data Loss (Blind dropna vs Targeted) ===")
    df = make_raw_df().drop_duplicates().copy()
    df["total"] = pd.to_numeric(df["total"], errors="coerce")

    bad_drop = df.dropna()                     # Drops ORD-2 & ORD-4 just because rating is blank!
    good_drop = df.dropna(subset=["total"])    # Only drops rows missing required total!
    print(f"Blind df.dropna():                keeps {len(bad_drop)}/{len(df)} rows (LOST valid revenue!)")
    print(f"Targeted dropna(subset=['total']): keeps {len(good_drop)}/{len(df)} rows (safe)")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    demo_1_profile_and_dedupe()
    # demo_2_strings_and_types()
    # demo_3_avoid_silent_data_loss()


main()
