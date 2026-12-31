"""Week 5 · How does a tokenizer cut text into pieces?

Run from the repository root
    python week5/day1/01_llm_inference/01_words_to_tokens.py

Before running, guess how many tokens are in "unbelievable", "ChatGPT!" and "100,000".
These observed subword splits come from the bundled Week 4 BPE tokenizer (pythia-14m).
It runs offline with standard Python.
"""

# A tokenizer uses a numbered vocabulary of text pieces called tokens.
# Notice leading spaces inside quotes: " random" is a different token from "random".
PIECES = {
    "unbelievable": [("un", 328), ("belie", 21002), ("vable", 17254)],
    "ChatGPT!": [("Chat", 33731), ("G", 40), ("PT", 5736), ("!", 2)],
    "100,000": [("100", 2313), (",", 13), ("000", 933)],
    "def greet():": [("def", 1545), (" greet", 16524), ("():", 14850)],
    "Pick a random number.": [
        ("Pick", 36942), (" a", 247), (" random", 3632),
        (" number", 1180), (".", 15),
    ],
}


def demo_1():
    """Compare space-separated words with actual token counts."""
    for text, pieces in PIECES.items():
        print(f"{text:24} | words {len(text.split())} | tokens {len(pieces)}")


def demo_2():
    """Reconstruct each original string from its token pieces."""
    for source, pieces in PIECES.items():
        rebuilt = ""
        for piece, token_id in pieces:
            # repr keeps quotes and leading spaces visible.
            print(" ", repr(piece), "has ID", token_id)
            rebuilt += piece
        print("  Exact match?", rebuilt == source)

    # An ID is just a lookup number. A bigger ID does not mean a better word.


if __name__ == "__main__":
    demo_1()
    demo_2()
