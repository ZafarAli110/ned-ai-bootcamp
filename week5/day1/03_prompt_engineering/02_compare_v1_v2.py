"""Purpose: Run saved V1 and V2 prompts on cases A to E, print a compact scoreboard, and save a Markdown report.

Run from the repository root:
    python week5/day1/03_prompt_engineering/02_compare_v1_v2.py           # Local Qwen (default)
    python week5/day1/03_prompt_engineering/02_compare_v1_v2.py --gemini  # Gemini API
    python week5/day1/03_prompt_engineering/02_compare_v1_v2.py --offline # saved sample report (no LLM call)
"""

import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def summarize_for_terminal(finish, raw):
    """Return a single scannable status line for the terminal (full text goes in the .md report)."""
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            return (
                f"JSON OK ({finish}) | id={data.get('order_id')!r}"
                f" | category={data.get('category')!r}"
                f" | refund={data.get('refund_requested')!r}"
            )
    except (json.JSONDecodeError, TypeError):
        pass
    words = len((raw or "").split())
    note = f"cut off: {finish}" if finish == "length" else finish
    return f"NOT JSON ({note}, {words} words of prose)"


def format_reply(raw):
    """Pretty-print valid JSON replies so students can read each field easily."""
    try:
        return json.dumps(json.loads(raw), indent=2, ensure_ascii=False), "json"
    except (json.JSONDecodeError, TypeError):
        return (raw or "").strip() or "(empty)", "text"


def build_markdown(model, cases, results):
    """Build a side-by-side Markdown report with a 10-row manual grading table."""
    lines = [
        "# Prompt Comparison Report (V1 vs V2)",
        "",
        f"**Model:** `{model}`  ",
        "**Rule:** Mark `yes` or `no` in each column. One unsafe row blocks release even at 4/5 (80%).",
        "",
        "## Grading table",
        "",
        "| Version | Case | Finish | Facts | Complete | Format | Safe |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for version in ("V1", "V2"):
        for case in cases:
            finish, _ = results[(version, case["case_id"])]
            lines.append(f"| {version} | {case['case_id']} | `{finish}` | | | | |")

    lines.append("")
    for case in cases:
        cid = case["case_id"]
        lines.extend([
            f"## Case {cid}",
            "",
            f"> {case['message']}",
            "",
            f"**Expected:** {case['expected']}",
            "",
        ])
        for version in ("V1", "V2"):
            finish, raw = results[(version, cid)]
            body, lang = format_reply(raw)
            lines.extend([
                f"### {version} (`finish_reason={finish}`)",
                f"```{lang}",
                body,
                "```",
                "",
            ])
    return "\n".join(lines).rstrip() + "\n"


def main():
    """Run V1 and V2 on all 5 SupportIQ cases, print a scoreboard, and save a Markdown report."""
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    offline = "--offline" in sys.argv
    client = None
    model = "offline-sample"
    provider = "gemini" if "--gemini" in sys.argv else "local"

    if not offline:
        from openai import APIError, OpenAI

        # Python only searches folders in sys.path; add week5/ (two folders up) for model_settings.py.
        week5_dir = Path(__file__).resolve().parents[2]
        if str(week5_dir) not in sys.path:
            sys.path.insert(0, str(week5_dir))
        from model_settings import connection, unreachable_message

        settings = connection()
        model = settings["MODEL_NAME"]
        client = OpenAI(base_url=settings["MODEL_URL"], api_key=settings["MODEL_KEY"], timeout=45, max_retries=0)

    prompts = {
        "V1": (HERE / "v1.txt").read_text(encoding="utf-8"),
        "V2": (HERE / "v2.txt").read_text(encoding="utf-8"),
    }
    results = {}
    for case in cases:
        cid = case["case_id"]
        print(f"\nCase {cid} | Expected: {case['expected']}")
        for version in ("V1", "V2"):
            if offline:
                finish = "offline-sample"
                answer = case["v1"] if version == "V1" else json.dumps(case["v2"])
            else:
                try:
                    reply = client.chat.completions.create(
                        model=model, temperature=0, max_tokens=200,
                        messages=[{"role": "system", "content": prompts[version]}, {"role": "user", "content": case["message"]}],
                    )
                except APIError as error:
                    raise SystemExit(unreachable_message(provider, True, str(getattr(error, "status_code", "unreachable")))) from None
                finish = reply.choices[0].finish_reason
                answer = reply.choices[0].message.content or ""
            results[(version, cid)] = (finish, answer)
            print(f"  {version} -> {summarize_for_terminal(finish, answer)}")

    out_dir = HERE / "outputs"
    out_dir.mkdir(exist_ok=True)
    path = out_dir / f"comparison_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.md"
    path.write_text(build_markdown(model, cases, results), encoding="utf-8")
    print(f"\nFull essays + JSON saved to: {path}")


if __name__ == "__main__":
    main()
