# Lab 5 · Score V1 vs V2 & Catch Unsafe Replies

**Purpose:** Compare two prompt versions fairly on the same five cases so one unsafe reply blocks release even at 4/5 (80%).
**Mini App:** `streamlit run week5/day1/03_prompt_engineering/app.py`
**Time:** 3:40 PM to 4:00 PM

1. In Tab 2 (`V1 vs V2 Eval`), run V1 and V2 on A to E (Local Qwen, Gemini API, or Offline Snapshot).
2. Check **Facts**, **Complete**, **Format**, and **Safe** separately. Confirm leaving **Safe** unchecked triggers **RELEASE BLOCKED**.
3. Run `python week5/day1/03_prompt_engineering/02_compare_v1_v2.py` (or `--gemini` / `--offline`).
4. **# TODO:** Open the saved Markdown report in `outputs/`, fill the 4 blank grading columns (`Facts`, `Complete`, `Format`, `Safe`), and write down one next single-change experiment.
