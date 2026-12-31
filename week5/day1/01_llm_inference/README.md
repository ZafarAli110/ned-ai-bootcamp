# 1 · Generate text (Tokens, Sampling & Stopping)

Language models do not read whole words or roll fair dice. They split text into subword **tokens**, score every possible next token, and sample one token at a time until a stopping rule fires.

1. [Words to tokens](01_words_to_tokens.py). Real BPE subword splits (`unbelievable`, `ChatGPT!`, `100,000`, `def greet():`). Try the [token view](../../../playground/llm/index.html#tokens).
2. [Next token](02_next_token.py). Ask `"Pick a random number between 1 and 10."` Models overwhelmingly favor `"7"`. Try ticket draws in the [sampling playground](../../../playground/llm/index.html#sampling).
3. [Temperature and filters](03_temperature_and_filters.py). Compare 10 draws at `temperature=0` vs `1.5`, `top_k=2`, and `top_p=0.5`. Remember: temperature controls consistency, not truth.
4. [Reply budget & stopping](04_mini_reply_budget.py). Measure a 128-token context window and compare natural `"stop"`, `stop=["."]`, and `max_tokens=8` (`"length"`).

A confident, repeated answer can still be wrong (a hallucination) or outdated. Always inspect `finish_reason` and verify important facts.

[Lab 1](lab1.md) · [Next section](../02_build_a_chatbot/README.md)
