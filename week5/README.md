# Week 5 · Generative AI and LLM engineering

A customer writes “Order #4821 came 45 minutes late. My biryani was cold. I want my money back.” What can Python safely put in a support ticket? Start with [Saturday’s lesson map](day1/README.md).

## Learning objectives

- Follow Week 4’s next-token prediction through a complete reply. Explain a cutoff using token counts.
- Inspect the exact messages a program sends. Compare local and hosted inference by quality, wait, cost and privacy.
- Improve instructions using the same five complaints, keeping unsafe outcomes visible.
- Read JSON, validate its fields with Pydantic and check the evidence independently.
- Compare messages by meaning, trace a LangChain pipeline and connect FastAPI to a Streamlit form.
- Test the application's response to a bad reply, a busy service and a timeout.

## Where This Learning Applies & What You Can Build

Draft customer tickets, extract meeting tasks and categorize feedback. A language model can summarize varied wording. A fixed Python rule is enough to flag a missing number. Staff alone can decide whether to pay a refund.

## Bigger Picture: AI Engineering & Microsoft Azure AI-103

In Microsoft Foundry, a catalog helps you choose a model. A deployment makes a model available to applications. Its endpoint is the address your program contacts. Use an approved deployment, its supported authentication method and a synthetic message. Compare its answer with the local run and record the differences. Never paste keys into a chat, notebook or repository.

## Weekend flow

| Time | Saturday | Sunday plan |
| --- | --- | --- |
| 9:00 AM to 10:30 AM | Complaints, tokens and sampling | Compare meanings, then build a LangChain workflow |
| 10:30 AM to 10:45 AM | Break | Break |
| 10:45 AM to 12:00 PM | Model access and start of conversation practice | Compare providers and connect a form |
| 12:00 PM to 1:00 PM | Chat history and streaming | Break until 12:15 PM, then testing |
| 1:00 PM to 2:00 PM | Lunch and prayer | Lunch and prayer |
| 2:00 PM to 5:00 PM | Prompts and validation, break from 3:00 PM to 3:15 PM | TA sprint until 4:30 PM, then demos |

## Directory map

[Saturday](day1/README.md) · [Day 1 slides](https://zafarali110.github.io/ned-ai-bootcamp-slides/module-05-day-1/) · [Day 1 notebook](Module_5_Day1_Lab.ipynb)

1. [Inference](day1/01_llm_inference/README.md) · Why did Python receive only 48?
2. [Chatbot](day1/02_build_a_chatbot/README.md) · What survives the first turn?
3. [Prompts](day1/03_prompt_engineering/README.md) · Which version works better?
4. [Structured outputs](day1/04_structured_outputs/README.md) · Can a valid record still be wrong?

[Sunday](day2/README.md) · [Day 2 slides](https://zafarali110.github.io/ned-ai-bootcamp-slides/module-05-day-2/) · [Day 2 notebook](Module_5_Day2_Lab.ipynb)

1. [Meaning and chains](day2/01_langchain/README.md) · Which checks belong in Python?
2. [Providers](day2/02_model_providers/README.md) · Can we change the model without changing the rules?
3. [LLM applications](day2/03_llm_applications/README.md) · What happens when the clerk submits the form?
4. [SupportIQ starter](day2/04_supportiq_starter/README.md) · Build and demonstrate a checked assistant.

Open the [offline playground](../playground/llm/index.html) in a browser. See the [slide source](https://github.com/ZafarAli110/ned-ai-bootcamp-slides/tree/main/decks/module-05) for both days.

## Setup

Run from the repository root. The first section needs only Python. Install the remaining packages once. A virtual environment keeps the packages for this week together.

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

## Quick run commands

```bash
python week5/day1/01_llm_inference/01_words_to_tokens.py
python week5/day1/02_build_a_chatbot/05_mini_chatbot.py
python week5/day1/03_prompt_engineering/04_mini_prompt_comparison.py
python week5/day1/04_structured_outputs/04_mini_ticket_checker.py
python week5/day2/01_langchain/02_similarity.py
python week5/day2/01_langchain/05_mini_chain.py
python week5/day2/02_model_providers/live.py
python week5/day2/03_llm_applications/01_deadline.py
python -m pytest -q week5
```

Default lessons use local examples. Follow [live setup](LIVE.md) for optional model calls. The starter has its own settings and one intentionally pending test. For local notebooks install JupyterLab in this environment and run `python -m jupyterlab`. Colab users can upload either notebook directly. All notebook data is embedded.
