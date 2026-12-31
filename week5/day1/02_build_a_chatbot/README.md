# 2 · APIs, system roles and stateless chat

An LLM API is a simple function: **messages in, text out**. It has no memory between calls and cannot see files on your laptop unless your Python program sends them.

Use **`--gemini`** as the primary live path in class (works in VS Code and Colab; see [LIVE.md](../../LIVE.md)). Omit the flag for instant offline replay. Local Qwen (`llama.cpp`, `--live`) is an optional trainer demo or run-at-home path.

1. [First request](01_first_request.py) · Inspect `content`, `finish_reason`, and `usage`. Compare three system roles on `"Should I store passwords in my database?"`.
2. [Cost and latency](02_cost_and_latency.py) · Estimate API cost per 1,000 calls and separate cold-start latency from warm requests. Complete [Lab 2](lab2.md).
3. [Conversation history](03_conversation_history.py) · Prove APIs are stateless: `"What is my name?"` fails alone, then succeeds when you resend `[user, assistant, user]`. Try the [history switch](../../../playground/llm/index.html#messages).
4. [Streaming](04_streaming.py) · Watch chunks arrive as `"Describe a cat in three sentences."` decodes, and reject truncated streams.
5. [Mini chatbot + tickets.csv](05_mini_chatbot.py) · See why a filename alone gives zero file access (exact Python average of [tickets.csv](tickets.csv): `11.2 hours`), then chat live with `/new` and `/quit`.

[Lab 3](lab3.md) · [Next section](../03_prompt_engineering/README.md)
