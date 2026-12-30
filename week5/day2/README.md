# Sunday · Can we trust this ticket?

[Week 5 setup](../README.md) · [Sunday slides](https://zafarali110.github.io/ned-ai-bootcamp-slides/module-05-day-2/) · [Practice notebook](../Module_5_Day2_Lab.ipynb)

Start with Saturday’s complaint. “Order #0071 came 45 minutes late. I do not want a refund.” A model returns the text "71" as the order number. Before running anything, decide which of these checks can catch the problem.

1. Can Python read the JSON?
2. Is the ID a string of digits?
3. Do those exact digits appear after # in the source?
4. Should a clerk see this as a checked record?

Run [the opening experiment](01_langchain/01_evidence.py). Keep the digits exact when comparing orders. What should happen when “Food came late” and “Delivery was delayed” have no words in common?

## Sunday timetable

| Time | Lesson | Protected activity |
| --- | --- | --- |
| 9:00 AM to 9:30 AM | [Class 3 · Meaning and evidence](01_langchain/README.md) | Stretch a vector · 10 min |
| 9:30 AM to 10:30 AM | Class 4 · Direct Python and LangChain | [Lab 7 · 20 min](01_langchain/lab7.md) |
| 10:30 AM to 10:45 AM | Break | |
| 10:45 AM to 11:30 AM | [Change providers](02_model_providers/README.md) | [Lab 8 · 15 min](02_model_providers/lab8.md) |
| 11:30 AM to 12:00 PM | [Connect FastAPI and Streamlit](03_llm_applications/README.md) | [Lab 9 · 20 min](03_llm_applications/lab9.md) |
| 12:00 PM to 12:15 PM | Break | |
| 12:15 PM to 1:00 PM | Failures, evaluation and team handoff | [Lab 10 · 15 min](03_llm_applications/lab10.md) |
| 1:00 PM to 2:00 PM | Lunch and prayer | |
| 2:00 PM to 4:30 PM | [Class 5 · SupportIQ](04_supportiq_starter/README.md) | TA project · 150 min |
| 4:30 PM to 5:00 PM | [Demos and a fresh problem](transfer.md) | 15 min demos, 10 min individual work, 5 min closing |

## Where are the slide examples?

Run from the repository root until the web lesson asks you to change folders. Reinstall [the updated requirements](../requirements.txt) in your Week 5 environment if you attended Saturday. No model server is needed for the default exercises.

| Slide download | Guided version |
| --- | --- |
| similarity.py | [02_similarity.py](01_langchain/02_similarity.py) adds the keyword comparison and arithmetic. |
| lesson.py | [Direct Python](01_langchain/lesson.py), [message types](01_langchain/04_prompt_and_reply.py) and [the chain](01_langchain/05_mini_chain.py) separate the steps. |
| live.py | [live.py](02_model_providers/live.py) runs a replay by default. Add `--live` for two real calls. |
| api.py, app.py, test_api.py | [Morning application](03_llm_applications/README.md) includes a local lesson.py so this folder runs independently. |

Use one set of files at a time. The slide downloads form their own folder. The afternoon starter is a different application. Stop the morning servers before starting it.
