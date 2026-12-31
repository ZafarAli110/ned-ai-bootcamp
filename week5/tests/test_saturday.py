"""Check the Saturday classroom examples without using a model or a credential."""

import csv
import json
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

WEEK = Path(__file__).resolve().parents[1]
DAY = WEEK / "day1"
SCRIPTS = sorted(DAY.glob("*/*.py"))


def lesson(filename):
    """Load a numbered script without starting its demonstrations."""
    return runpy.run_path(str(next(DAY.glob("*/" + filename))))


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda path: path.name)
def test_standalone(script, tmp_path):
    """Run each script outside the repository with no server or prior state."""
    folder = tmp_path / script.parent.name
    shutil.copytree(script.parent, folder, ignore=shutil.ignore_patterns("outputs", "__pycache__"))
    result = subprocess.run(
        [sys.executable, str(folder / script.name)], cwd=tmp_path,
        capture_output=True, encoding="utf-8", timeout=30,
        stdin=subprocess.DEVNULL,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip()
    if script.name == "04_mini_prompt_comparison.py":
        path = next((folder / "outputs").glob("*.csv"))
        with path.open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        assert len(rows) == 10
        assert [row["case"] for row in rows] == list("ABCDEABCDE")
        assert all(row["finish"] == "replay" and row["safe"] == "" for row in rows)
        assert [row["input"] for row in rows[:5]] == [row["input"] for row in rows[5:]]


def test_tokens():
    """Verify real BPE subword pieces reconstruct each example string."""
    pieces = lesson("01_words_to_tokens.py")["PIECES"]
    for source, tokens in pieces.items():
        assert "".join(piece for piece, token_id in tokens) == source
    assert pieces["ChatGPT!"][-1] == ("!", 2)


def test_sampling():
    """Verify all 100 draws and the temperature calculation for 7 / 3 / 4."""
    choose = lesson("02_next_token.py")["choose"]
    draws = [choose(number) for number in range(1, 101)]
    assert draws == ["7"] * 60 + ["3"] * 25 + ["4"] * 15
    adjust = lesson("03_temperature_and_filters.py")["adjust_temperature"]
    assert adjust(0.5)["7"] == pytest.approx(0.36 / 0.445)
    assert sum(adjust(2).values()) == pytest.approx(1)


def test_cost_and_stream():
    """Verify illustrative pricing, incomplete stream rejection, and tickets.csv average."""
    cost = lesson("02_cost_and_latency.py")["estimate_dollars"]
    assert cost(100, 25) == pytest.approx(0.0002)
    inspect = lesson("04_streaming.py")["inspect_parts"]
    assert inspect(["Cats ", "nap."], "stop") == "Cats nap."
    assert inspect(["Cats "], "length") is None
    assert inspect(["Cats "], None) is None
    avg_fn = lesson("05_mini_chatbot.py")["actual_ticket_average"]
    assert avg_fn(DAY / "02_build_a_chatbot/tickets.csv") == 11.2


@pytest.fixture
def checker(monkeypatch):
    """Use the same sibling import path as when students run the mini-project."""
    monkeypatch.syspath_prepend(str(DAY / "04_structured_outputs"))
    return lesson("04_mini_ticket_checker.py")


def test_shop_cases(checker):
    """Score the three Saturday records without using approval as an output."""
    cases = json.loads((DAY / "03_prompt_engineering/cases.json").read_text(encoding="utf-8"))
    for case, flag in zip(cases[:3], [True, True, False], strict=True):
        text = json.dumps(case["v2"])
        result = checker["inspect_replies"](case["message"], [("stop", text)])
        assert result["requires_human_review"] is flag
        assert result["order_id"] == case["v2"]["order_id"]
        assert "refund_approved" not in result


@pytest.mark.parametrize("change", [
    {"order_id": 71}, {"order_id": "X42"}, {"refund_requested": "false"},
    {"category": "angry"}, {"summary": "   "}, {"refund_approved": True},
])
def test_invalid_shape(checker, change):
    """Reject bad field types, empty summaries and extra actions."""
    record = json.loads(checker["GOOD"])
    record.update(change)
    with pytest.raises(ValidationError):
        checker["Ticket"].model_validate(record)


def test_evidence_and_budget(checker):
    """No third try, no guessed replacement ID and no partial response."""
    inspect = checker["inspect_replies"]
    good = ("stop", checker["GOOD"])
    broken = ("stop", checker["GOOD"][:-1])
    source = checker["SOURCE"]
    assert inspect(source, [("length", good[1])]) is None
    assert inspect(source, [broken, good])["requires_human_review"]
    assert inspect(source, [broken, broken, good]) is None
    wrong = ("stop", checker["GOOD"].replace("null", '"9999"'))
    assert inspect(source, [wrong, good]) is None
    assert inspect("Order #09999", [wrong]) is None
    assert inspect("Order #9999 or #1234", [wrong]) is None


def test_notebook():
    """Keep all classroom cells runnable and free of saved output."""
    notebook = json.loads((WEEK / "Module_5_Day1_Lab.ipynb").read_text(encoding="utf-8"))
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            assert not cell["outputs"]
            assert cell["execution_count"] is None
            compile("".join(cell["source"]), "<practice>", "exec")
