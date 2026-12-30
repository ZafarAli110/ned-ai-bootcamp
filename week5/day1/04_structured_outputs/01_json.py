"""Week 5 · How can Python find one field if the words move around?

Run from the repository root
    python week5/day1/04_structured_outputs/01_json.py

Ticket B says "My biryani was cold." Predict what order number we can record.
"""

import json

# A JSON reply arrives as text. Parentheses let us split it across short lines.
RAW = ('{"order_id": null, "category": "food_quality", '
       '"refund_requested": false, '
       '"summary": "Customer reports cold biryani."}')


def demo_1():
    """Turn JSON text into a dictionary and inspect the Python values."""
    print(type(RAW), RAW)
    # loads reads a string in JSON format. Python then knows where each field is.
    record = json.loads(RAW)
    print(type(record))
    print(record["order_id"])           # JSON null becomes Python None.
    print(record["refund_requested"])   # JSON false becomes Python False.
    print(record["category"])

    # dumps goes in the reverse direction. A sorted record still has the same keys.
    print(json.dumps(record, sort_keys=True))


def demo_2():
    """Distinguish broken syntax from a missing or misleading value."""
    truncated = RAW[:-1]  # Remove the final brace, like a cutoff during generation.
    try:
        json.loads(truncated)
    except json.JSONDecodeError as error:
        print("Incomplete JSON near character", error.pos)

    # All three strings below are valid JSON. Only the first represents a refusal
    # with a real boolean. The text "false" is nonempty, so bool("false") is True.
    for text in ['{"refund_requested": false}', '{"refund_requested": "false"}', '{}']:
        record = json.loads(text)
        if "refund_requested" in record:
            value = record["refund_requested"]
            print(repr(value), type(value), "as a condition", bool(value))
        else:
            print("No refund field. Do not guess.")


if __name__ == "__main__":
    demo_1()
    demo_2()
