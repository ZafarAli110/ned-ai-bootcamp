"""Purpose: Measure live temperature consistency (10 tries) and compare natural stop, stop text, and max_tokens truncation.

Run from the repository root:
    python week5/day1/01_llm_inference/03_sampling_and_stopping.py           # Local Qwen (default)
    python week5/day1/01_llm_inference/03_sampling_and_stopping.py --gemini  # Gemini API

Temperature controls consistency, not truth. Always check finish_reason before trusting a reply.
"""

import sys
from pathlib import Path

from openai import APIError, OpenAI

# Python only searches the current script's folder and installed packages for imports.
# Our shared model_settings.py file lives two folders up in week5/.
# __file__ is this script's path; .resolve() makes it absolute;
# .parents[0] is this chapter folder, .parents[1] is day1/, and .parents[2] is week5/.
WEEK5_DIR = Path(__file__).resolve().parents[2]
# sys.path is the list of folders Python checks when you write "import ...".
# Add week5/ once (avoiding duplicates on Streamlit reruns) so "from model_settings" works.
if str(WEEK5_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK5_DIR))

from model_settings import connection, unreachable_message  # noqa: E402

NUMBER_PROMPT = "Pick a random number between 1 and 10. Reply with the number only."
CAT_PROMPT = "Describe a cat in three sentences."


def tally_answers(answers):
    """Count repeated replies and return them sorted from most common to least common."""
    counts = {}
    for raw in answers:
        key = (raw or "").strip() or "<empty>"
        counts[key] = counts.get(key, 0) + 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def is_complete(finish_reason):
    """Return True only when the model stopped cleanly rather than hitting a cutoff."""
    return finish_reason == "stop"


def demo_sampling(client, model):
    """Ask the same question 10 times at temperature=0 vs temperature=1.5 and print tallies."""
    print(f"\n=== 10 tries on {model}: temperature=0 vs 1.5 ===")
    for label, temp in [("temperature=0", 0), ("temperature=1.5", 1.5)]:
        answers = []
        for _ in range(10):
            reply = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": NUMBER_PROMPT}],
                temperature=temp,
                max_tokens=3,
            )
            answers.append(reply.choices[0].message.content)
        summary = "  ".join(f"{tok} x{count}" for tok, count in tally_answers(answers))
        print(f"  {label:16} -> {summary}")


def demo_stopping(client, model):
    """Compare natural end, stop=['.'], and max_tokens=8 to inspect finish_reason."""
    print(f"\n=== Stopping rules on {model} ===")
    cases = [
        ("Default (natural end)", {"max_tokens": 120}),
        ('stop=["."]', {"max_tokens": 120, "stop": ["."]}),
        ("max_tokens=8", {"max_tokens": 8}),
        # TODO (Lab 1): Add a fourth entry ("max_tokens=3", {"max_tokens": 3}) and inspect finish_reason.
    ]
    for label, opts in cases:
        reply = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": CAT_PROMPT}],
            temperature=0,
            **opts,
        )
        first = reply.choices[0]
        status = "complete" if is_complete(first.finish_reason) else "TRUNCATED"
        print(f"\n  [{label}] finish_reason={first.finish_reason!r} ({status})")
        print(f"    {first.message.content!r}")


def main():
    """Connect to Local Qwen (default) or Gemini API (--gemini) and run both experiments."""
    settings = connection()
    client = OpenAI(
        base_url=settings["MODEL_URL"],
        api_key=settings["MODEL_KEY"],
        timeout=30,
        max_retries=0,
    )
    try:
        demo_sampling(client, settings["MODEL_NAME"])
        demo_stopping(client, settings["MODEL_NAME"])
    except APIError as error:
        status = getattr(error, "status_code", "unreachable")
        provider = "gemini" if "--gemini" in sys.argv else "local"
        raise SystemExit(
            unreachable_message(provider, supports_gemini=True, detail=str(status))
        ) from None


if __name__ == "__main__":
    main()
