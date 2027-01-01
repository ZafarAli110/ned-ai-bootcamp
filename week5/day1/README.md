# Saturday · From Local Qwen to a Checked Support Ticket

[Week 5 setup](../README.md) · [Live model setup (Local Qwen first)](../LIVE.md) · [Live Day 1 notebook](../Module_5_Day1_Lab.ipynb)

Saturday splits cleanly into two halves:
- **Morning (Chapters 1 & 2):** Understand how an LLM really works using **Local Qwen3.5-4B** (`llama.cpp`) first, then switch to **Gemini API** on the same Python client.
- **Afternoon (Chapters 3 & 4):** Turn messy **SupportIQ** delivery complaints into validated tickets guarded by plain Python rules.

Every chapter includes an interactive **Streamlit mini-app** (`app.py`) plus short CLI scripts and a purpose-led lab.

## Before you run anything (Terminal 1)

Chapters 1 and 2 run against **Local Qwen3.5-4B** by default. Start it once and leave Terminal 1 open:

- **Install `llama.cpp`:** macOS `brew install llama.cpp` | Windows `winget install ggml.llamacpp` | [Download llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases)
- **Start the server:**

```bash
llama-server -hf unsloth/Qwen3.5-4B-GGUF:Q4_K_M --host 127.0.0.1 --port 8080 --alias qwen-local -c 4096 --jinja --chat-template-kwargs '{"enable_thinking":false}'
```

Verify `http://127.0.0.1:8080/health` returns HTTP 200, then run your Streamlit apps and scripts in **Terminal 2**.

## Saturday timetable

| Time | Chapter | Mini-app | Protected lab |
| --- | --- | --- | --- |
| 9:00 AM to 10:30 AM | [01 · Inside an LLM](01_llm_inference/README.md) | `streamlit run week5/day1/01_llm_inference/app.py` | [Lab 1 · 15 min](01_llm_inference/lab1.md) |
| 10:30 AM to 10:45 AM | Break | | |
| 10:45 AM to 11:45 AM | [02 · APIs & System Roles](02_build_a_chatbot/README.md) | `streamlit run week5/day1/02_build_a_chatbot/app.py` | [Lab 2 · 20 min](02_build_a_chatbot/lab2.md) |
| 11:45 AM to 1:00 PM | 02 · Memory, Streaming & Files | Same Chapter 2 app | [Lab 3 · 30 min](02_build_a_chatbot/lab3.md) |
| 1:00 PM to 2:00 PM | Lunch and prayer | | |
| 2:00 PM to 3:00 PM | [03 · SupportIQ Prompts](03_prompt_engineering/README.md) | `streamlit run week5/day1/03_prompt_engineering/app.py` | [Lab 4 · 20 min](03_prompt_engineering/lab4.md) |
| 3:00 PM to 3:15 PM | Break | | |
| 3:15 PM to 4:00 PM | 03 · Injection & V1 vs V2 Eval | Same Chapter 3 app | [Lab 5 · 20 min](03_prompt_engineering/lab5.md) |
| 4:00 PM to 4:45 PM | [04 · 3-Layer Ticket Validation](04_structured_outputs/README.md) | `streamlit run week5/day1/04_structured_outputs/app.py` | [Lab 6 · 20 min](04_structured_outputs/lab6.md) |
| 4:45 PM to 5:00 PM | Independent Transfer | Chapter 4 app (Exit tab) | [Exit · 15 min](04_structured_outputs/exit.md) |

## Provider order

1. **Local Qwen (`--local`):** Best for Chapter 1 because `llama-server` exposes live `/tokenize`, real `logprobs`, and `/apply-template`.
2. **Gemini API (`--gemini`):** Great for comparing hosted speed, quality, cost, and privacy, and as the zero-download path on low-RAM laptops or Colab.
3. **Offline Snapshot (no flags):** Instant deterministic fallback if Wi-Fi or servers are down.

Bring your provider-choice note, V1 vs V2 grading sheet, one accepted ticket JSON, one rejected failure example, and your passing `pytest` test to Sunday.
