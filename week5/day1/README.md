# Saturday · From a complaint to a checked ticket

[Setup](../README.md) · [Live model option](../LIVE.md) · [Practice notebook](../Module_5_Day1_Lab.ipynb)

## 9:00 AM · Solve three rows by hand

A support clerk needs an order number, one category, whether the customer asked for a refund, and a short summary. Predict the fields before opening the scripts.

| Case | Customer message |
| --- | --- |
| A | Order #4821 came 45 minutes late. My biryani was cold. I want my money back. |
| B | My biryani was cold. |
| C | Order #0071 came 45 minutes late. I do not want a refund. |

Underline the evidence. Can you borrow A’s number for B? Does the word refund settle C? What tie do you need the shop to resolve in A?

<details><summary>After your prediction, check the shop policy</summary>

The fictional shop gives delays priority as delivery. Cold food alone is food_quality. Everything else is other. Preserve every digit after #. Use null if there is no number. Record an affirmative request only. Python flags requests and missing numbers for staff review. No model can approve a refund.

| Case | ID | Category | Requested | Review |
| --- | --- | --- | --- | --- |
| A | 4821 | delivery | Yes | Yes |
| B | Missing | food_quality | No | Yes |
| C | 0071 | delivery | No | No |

A classifier picks an allowed label. A generative model writes new content such as a summary. A correct label can coexist with a misleading summary.

</details>

## Follow the day

| Time | Topic | Independent work |
| --- | --- | --- |
| 9:30 AM to 10:30 AM | [Generate text](01_llm_inference/README.md) | [Lab 1 · 15 min](01_llm_inference/lab1.md) |
| 10:30 AM to 10:45 AM | Break | |
| 10:45 AM to 11:45 AM | [Model access](02_build_a_chatbot/README.md) | [Lab 2 · 20 min](02_build_a_chatbot/lab2.md) |
| 11:45 AM to 1:00 PM | Chat history and streaming | [Lab 3 · 30 min](02_build_a_chatbot/lab3.md) |
| 1:00 PM to 2:00 PM | Lunch and prayer | |
| 2:00 PM to 3:00 PM | [Write instructions](03_prompt_engineering/README.md) | [Lab 4 · 20 min](03_prompt_engineering/lab4.md) |
| 3:00 PM to 3:15 PM | Break | |
| 3:15 PM to 4:00 PM | Safety and comparison | [Lab 5 · 20 min](03_prompt_engineering/lab5.md) |
| 4:00 PM to 4:45 PM | [Check fields](04_structured_outputs/README.md) | [Lab 6 · 20 min](04_structured_outputs/lab6.md) |
| 4:45 PM to 5:00 PM | [Fresh order · 15 min](04_structured_outputs/exit.md) | Start with a blank file. |

Run from the repository root using the command at the top of each script. Read one demo, predict its output, then run it. To isolate a demo, comment out the other calls at the bottom. Save your own lab files outside generated outputs. Bring the comparison, one accepted ticket and one rejected example to Sunday.
