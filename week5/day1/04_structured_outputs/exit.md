# Exit Challenge · Order #0042

**Purpose:** Independently validate a brand-new complaint from a blank file.
**Mini App:** `streamlit run week5/day1/04_structured_outputs/app.py`
**Time:** 4:45 PM to 5:00 PM

> **Order #0042 arrived cold. No refund please.**

1. Predict `order_id`, `category`, `refund_requested`, `summary`, and `requires_human_review`.
2. **# TODO:** From a blank file beside [ticket.py](ticket.py), validate a JSON reply, check the exact `#ID`, and compute `requires_human_review`.
3. Change `"0042"` to `"0043"` (schema passes) and verify `needs_review()` raises `ValueError`.
4. Overnight question: between `"Food came late."`, `"Delivery was delayed."`, and `"Food tasted great."`, which pair shares meaning?
