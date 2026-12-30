# 2 · Reach a model and build a conversation

The client asks a question. The server runs the model and returns a response. An API defines how they exchange those messages. The address of an operation is its endpoint. The Python SDK packages the work of sending requests and reading responses.

Open weights describe access to learned numbers under a license. Hosting describes where the program runs. An open-weight model can run locally or on a provider’s computer. Quantization stores many weights with fewer bits. Four bits allow 2 × 2 × 2 × 2 = 16 codes. A real model also stores other data.

1. [First request](01_first_request.py) · Find content, finish reason and usage inside the recorded response. Compare with a real request using [the live setup](../../LIVE.md).
2. [Cost and latency](02_cost_and_latency.py) · Compute a bill by hand. Compare a first wait with later waits. Complete [Lab 2](lab2.md).
3. [History](03_conversation_history.py) · The application supplies the system instruction. A user supplies a question. An assistant message stores the earlier reply. Inspect both outgoing lists with the [history switch](../../../playground/llm/index.html#messages).
4. [Streaming](04_streaming.py) · A chunk is a piece of the response received over the connection. Keep the finish reason even if it arrives after the last text.
5. [Mini chatbot](05_mini_chatbot.py) · Compare a short replay and optional live chat. Ask “What is in tickets.csv?” Then paste “ticket,team,hours” and “DMS-101,web,6” in the question. Which request supplied evidence of 6 hours?

[Lab 3](lab3.md) · [Next section](../03_prompt_engineering/README.md)
