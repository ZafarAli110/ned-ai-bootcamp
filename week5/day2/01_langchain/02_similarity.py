"""Week 5 Sunday · Which earlier message means the same thing?

Run from the repository root
    python week5/day2/01_langchain/02_similarity.py

Read "Food came late". Compare "Delivery was delayed" with "Food tasted great".
Which shares a word? Which shares the problem?
"""

import math

import numpy as np


def demo_1():
    """Count exact word matches, then compare the result with human judgment."""
    query_words = set("Food came late".lower().split())
    for text in ["Delivery was delayed", "Food tasted great"]:
        # A set keeps each word once. Intersection keeps words in both sets.
        words = set(text.lower().split())
        print(text, "shared words", query_words.intersection(words))


def demo_2():
    """Draw the right triangle and work out one score without NumPy."""
    # Invented coordinates, delay first and taste second. These are teaching
    # numbers. A real embedding model learns its own representation of the text.
    # The query points one step right. Its length is one.
    query_length = math.sqrt(1 * 1 + 0 * 0)
    delay_length = math.sqrt(3 * 3 + 1 * 1)
    # Multiply matching entries and add. This is the dot product.
    dot_product = 1 * 3 + 0 * 1
    # Divide by both lengths to remove the effect of stretching an arrow.
    similarity = dot_product / (query_length * delay_length)
    print("Delay length", delay_length)
    print("Cosine similarity", round(similarity, 3))


def cosine(query, candidate):
    """Measure the direction shared by two nonzero vectors."""
    # norm measures length. A zero vector has no direction to compare.
    lengths = np.linalg.norm(query) * np.linalg.norm(candidate)
    if lengths == 0:
        raise ValueError("Both arrows need a direction.")
    return np.dot(query, candidate) / lengths


def demo_3():
    """Rank both messages by similarity to the same query."""
    query = np.array([1, 0])
    examples = {"delay": [3, 1], "praise": [0, 2]}
    scores = {}
    for name, arrow in examples.items():
        scores[name] = cosine(query, arrow)
    # Sort names by the original unrounded scores, highest first.
    for name in sorted(scores, key=scores.get, reverse=True):
        print(name, round(scores[name], 3))
    # TODO Change only [3, 1] to [6, 2]. Predict both the length and the ranking.


if __name__ == "__main__":
    demo_1()
    demo_2()
    demo_3()
