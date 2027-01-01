# Lab 6 · Break the 3-Layer Ticket Checker

**Purpose:** Verify which layer stops truncation, bad syntax, bad types, extra keys, and fake IDs, then lock the guard with `pytest`.
**Mini App:** `streamlit run week5/day1/04_structured_outputs/app.py`
**Time:** 4:25 PM to 4:45 PM

1. In the app (`Inject fault`), predict the failing layer for all 6 fault variants on Case A.
2. Switch to `Live model` and inspect a real Local Qwen or Gemini reply.
3. Run `ticket.py`, `01_validate_ticket.py`, and `02_live_extraction.py` (add `--gemini` or `--offline`).
4. **# TODO:** Write one `pytest` test beside `ticket.py` asserting `needs_review()` raises `ValueError` for a wrong order ID.
