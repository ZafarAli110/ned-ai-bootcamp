"""
Week 2, Day 1 — Class 3: Questions-First EDA & Descriptive Statistics
======================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/04_eda_and_visualization/01_eda_stats_basics.py
"""

from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "youtube_trending.csv"


def load_yt() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["like_rate_pct"] = (df["likes"] / df["views"] * 100).round(2)
    df["upload_slot"] = df["upload_hour"].apply(lambda h: "Evening (18-22)" if h >= 18 else "Daytime (9-15)")
    return df


def demo_1_descriptive_stats() -> None:
    print("=== Demo 1: Mean vs Median, Std, Min, Max ===")
    df = load_yt()
    stats = df[["views", "likes", "comments", "duration_min", "like_rate_pct"]].agg(
        ["mean", "median", "std", "min", "max"]
    )
    print(stats.round(1).to_string())


def demo_2_groupby_summary() -> None:
    print("=== Demo 2: groupby() — Views vs Engagement by Category ===")
    df = load_yt()
    by_cat = (
        df.groupby("category")
        .agg(videos=("video_id", "count"), median_views=("views", "median"), avg_like_rate=("like_rate_pct", "mean"))
        .sort_values(by="median_views", ascending=False)
        .round(1)
    )
    print(by_cat.to_string())


def demo_3_value_counts_and_crosstab() -> None:
    print("=== Demo 3: value_counts() & pd.crosstab() ===")
    df = load_yt()
    print("Videos per category:\n", df["category"].value_counts().to_string())
    print("\nCross-tab (Category vs Upload Slot):")
    print(pd.crosstab(df["category"], df["upload_slot"]).to_string())


def demo_4_correlation() -> None:
    print("=== Demo 4: Correlation (.corr()) — Correlation != Causation ===")
    df = load_yt()
    print(df[["views", "likes", "comments", "upload_hour", "duration_min"]].corr().round(2).to_string())
    print("\nCaution: High correlation (views vs likes = 0.93) does NOT prove causation.")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    demo_1_descriptive_stats()
    # demo_2_groupby_summary()
    # demo_3_value_counts_and_crosstab()
    # demo_4_correlation()


main()
