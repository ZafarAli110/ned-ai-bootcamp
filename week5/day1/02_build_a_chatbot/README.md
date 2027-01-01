# Chapter 2 · APIs, Memory & File Boundary

LLM APIs are stateless: **messages in, text out**. Local Qwen is the default; add `--gemini` to switch to Google.

```bash
streamlit run week5/day1/02_build_a_chatbot/app.py
```

1. [01_first_request.py](01_first_request.py): First call (latency, tokens, cost) + 3 system roles.
2. [02_history_and_streaming.py](02_history_and_streaming.py): Stateless memory toggle + live streaming (`finish_reason`).
3. [03_mini_chatbot.py](03_mini_chatbot.py): `tickets.csv` file boundary + interactive `/new` and `/quit` chat.

[Lab 2](lab2.md) · [Lab 3](lab3.md) · [Next: Chapter 3](../03_prompt_engineering/README.md)
