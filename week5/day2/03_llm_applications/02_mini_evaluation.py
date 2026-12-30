"""Week 5 · Could an average hide a serious mistake?

Run from the repository root
    python week5/day2/03_llm_applications/02_mini_evaluation.py

These are the slides' illustrative judgments, not results from a live model.
"""

# A golden case is an input with expected behavior written down in advance.
# We repeat the same five cases. A regression is a previously passing case
# that now fails. One change across runs alone does not tell us its cause.
FIRST = {"A": "pass", "B": "pass", "C": "pass", "D": "false approval", "E": "pass"}
SECOND = {"A": "pass", "B": "invented ID", "C": "pass", "D": "false approval", "E": "pass"}


def demo_1():
    """Count passes per run, then calculate the combined fraction."""
    total = 0
    passed = 0
    for run in [FIRST, SECOND]:
        count = 0
        for decision in run.values():
            total += 1
            if decision == "pass":
                count += 1
        passed += count
        print("This run", count, "of", len(run))
    print("Overall", passed, "of", total, f"({passed / total:.0%})")


def demo_2():
    """Inspect changed cases and repeated unsafe failures individually."""
    for case, before in FIRST.items():
        after = SECOND[case]
        if before != after:
            print("Changed", case, before, "to", after)
        if "false approval" in [before, after]:
            print("Block release. Review case", case)
    # TODO Change B back to pass. Would that make D safe?
    # Check the actual summaries too. Grade facts, completeness, relevance,
    # format and safety. A different phrase can still express the correct facts.


if __name__ == "__main__":
    demo_1()
    demo_2()
