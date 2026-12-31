# Lab 1 · Tokens, sampling and stopping

10:15 AM to 10:30 AM. Runs completely offline with standard Python.

1. On paper subtract 18 instruction tokens, 50 history tokens and 20 question tokens from 128. Predict whether a 50-token reply fits, then check the [budget control](../../../playground/llm/index.html#tokens).
2. Run [01_words_to_tokens.py](01_words_to_tokens.py). Which input splits into the most tokens per word?
3. Run [03_temperature_and_filters.py](03_temperature_and_filters.py). Predict what happens to `"7"` when you change `temperature` from `1` to `0.5`, then verify against the output.
4. In [04_mini_reply_budget.py](04_mini_reply_budget.py), inspect all three stop results for `"Describe a cat in three sentences."`.
5. # TODO Add a fourth entry to `runs` simulating `max_tokens=3` and print a warning whenever `finish_reason != "stop"`.

Write one sentence explaining why `temperature=0` guarantees consistency, not correctness.
