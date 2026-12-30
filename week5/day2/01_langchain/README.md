# 1 · When should two messages count as similar?

Run [01_evidence.py](01_evidence.py) first. The digits of an order identifier must match exactly. Now try a different comparison. For “Food came late”, choose between “Delivery was delayed” and “Food tasted great” before running [02_similarity.py](02_similarity.py).

## Draw it by hand

A vector is an ordered list of numbers. Put delay on the horizontal axis and taste on the vertical axis. Use these invented scores for paper arithmetic. Start each arrow at (0, 0).

| Text | Delay | Taste | Length |
| --- | --- | --- | --- |
| Food came late | 1 | 0 | √(1 + 0) = 1 |
| Delivery was delayed | 3 | 1 | √(9 + 1) = √10 |
| Food tasted great | 0 | 2 | √(0 + 4) = 2 |

For the delay arrow, draw a triangle by moving 3 right and 1 up. Its diagonal is the arrow. Square the side lengths, add and take the square root. Read √10 as the positive number whose square is ten.

Multiply matching entries and add. This is the dot product. For the query and delay it is 1 × 3 + 0 × 1 = 3. Divide by both lengths multiplied together to measure direction, called cosine similarity.

- Delay gets 3 ÷ (1 × √10) ≈ 0.949.
- Praise gets (1 × 0 + 0 × 2) ÷ (1 × 2) = 0.

Sorting from highest score to lowest is a simple similarity search. The score measures direction, not truth. A zero-length arrow has no direction.

An embedding is a list of numbers produced by a model to represent an item. Real model dimensions rarely have simple names. Use the same model for all texts. Explore the [Week 2 vector playground](../../../playground/vectors/index.html). No embedding model is needed for the afternoon project.

**9:20 AM to 9:30 AM** · Change only (3, 1) to (6, 2). Predict the ranking before running. Verify 6 ÷ √40 and explain which quantities doubled.

## From a Python function to a chain

Two screens need the same rule. Instead of fixing each screen separately, put the check in one function. A service is code that performs a task for a caller.

1. [lesson.py](lesson.py) · Identify the request list, JSON text and Ticket object. A fixture is a saved input or output that makes an experiment repeatable.
2. [04_prompt_and_reply.py](04_prompt_and_reply.py) · A runnable is a component you can call with invoke. A template fills named slots. Our replay returns a message object with the saved text inside.
3. [05_mini_chain.py](05_mini_chain.py) · Each pipe hands a result to the next step. The parser reads the answer into a Ticket. Python then checks evidence and decides review. No step chooses a new action.

[Lab 7](lab7.md) · [Change providers](../02_model_providers/README.md)
