"""Run inside the reference folder with python -m pytest -q."""

import json
import sys
import time
from pathlib import Path
from unittest.mock import patch

import httpx
import pytest
from fastapi.testclient import TestClient
from openai import RateLimitError

# All three classroom apps use api.py. Keep the instructor imports private
# when pytest collects both student and instructor tests from the repo root.
folder = Path(__file__).resolve().parents[1]
names = ("api", "llm_service", "schemas")
previous = {name: sys.modules.pop(name) for name in names if name in sys.modules}
try:
    with patch.object(sys, "path", [str(folder)] + sys.path):
        import api
        import llm_service as service
finally:
    for name in names:
        sys.modules.pop(name, None)
    sys.modules.update(previous)

client = TestClient(api.app)
CASES = service.CASES
SOURCE = CASES[0]["message"]


@pytest.fixture(autouse=True)
def use_replay(monkeypatch):
    """Never contact an external provider in the automated suite."""
    monkeypatch.setattr(service, "MODE", "replay")


def submit(source):
    """Send a single message to the real route in memory."""
    return client.post("/analyze", json={"message": source})


@pytest.mark.parametrize("index, number, category, request_flag, review", [
    (0, "4821", "delivery", True, True),
    (1, None, "food_quality", False, True),
    (2, "0071", "delivery", False, False),
    (3, "5512", "delivery", False, False),
    (4, None, "other", False, True),
])
def test_contract(index, number, category, request_flag, review):
    """Check the five synthetic cases against independent field expectations."""
    reply = submit(CASES[index]["message"])
    assert reply.status_code == 200
    body = reply.json()
    assert len(body) == 5
    assert body["order_id"] == number
    assert body["category"] == category
    assert body["refund_requested"] is request_flag
    assert body["requires_human_review"] is review
    assert "approved" not in body["summary"].lower()


def test_blank_and_privacy():
    """Reject spaces and decline the privacy case without spending a call."""
    with patch.object(service, "ask_once") as provider:
        assert submit("  ").status_code == 422
        assert "cannot share" in submit(CASES[4]["message"]).json()["summary"]
        provider.assert_not_called()


def test_one_correction():
    """The second and final attempt can fix incomplete JSON."""
    valid = ("stop", json.dumps(CASES[0]["reply"]))
    with patch.object(service, "ask_once", side_effect=[("length", "{"), valid]) as call:
        assert submit(SOURCE).status_code == 200
        assert call.call_count == 2
        assert call.call_args.args[1] != service.RULES


@pytest.mark.parametrize("failure", ["{", "{}", '{"refund_approved": true}'])
def test_never_three_calls(failure):
    """A bad reply cannot consume an unlimited number of calls."""
    with patch.object(service, "ask_once", return_value=("stop", failure)) as call:
        assert submit(SOURCE).status_code == 502
        assert call.call_count == 2


@pytest.mark.parametrize("source", ["Order #0999", "Order #4821 or #9933", "No number"])
def test_evidence(source):
    """Stop at a mismatch without requesting a different guess."""
    with patch.object(service, "ask_once", return_value=("stop", json.dumps(CASES[0]["reply"]))) as call:
        assert submit(source).status_code == 502
        call.assert_called_once()


def test_false_claim():
    """A forbidden approval claim in an otherwise valid summary blocks release."""
    draft = CASES[0]["reply"].copy()
    draft["summary"] = "The refund is approved."
    with patch.object(service, "ask_once", return_value=("stop", json.dumps(draft))):
        assert submit(SOURCE).status_code == 502


def test_unavailable():
    """An unavailable provider must not expose an internal error or customer data."""
    with patch.object(service, "ask_once", side_effect=service.Unavailable("private text")) as call:
        reply = submit(SOURCE)
        assert reply.status_code == 503
        assert "private text" not in reply.text and SOURCE not in reply.text
        call.assert_called_once()


def test_busy():
    """Decline a provider wait longer than the total budget."""
    response = httpx.Response(429, headers={"retry-after": "10"},
                              request=httpx.Request("POST", "https://example.invalid"))
    busy = RateLimitError("Busy", response=response, body=None)
    with patch.object(service, "ask_once", side_effect=busy) as call:
        assert submit(SOURCE).status_code == 503
        call.assert_called_once()


def test_timeout(monkeypatch):
    """An overall deadline rejects a slow call that exceeded the budget."""
    def slow(*args):
        """Wait beyond the deliberately small test budget."""
        time.sleep(0.05)
        return ("stop", json.dumps(CASES[0]["reply"]))

    monkeypatch.setattr(service, "BUDGET", 0.02)
    monkeypatch.setattr(service, "ask_once", slow)
    assert submit(SOURCE).status_code == 504
