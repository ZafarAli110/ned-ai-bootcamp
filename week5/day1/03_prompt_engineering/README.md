# Chapter 3 · SupportIQ Prompts & Safety

Turn messy delivery complaints (cases A to E) into structured prompts with few-shot examples, delimiters, and scored V1 vs V2 tests.

```bash
streamlit run week5/day1/03_prompt_engineering/app.py
```

1. [01_prompt_template.py](01_prompt_template.py): `#0912` keyword trap + LangChain `ChatPromptTemplate` (add `--gemini` or `--preview`).
2. [02_compare_v1_v2.py](02_compare_v1_v2.py): Runs [v1.txt](v1.txt) and [v2.txt](v2.txt) on [cases.json](cases.json), prints a scoreboard, and writes a Markdown report (add `--gemini` or `--offline`).

[Lab 4](lab4.md) · [Lab 5](lab5.md) · [Next: Chapter 4](../04_structured_outputs/README.md)
