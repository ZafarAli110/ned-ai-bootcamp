# Lab 2 · First Gemini call & system roles

11:25 AM to 11:45 AM. Run with `--gemini` (or omit the flag for offline replay). See [LIVE.md](../../LIVE.md) for key setup.

1. Run [01_first_request.py](01_first_request.py) offline first, then with `--gemini`. Inspect `finish_reason`, elapsed seconds, and input/output token counts.
2. Compare the three system roles on `"Should I store passwords in my database?"`: generic helper, 2-sentence security reviewer, and `YES` / `NO` only.
3. # TODO Write a small Python function `estimate_cost(in_tok, out_tok)` using fictional rates (`$1` per 1M input, `$4` per 1M output). Verify `100` input + `25` output equals `$0.0002`.
4. Record your observations below. Mark any replay lines clearly.

| System role | Reply snippet | Tokens (in / out) | Latency (s) |
| --- | --- | --- | --- |
| Generic helper | | | |
| Security reviewer | | | |
| Strict binary | | | |

Write two sentences on when you would pick Gemini (hosted API) vs. local Qwen (open weights on your laptop).
