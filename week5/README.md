# Week 5 · Generative AI and LLM Engineering

Start Saturday by running **Local Qwen3.5-4B** (`llama.cpp`) on your own laptop to inspect real tokens, next-token odds, and chat templates, then switch to **Gemini API** using the exact same Python OpenAI client. On Sunday, wrap your validated SupportIQ ticket checker in LangChain, FastAPI, Streamlit, and automated tests.

## Learning objectives

- Inspect real subword tokens, next-token probabilities, sampling settings, and `finish_reason` cutoffs.
- Call Local Qwen first and Gemini API second, comparing quality, latency, cost, and privacy.
- Prove LLM APIs are stateless and cannot see local files unless your code sends them.
- Design structured prompts with few-shot examples and delimiters, and score V1 vs V2 on safety and injection cases.
- Validate model output in 3 deterministic layers: JSON syntax, Pydantic schema, and source ID evidence.
- Compare messages by meaning, trace a LangChain pipeline, connect FastAPI to Streamlit, and test failures safely.

## Where This Learning Applies & What You Can Build

Draft customer tickets, extract meeting actions, and categorize feedback. A language model handles messy wording and flexible summaries. Plain Python rules handle exact ID checks, missing-field flags, and permissions. Staff alone approve refunds.

## Bigger Picture: AI Engineering & Microsoft Azure AI-103

In Microsoft Foundry, a catalog helps you choose a model, a deployment exposes it under a configured name, and an endpoint is the URL your code calls. It uses the exact same three settings (`MODEL_URL`, `MODEL_NAME`, `MODEL_KEY`) as Local Qwen and Gemini API. Never commit real keys to Git.

## Weekend flow

| Time | Saturday (4 chapters + 4 mini-apps) | Sunday plan |
| --- | --- | --- |
| 9:00 AM to 10:30 AM | Ch 1: Inside an LLM + Lab 1 | Compare meanings, then build a LangChain workflow |
| 10:30 AM to 10:45 AM | Break | Break |
| 10:45 AM to 12:00 PM | Ch 2: Local Qwen, Gemini & System Roles + Lab 2 | Compare providers and connect a form |
| 12:00 PM to 1:00 PM | Ch 2: Stateless Memory, Streaming & `tickets.csv` + Lab 3 | Break until 12:15 PM, then testing |
| 1:00 PM to 2:00 PM | Lunch and prayer | Lunch and prayer |
| 2:00 PM to 3:00 PM | Ch 3: SupportIQ Prompts & Templates + Lab 4 | TA sprint (2:00 PM to 4:30 PM) |
| 3:00 PM to 3:15 PM | Break | TA sprint continues |
| 3:15 PM to 4:00 PM | Ch 3: Injection, Privacy & V1 vs V2 Eval + Lab 5 | TA sprint continues |
| 4:00 PM to 5:00 PM | Ch 4: 3-Layer Ticket Validation + Lab 6 + Exit | Demos, transfer exercise, Module 6 bridge |

## Directory map

[Saturday](day1/README.md) · [Day 1 slides](https://zafarali110.github.io/ned-ai-bootcamp-slides/module-05-day-1/) · [Day 1 notebook](Module_5_Day1_Lab.ipynb)

1. [Ch 1 · LLM Inference](day1/01_llm_inference/README.md) · `streamlit run week5/day1/01_llm_inference/app.py`
2. [Ch 2 · APIs, Memory & Files](day1/02_build_a_chatbot/README.md) · `streamlit run week5/day1/02_build_a_chatbot/app.py`
3. [Ch 3 · Prompts & Safety](day1/03_prompt_engineering/README.md) · `streamlit run week5/day1/03_prompt_engineering/app.py`
4. [Ch 4 · Structured Outputs](day1/04_structured_outputs/README.md) · `streamlit run week5/day1/04_structured_outputs/app.py`

[Sunday](day2/README.md) · [Day 2 slides](https://zafarali110.github.io/ned-ai-bootcamp-slides/module-05-day-2/) · [Day 2 notebook](Module_5_Day2_Lab.ipynb)

1. [Meaning and chains](day2/01_langchain/README.md) · Which checks belong in Python?
2. [Providers](day2/02_model_providers/README.md) · Can we change the model without changing the rules?
3. [LLM applications](day2/03_llm_applications/README.md) · What happens when the clerk submits the form?
4. [SupportIQ starter](day2/04_supportiq_starter/README.md) · Build and demonstrate a checked assistant.

See [LIVE.md](LIVE.md) for Local Qwen (`llama.cpp`) first and Gemini API second. See the [slide source](https://github.com/ZafarAli110/ned-ai-bootcamp-slides/tree/main/decks/module-05) for both days.

## Setup

Run from the repository root. A virtual environment keeps this week's packages together.

### macOS and Linux

```bash
python3.12 -m venv week5/.venv
source week5/.venv/bin/activate
python -m pip install -r week5/requirements.txt
```

### Windows PowerShell

```powershell
py -3.12 -m venv week5/.venv
.\week5\.venv\Scripts\Activate.ps1
python -m pip install -r week5/requirements.txt
```

## Quick Start: Terminal 1 (Local Qwen) -> Terminal 2 (Apps & Scripts)

Chapters 1 and 2 talk to a real local Qwen3.5-4B model on `http://127.0.0.1:8080`.

1. **Install `llama.cpp` once:** macOS `brew install llama.cpp` | Windows `winget install ggml.llamacpp` | [Download llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases)
2. **Terminal 1 (leave running):**

```bash
llama-server -hf unsloth/Qwen3.5-4B-GGUF:Q4_K_M --host 127.0.0.1 --port 8080 --alias qwen-local -c 4096 --jinja --chat-template-kwargs '{"enable_thinking":false}'
```

3. **Terminal 2 (run apps and scripts):**

```bash
# Interactive Streamlit mini-apps (one per Day 1 chapter)
streamlit run week5/day1/01_llm_inference/app.py
streamlit run week5/day1/02_build_a_chatbot/app.py
streamlit run week5/day1/03_prompt_engineering/app.py
streamlit run week5/day1/04_structured_outputs/app.py

# Day 1 scripts (Local Qwen default; add --gemini for Google)
python week5/day1/01_llm_inference/01_tokenize.py
python week5/day1/01_llm_inference/02_next_token_odds.py
python week5/day1/01_llm_inference/03_sampling_and_stopping.py
python week5/day1/02_build_a_chatbot/03_mini_chatbot.py
python week5/day1/03_prompt_engineering/02_compare_v1_v2.py
python week5/day1/04_structured_outputs/01_validate_ticket.py

# Day 2 scripts & full offline pytest check
python week5/day2/01_langchain/02_similarity.py
python week5/day2/01_langchain/05_mini_chain.py
python week5/day2/02_model_providers/live.py
python week5/day2/03_llm_applications/01_deadline.py
python -m pytest -q week5
```

Every Day 1 app and script works offline by default if Local Qwen or Gemini API is unavailable. Follow [LIVE.md](LIVE.md) to connect live models.
