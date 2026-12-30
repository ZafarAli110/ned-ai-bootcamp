# 1 · Generate text

Finish “My order arrived …” in three ways. Week 4’s transformer uses earlier pieces to predict the next one. A language model gives possible continuations different chances. An LLM is a large language model. Qwen’s 4B label means roughly four billion learned numbers, called parameters.

During pretraining, practice predicting text changes the weights. Instruction tuning changes them again using examples of following instructions. During inference the model uses those weights to answer. Reading a new question changes its input. No training step runs.

1. [Words to tokens](01_words_to_tokens.py). A tokenizer cuts text into pieces and looks up each ID. Find the space that changes 4913 to 3200. Prefill processes the initial tokens before the first answer token. Try the [token view](../../../playground/llm/index.html#tokens).
2. [Next token](02_next_token.py). Decoding adds one choice and predicts again. Sampling draws according to the chances. In the [playground](../../../playground/llm/index.html#sampling), try draws 60, 61 and 72.
3. [Temperature and filters](03_temperature_and_filters.py). At temperature 0.5 square the starting chances, then divide by their sum. Top-k keeps a count of choices. Top-p keeps enough choices to reach a share of the total.
4. [Reply budget](04_mini_reply_budget.py). The context window must fit instructions, chat history, the new question and the reply. A server can stop naturally, at requested stop text or at a length limit.

A confident claim can still be invented, a hallucination. A rule copied from an old policy may instead be stale. In either case ask for current evidence before acting.

[Lab 1](lab1.md) · [Next section](../02_build_a_chatbot/README.md)
