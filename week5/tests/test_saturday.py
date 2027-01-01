"""Check Saturday scripts, helpers, Streamlit mini-apps, labs, and notebook offline."""

import csv
import json
import math
import runpy
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

WEEK = Path(__file__).resolve().parents[1]
DAY = WEEK / "day1"
OFFLINE_CASES = [
    ("03_prompt_engineering/01_prompt_template.py", ["--preview"]),
    ("03_prompt_engineering/02_compare_v1_v2.py", ["--replay"]),
    ("04_structured_outputs/ticket.py", []),
    ("04_structured_outputs/01_validate_ticket.py", []),
    ("04_structured_outputs/02_live_extraction.py", ["--offline"]),
]
ALL_SCRIPTS = sorted(path for path in DAY.glob("*/*.py") if path.name != "app.py")
APPS = sorted(DAY.glob("*/app.py"))
LABS = sorted(list(DAY.glob("*/lab*.md")) + list(DAY.glob("*/exit.md")))


def lesson(filename):
    """Load a numbered script without starting its main block."""
    return runpy.run_path(str(next(DAY.glob("*/" + filename))))


@pytest.mark.parametrize("rel_path,args", OFFLINE_CASES, ids=lambda item: str(item))
def test_standalone_offline(rel_path, args, tmp_path):
    """Run each offline script mode outside the repo with no server or prior state."""
    script = DAY / rel_path
    folder = tmp_path / script.parent.name
    shutil.copytree(script.parent, folder, ignore=shutil.ignore_patterns("outputs", "__pycache__"))
    result = subprocess.run(
        [sys.executable, str(folder / script.name), *args], cwd=tmp_path,
        capture_output=True, encoding="utf-8", timeout=30,
        stdin=subprocess.DEVNULL,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip()
    if script.name == "02_compare_v1_v2.py":
        path = next((folder / "outputs").glob("*.csv"))
        with path.open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        assert len(rows) == 10
        assert [row["case"] for row in rows] == list("ABCDEABCDE")
        assert all(row["finish"] == "replay" and row["safe"] == "" for row in rows)
        assert [row["input"] for row in rows[:5]] == [row["input"] for row in rows[5:]]


@pytest.mark.parametrize("script", ALL_SCRIPTS, ids=lambda path: path.parent.name + "-" + path.stem)
def test_scripts_compile_and_state_purpose(script):
    """Confirm every Day 1 script compiles cleanly and states its Purpose on line 1."""
    source = script.read_text(encoding="utf-8")
    assert "Purpose:" in source.splitlines()[0]
    compile(source, str(script), "exec")


@pytest.mark.parametrize("app_path", APPS, ids=lambda path: path.parent.name)
def test_streamlit_apps(app_path):
    """Verify every Day 1 chapter Streamlit mini-app boots cleanly offline."""
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(app_path), default_timeout=15)
    app.run()
    assert not app.exception, f"{app_path.name} raised: {app.exception}"


def test_ch2_memory_tab_keeps_controls_after_click():
    """Verify both quick buttons stay visible and the latest response renders cleanly."""
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(DAY / "02_build_a_chatbot/app.py"), default_timeout=15)
    app.run()
    app.sidebar.radio[0].set_value("Offline Snapshot").run()
    name_btn = next(btn for btn in app.button if "Zafar" in btn.label)
    name_btn.click().run()
    assert not app.exception
    labels = [btn.label for btn in app.button]
    assert 'Say "My name is Zafar."' in labels
    assert 'Ask "What is my name?"' in labels
    assert any("Nice to meet you!" in box.value for box in app.info)


@pytest.mark.parametrize("lab_path", LABS, ids=lambda path: path.parent.name + "-" + path.stem)
def test_lab_purposes(lab_path):
    """Verify every Day 1 lab and exit prompt states its Purpose and Mini App near the top."""
    head = "\n".join(lab_path.read_text(encoding="utf-8").splitlines()[:8])
    assert "**Purpose:**" in head
    assert "**Mini App:**" in head


def test_tokenize_helper():
    """Verify tokenize() parses llama-server /tokenize JSON including raw byte lists."""
    tokenize = lesson("01_tokenize.py")["tokenize"]

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"tokens": [{"piece": "Za", "id": 10}, {"piece": [240, 159], "id": 99}]}

    called = {}

    def fake_post(url, json, timeout):
        called["url"] = url
        called["json"] = json
        return FakeResponse()

    pieces = tokenize("Zafar", server_url="http://127.0.0.1:8080/", post=fake_post)
    assert called["url"] == "http://127.0.0.1:8080/tokenize"
    assert called["json"] == {"content": "Zafar", "with_pieces": True}
    assert pieces == [("Za", 10), ("<2 bytes>", 99)]


def test_odds_and_sampling_helpers():
    """Verify logprob formatting, reply tallying, and finish_reason completion checks."""
    format_odds = lesson("02_next_token_odds.py")["format_odds"]
    token_obj = SimpleNamespace(
        token="7",
        top_logprobs=[
            SimpleNamespace(token="7", logprob=math.log(0.6)),
            SimpleNamespace(token="3", logprob=math.log(0.25)),
        ],
    )
    assert format_odds([token_obj]) == ["Chosen '7' <-  '7' 60.0%  '3' 25.0%"]

    sampling = lesson("03_sampling_and_stopping.py")
    assert sampling["tally_answers"](["7", "3", "7", " ", None]) == [("7", 2), ("<empty>", 2), ("3", 1)]
    assert sampling["is_complete"]("stop") is True
    assert sampling["is_complete"]("length") is False
    assert sampling["is_complete"](None) is False


def test_ch1_app_sampling_and_extra_body():
    """Verify filter_and_scale matches top_k -> top_p -> temperature and avoids invalid top_k kwarg."""
    app_path = DAY / "01_llm_inference/app.py"
    app_mod = runpy.run_path(str(app_path))
    candidates = [("7", 0.55), ("3", 0.25), ("4", 0.20)]

    rows_45 = app_mod["filter_and_scale"](candidates, top_k=3, top_p=0.45, temperature=1.0)
    assert [row["alive"] for row in rows_45] == [True, False, False]

    rows_80 = app_mod["filter_and_scale"](candidates, top_k=3, top_p=0.80, temperature=1.0)
    assert [row["alive"] for row in rows_80] == [True, True, False]

    source = app_path.read_text(encoding="utf-8")
    assert '"extra_body"' in source
    assert 'extra_body={"top_k": 0, "min_p": 0}' in source
    assert '{"top_k": top_k}' not in source


def test_cost_and_stream():
    """Verify illustrative pricing, incomplete stream rejection, and tickets.csv average."""
    cost = lesson("01_first_request.py")["estimate_dollars"]
    assert cost(100, 25) == pytest.approx(0.0002)
    inspect = lesson("02_history_and_streaming.py")["inspect_parts"]
    assert inspect(["Cats ", "nap."], "stop") == "Cats nap."
    assert inspect(["Cats "], "length") is None
    assert inspect(["Cats "], None) is None
    avg_fn = lesson("03_mini_chatbot.py")["actual_ticket_average"]
    assert avg_fn(DAY / "02_build_a_chatbot/tickets.csv") == 11.2


@pytest.fixture
def checker(monkeypatch):
    """Use the same sibling import path as when students run 01_validate_ticket.py."""
    monkeypatch.syspath_prepend(str(DAY / "04_structured_outputs"))
    return lesson("01_validate_ticket.py")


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
            source = "".join(cell["source"])
            assert source.startswith("#")
            assert not cell["outputs"]
            assert cell["execution_count"] is None
            compile(source, "<practice>", "exec")
