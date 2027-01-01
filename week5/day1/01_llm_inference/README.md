# Chapter 1 · Inside an LLM (Tokens, Odds, Sampling & Stopping)

Language models split text into subword **tokens**, score every possible next token, and pick one token at a time until a stopping rule fires. Every script here talks to a **real model** (Local Qwen by default; see [LIVE.md](../../LIVE.md)).

## Start Local Qwen first (Terminal 1)

Install `llama.cpp` once (macOS: `brew install llama.cpp` | Windows: `winget install ggml.llamacpp` | [Download llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases)), then start the server and leave this terminal running:

```bash
llama-server -hf unsloth/Qwen3.5-4B-GGUF:Q4_K_M --host 127.0.0.1 --port 8080 --alias qwen-local -c 4096 --jinja --chat-template-kwargs '{"enable_thinking":false}'
```

## Interactive mini-app (Terminal 2)

```bash
streamlit run week5/day1/01_llm_inference/app.py
```

Connects live to **Local Qwen** (`127.0.0.1:8080`) for real `/tokenize`, `logprobs`, and `/apply-template`, switches cleanly to **Gemini API**, and falls back to saved snapshots when offline.

## Real LLM scripts

1. [01_tokenize.py](01_tokenize.py): Calls Local Qwen `POST /tokenize` to print real subword pieces and token IDs.
2. [02_next_token_odds.py](02_next_token_odds.py): Calls Local Qwen with `logprobs=True` to print real candidate probabilities.
3. [03_sampling_and_stopping.py](03_sampling_and_stopping.py): Runs 10 tries (`temperature=0` vs `1.5`) and 3 stopping rules against Local Qwen (or add `--gemini`).

[Lab 1](lab1.md) · [Next: Chapter 2](../02_build_a_chatbot/README.md)
