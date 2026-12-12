"""Pure Pandas data cleaning service for the Food Delivery Orders Cleaner app."""

import pandas as pd


def starter_clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Starter cleaning pipeline (leaves Lab 2 validation tasks for students to complete)."""
    # Track exact before/after row counts so we never lose data silently
    report = {"raw_rows": len(df)}
    clean = df.copy()

    # Step 1: Remove exact duplicate rows
    rows_before = len(clean)
    clean = clean.drop_duplicates()
    report["duplicates_removed"] = rows_before - len(clean)

    # Step 2: Clean category text ("  fast food " -> "Fast Food")
    trimmed_category = clean["category"].str.strip()
    clean["category"] = trimmed_category.str.title()

    # Step 3: Parse mixed date formats explicitly ("2026-11-05" and "06/11/2026")
    raw_dates = clean["order_date"]
    iso_dates = pd.to_datetime(raw_dates, format="%Y-%m-%d", errors="coerce")
    dmy_dates = pd.to_datetime(raw_dates, format="%d/%m/%Y", errors="coerce")
    clean["order_date"] = iso_dates.fillna(dmy_dates)

    # Step 4: Convert order totals to numbers (unparseable text like "N/A" becomes NaN)
    numeric_totals = pd.to_numeric(clean["order_total_pkr"], errors="coerce")
    clean["order_total_pkr"] = numeric_totals
    bad_numeric_count = int(numeric_totals.isna().sum())
    # Targeted drop: only remove rows missing required order_total_pkr (keeps unrated orders!)
    clean = clean.dropna(subset=["order_total_pkr"])
    report["non_numeric_totals_dropped"] = bad_numeric_count

    # Step 5: Strip outer whitespace on city (NOTE: does NOT map KHI/LHR/ISB yet — Lab 2 Task 1!)
    clean["city"] = clean["city"].str.strip()

    report["clean_rows"] = len(clean)
    return clean, report
