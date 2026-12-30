# 4 · Which answers can Python use?

1. [JSON](01_json.py) turns text into a dictionary. Predict what changes if a closing brace is missing.
2. [Ticket rules](ticket.py) define a schema, the allowed fields and types. Run this file directly before importing its class. Compare "0071", "71" and the integer 71.
3. [Two paths](03_two_output_paths.py) compare parsing a string and requesting a Ticket directly. A supported schema can constrain the shape. It cannot check the facts.
4. [Mini ticket checker](04_mini_ticket_checker.py) accepts a completed result, tries one correction for a broken shape and stops on an ID mismatch. The second response is a simulation of a new request. Nothing gets paid or sent.

This exercise recognizes IDs written as # followed by digits. Staff handle unsupported formats, multiple orders and uncertain intent. Even a checked draft needs a factual summary review.

[Try a broken draft](../../../playground/llm/index.html#validation) · [Lab 6](lab6.md) · [Individual exit](exit.md)
