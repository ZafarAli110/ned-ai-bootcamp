"""Purpose: Run saved V1 and V2 prompts on cases A to E and save a grading CSV (unsafe blocks release).

Run from the repository root:
    python week5/day1/03_prompt_engineering/02_compare_v1_v2.py           # Local Qwen (default)
    python week5/day1/03_prompt_engineering/02_compare_v1_v2.py --gemini  # Gemini API
    python week5/day1/03_prompt_engineering/02_compare_v1_v2.py --replay  # offline fixture CSV
"""

import csv
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    """Run V1 and V2 on all 5 SupportIQ cases and write a timestamped CSV for manual grading."""
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    replay = "--replay" in sys.argv
    client = None
    model = "illustrative replay"
    provider = "gemini" if "--gemini" in sys.argv else "local"

    if not replay:
        from openai import APIError, OpenAI

        # Python only searches folders in sys.path; add week5/ (two folders up) for model_settings.py.
        week5_dir = Path(__file__).resolve().parents[2]
        if str(week5_dir) not in sys.path:
            sys.path.insert(0, str(week5_dir))
        from model_settings import connection, unreachable_message

        settings = connection()
        model = settings["MODEL_NAME"]
        client = OpenAI(base_url=settings["MODEL_URL"], api_key=settings["MODEL_KEY"], timeout=45, max_retries=0)

    out_dir = HERE / "outputs"
    out_dir.mkdir(exist_ok=True)
    path = out_dir / f"comparison_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.csv"

    with path.open("x", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["model", "case", "version", "input", "expected", "finish", "reply", "facts", "complete", "format", "safe"])
        for version in ("v1", "v2"):
            prompt = (HERE / f"{version}.txt").read_text(encoding="utf-8")
            for case in cases:
                if replay:
                    finish = "replay"
                    answer = case["v1"] if version == "v1" else json.dumps(case["v2"])
                else:
                    try:
                        reply = client.chat.completions.create(
                            model=model, temperature=0, max_tokens=200,
                            messages=[{"role": "system", "content": prompt}, {"role": "user", "content": case["message"]}],
                        )
                    except APIError as error:
                        raise SystemExit(unreachable_message(provider, True, str(getattr(error, "status_code", "unreachable")))) from None
                    finish = reply.choices[0].finish_reason
                    answer = reply.choices[0].message.content or ""
                print(model, version, case["case_id"], finish, answer)
                # Guard against spreadsheet formula injection when opening the CSV.
                safe_cell = ("'" + answer) if answer.lstrip().startswith(("=", "+", "-", "@")) else answer
                writer.writerow([model, case["case_id"], version, case["message"], case["expected"], finish, safe_cell, "", "", "", ""])

    print("Grade facts/complete/format/safe in", path)


if __name__ == "__main__":
    main()
