"""Check the guided Sunday experiments and portable companion notebook."""

import json
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

WEEK = Path(__file__).resolve().parents[1]
DAY = WEEK / "day2"
SCRIPTS = sorted(DAY.glob("0[123]*/*.py"))


@pytest.mark.parametrize("script", [path for path in SCRIPTS
                                    if path.name not in {"app.py", "test_api.py"}],
                         ids=lambda path: path.parent.name + "-" + path.stem)
def test_offline_run(script, tmp_path):
    """Use an empty working directory to catch accidental relative file reads."""
    result = subprocess.run([sys.executable, str(script)], cwd=tmp_path,
                            capture_output=True, encoding="utf-8", timeout=45,
                            stdin=subprocess.DEVNULL)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip()
    if script.name == "05_mini_chain.py":
        assert "Same ticket? True" in result.stdout
        assert "0071 Needs review? False" in result.stdout
        assert "Direct path rejected" in result.stdout
        assert "parser also needs" in result.stdout
    if script.name == "live.py":
        assert "Replay" in result.stdout
        assert "4821 delivery" in result.stdout
    if script.name == "02_mini_evaluation.py":
        assert "7 of 10 (70%)" in result.stdout
        assert "case D" in result.stdout


def test_cosine():
    """Stretch the delay arrow without changing its direction."""
    cosine = runpy.run_path(str(DAY / "01_langchain/02_similarity.py"))["cosine"]
    assert cosine([1, 0], [3, 1]) == pytest.approx(3 / (10 ** 0.5))
    assert cosine([1, 0], [6, 2]) == pytest.approx(cosine([1, 0], [3, 1]))
    assert cosine([1, 0], [0, 2]) == 0
    with pytest.raises(ValueError):
        cosine([1, 0], [0, 0])


def test_provider_estimate():
    """Use Sunday's worked price assumptions and token counts."""
    estimate = runpy.run_path(str(DAY / "02_model_providers/03_mini_provider_choice.py"))
    assert estimate["estimate_dollars"](100, 50) == pytest.approx(0.0005)


def test_deadline():
    """Check the exact boundary and ensure a third attempt is never suggested."""
    retry = runpy.run_path(str(DAY / "03_llm_applications/01_deadline.py"))["can_retry"]
    assert retry(3, 3, 1)
    assert not retry(3, 4, 1)
    assert not retry(4, 0, 2)


def test_source_continuity():
    """Use the same five customer inputs on both days, including the unsafe request."""
    saturday = json.loads((WEEK / "day1/03_prompt_engineering/cases.json").read_text(encoding="utf-8"))
    sunday = json.loads((DAY / "04_supportiq_starter/fixtures.json").read_text(encoding="utf-8"))
    assert [case["message"] for case in saturday] == [case["message"] for case in sunday]
    assert len(sunday) == 5
    for case in sunday:
        assert set(case["reply"]) == {"order_id", "category", "refund_requested", "summary"}


def test_practice_notebook():
    """Keep student cells commented, syntactically valid and free of saved answers."""
    book = json.loads((WEEK / "Module_5_Day2_Lab.ipynb").read_text(encoding="utf-8"))
    for cell in book["cells"]:
        if cell["cell_type"] == "code":
            source = "".join(cell["source"])
            assert source.startswith("#")
            assert cell["execution_count"] is None
            assert not cell["outputs"]
            compile(source, "<Sunday>", "exec")
