# Chapter 4 · 3-Layer Ticket Validation

Validate every model reply in three deterministic layers: **JSON syntax**, **strict Pydantic schema**, and **source `#ID` evidence + Python review flag**.

```bash
streamlit run week5/day1/04_structured_outputs/app.py
```

1. [ticket.py](ticket.py): Strict `Ticket` schema and `needs_review()` source check.
2. [01_validate_ticket.py](01_validate_ticket.py): Fault tests + 2-attempt retry cap (offline).
3. [02_live_extraction.py](02_live_extraction.py): `PydanticOutputParser` vs live `with_structured_output(Ticket)` (add `--gemini` or `--offline`).

[Lab 6](lab6.md) · [Exit Challenge](exit.md)
