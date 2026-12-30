# Week 5 · Generative AI and LLM engineering

A customer writes “Order #4821 came 45 minutes late. My biryani was cold. I want my money back.” What can Python safely put in a support ticket? Start with [Saturday’s lesson map](day1/README.md).

## Learning objectives

- Follow Week 4’s next-token prediction through a complete reply. Explain a cutoff using token counts.
- Inspect the exact messages a program sends. Compare local and hosted inference by quality, wait, cost and privacy.
- Improve instructions using the same five complaints, keeping unsafe outcomes visible.
- Read JSON, validate its fields with Pydantic and check the evidence independently.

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

This code release covers Saturday. [Day 1 slides](https://zafarali110.github.io/ned-ai-bootcamp-slides/module-05-day-1/) and [slides source](https://github.com/ZafarAli110/ned-ai-bootcamp-slides/tree/main/decks/module-05) use the same examples.

1. [Inference](day1/01_llm_inference/README.md) · Why did Python receive only 48?
2. [Chatbot](day1/02_build_a_chatbot/README.md) · What survives the first turn?
3. [Prompts](day1/03_prompt_engineering/README.md) · Which version works better?
4. [Structured outputs](day1/04_structured_outputs/README.md) · Can a valid record still be wrong?

Also available as a [practice notebook](Module_5_Day1_Lab.ipynb) for JupyterLab or Colab and an [offline playground](../playground/llm/index.html). Open the HTML file locally in a browser.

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
python -m pytest -q week5/tests
```

Default scripts use local examples, even if keys exist. Follow [live setup](LIVE.md) for optional model calls. For local notebooks install JupyterLab in this environment and run `python -m jupyterlab`. Colab users can upload the notebook directly. All notebook data is embedded.
