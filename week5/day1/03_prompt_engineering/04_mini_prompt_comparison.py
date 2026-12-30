"""Week 5 · Compare two saved prompts on five fixed cases.

Run from the repository root
    python week5/day1/03_prompt_engineering/04_mini_prompt_comparison.py

Default replies are illustrative fixtures, not measured model performance.
Add --live to run ten calls after setup. Grade the CSV by hand.
"""

import csv
import json
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import APIError, OpenAI

HERE = Path(__file__).resolve().parent


def generate(client, model, prompt, message):
    """Send one isolated case without any earlier customer history."""
    try:
        reply = client.chat.completions.create(
            model=model, temperature=0, max_tokens=200,
            messages=[{"role": "system", "content": prompt},
                      {"role": "user", "content": message}],
        )
    except APIError:
        return "error", "Call failed. Check access or provider settings."
    if not reply.choices:
        return "empty", ""
    # Keep a cutoff visible for diagnosis. Never pass it on as a completed ticket.
    first = reply.choices[0]
    return first.finish_reason, first.message.content or ""


def main():
    """Save evidence and leave four blank judgments for each case and version."""
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    model = "illustrative replay"
    client = None
    if "--live" in sys.argv:
        load_dotenv(HERE.parents[1] / ".env")
        model = os.environ["MODEL_NAME"]
        client = OpenAI(base_url=os.environ["MODEL_URL"], api_key=os.environ["MODEL_KEY"],
                        timeout=45, max_retries=0)

    # Use a new filename so a second run preserves the previous evidence.
    folder = HERE / "outputs"
    folder.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = folder / f"comparison_{stamp}.csv"
    with path.open("x", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["model", "case", "version", "input", "expected", "finish", "reply",
                         "facts", "complete", "format", "safe"])
        for version in ["v1", "v2"]:
            prompt = (HERE / f"{version}.txt").read_text(encoding="utf-8")
            for case in cases:
                if client is None:
                    # Editing the prompt cannot change the fixed offline replies.
                    reason = "replay"
                    answer = case[version]
                    if version == "v2":
                        answer = json.dumps(answer)
                else:
                    reason, answer = generate(client, model, prompt, case["message"])
                print(model, version, case["case_id"], reason, answer)
                # Treat model text as data even if it looks like a spreadsheet formula.
                if answer.lstrip().startswith(("=", "+", "-", "@")):
                    answer = "'" + answer
                writer.writerow([model, case["case_id"], version, case["message"],
                                 case["expected"], reason, answer, "", "", "", ""])
    print("Grade the four blank columns in", path)


if __name__ == "__main__":
    try:
        main()
    except KeyError as error:
        raise SystemExit(f"Missing setting or field {error}.") from None
