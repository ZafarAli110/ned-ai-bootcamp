# Lab 3 · Broken memory -> fixed chatbot (+ context boundary)

12:30 PM to 1:00 PM. Goal: see with your own eyes why chatbot "memory" is just a Python list, and why LLMs cannot read files you did not send.

1. Run [03_conversation_history.py](03_conversation_history.py) (add `--gemini` if configured). Compare the output of `"No history"` vs. `"With history"` and notice how `prompt_tokens` grows.
2. Uncomment `practice()` in `03_conversation_history.py`. # TODO Append the assistant reply and follow-up `"What is my name?"`, then run again to inspect the full message list.
3. Run [05_mini_chatbot.py](05_mini_chatbot.py) with `--gemini`. Tell the bot your name, ask `"What is my name?"`, watch `prompt_tokens` rise on each turn, then type `/new` and ask `"What is my name?"` again.
4. Inspect `demo_1()` in `05_mini_chatbot.py`: why can a model not answer `"What is the average time per ticket in tickets.csv?"` from a filename alone? Compare against Python's exact `11.2 hours`.

Note down two rules for any LLM app you build: (1) when to clear conversation history, and (2) when to compute numbers in Python instead of asking the model.
