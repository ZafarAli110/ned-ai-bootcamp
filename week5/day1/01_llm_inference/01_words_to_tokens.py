"""Week 5 · Where does Qwen cut a sentence?

Run from the repository root
    python week5/day1/01_llm_inference/01_words_to_tokens.py

Before running, mark the cuts you expect in "der se aya". Try demo_1 alone first.
This script replays observed Qwen3.5-4B pieces. It works without a model.
"""

# A model uses a vocabulary, a numbered collection of pieces called tokens.
# These pairs came from llama.cpp's /tokenize endpoint with with_pieces enabled.
# The spaces inside the quotes matter. We did not add any chat formatting.
PIECES = {
    "late": [("late", 4913)],
    "late!": [("late", 4913), ("!", 0)],
    "der se aya": [("der", 1071), (" se", 500), (" a", 264), ("ya", 7509)],
    "My order arrived late.": [
        ("My", 4888), (" order", 1906), (" arrived", 11136),
        (" late", 3200), (".", 13),
    ],
}


def demo_1():
    """Compare the number of space-separated words with the number of tokens."""
    for text, pieces in PIECES.items():
        # split() separates words at whitespace. The tokenizer has different rules.
        print(text, "| words", len(text.split()), "| tokens", len(pieces))


def demo_2():
    """Reconstruct the original sentence from its recorded pieces."""
    for source, pieces in PIECES.items():
        rebuilt = ""
        for piece, token_id in pieces:
            # repr keeps quotes visible so that we can spot a space before late.
            print(repr(piece), "has ID", token_id)
            rebuilt += piece
        print("Exactly the original?", rebuilt == source)

    # An ID is a lookup number. A larger ID does not mean a stronger prediction.
    # Find the two different IDs for "late" and " late". What changed?


if __name__ == "__main__":
    demo_1()
    demo_2()
