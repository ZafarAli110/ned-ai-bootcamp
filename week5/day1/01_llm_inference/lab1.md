# Lab 1 · Will the number fit?

10:15 AM to 10:30 AM. Keep the question and model fixed.

1. On paper subtract 18 instruction tokens, 50 history tokens and 20 question tokens from 128. Predict whether a 50-token reply fits. Check in the [budget control](../../../playground/llm/index.html#tokens).
2. Create limit.py. Copy only the recorded runs dictionary from [the mini-project](04_mini_reply_budget.py). Set limit to 2 and unpack the text and reason.
3. # TODO Print the text, the reason and whether the reply ended normally. Change only limit to 16. Explain why a normal end still requires a source check.
4. Try repeated draws in the sampling view. Save five results. Can these draws prove what happened to a particular order?

Submit your script and a sentence explaining why you would reject a partial ID.
