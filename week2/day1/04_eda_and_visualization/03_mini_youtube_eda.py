"""
Week 2, Day 1 — Class 3 Mini Application: YouTube Trending EDA Starter
===================================================================
Run: python week2/day1/04_eda_and_visualization/03_mini_youtube_eda.py

What this starter script does:
1. Prints a category engagement summary table.
2. Generates a DELIBERATELY MISLEADING bar chart (truncated y-axis + missing labels)
   so you can see how charts can distort differences.

In Lab 3 (lab3_youtube_eda.md), students:
- Fix the misleading bar chart (start y-axis at 0 + clear title/labels)
- Add 2 more chart types (Scatter plot + Line chart)
- Write 3 evidence-based findings supported by exact numbers
"""

from pathlib import Path
import matplotlib
# "Agg" saves charts directly to PNG files without opening desktop popup windows.
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "youtube_trending.csv"
OUTPUT_DIR = Path(__file__).parent / "outputs"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    videos_df = pd.read_csv(DATA_PATH)
    # Derived engagement metric: what percentage of viewers liked the video?
    videos_df["like_rate_pct"] = (videos_df["likes"] / videos_df["views"] * 100).round(2)

    print("=== YouTube Trending Summary by Category ===")
    # Group rows by category and compute 4 summary metrics per category in one pass.
    category_summary = (
        videos_df.groupby("category")
        .agg(
            videos=("video_id", "count"),
            avg_views=("views", "mean"),
            median_views=("views", "median"),
            avg_like_rate=("like_rate_pct", "mean"),
        )
        .sort_values("avg_views", ascending=False)
        .round(1)
    )
    print("\nCategory engagement summary:\n" + category_summary.to_string())

    # Starter chart WITH INTENTIONAL BAD PRACTICE:
    # Starting the y-axis at 120,000 instead of 0 exaggerates small differences between categories!
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(category_summary.index, category_summary["avg_views"], color="#3b82f6")

    truncated_y_min = 120_000                                    # <-- BAD: should start at 0!
    y_max = category_summary["avg_views"].max() * 1.05           # 5% headroom above tallest bar
    ax.set_ylim(truncated_y_min, y_max)
    # Missing title and axis labels (Lab 3 Task 1: add set_title, set_xlabel, set_ylabel, and start y at 0)!

    fig.tight_layout()
    misleading_chart_path = OUTPUT_DIR / "starter_misleading_bar.png"
    fig.savefig(misleading_chart_path, dpi=130)
    plt.close(fig)

    print(f"\nSaved starter (misleading) chart to: {misleading_chart_path}")
    print("Lab 3 Goal: Fix the truncated y-axis & labels, add 2 more chart types, and write 3 findings.")


main()
