"""Lab 10 · From this folder run python -m pytest -q test_api.py."""

from unittest.mock import patch

from fastapi.testclient import TestClient

import api

# The test client sends a request inside Python. No open port is needed.
client = TestClient(api.app)


def test_order():
    """Preserve leading zeros and the customer's refusal."""
    reply = client.post("/analyze", json={"message": api.MESSAGE})
    # An assertion stops the test if the observed value differs from the expected one.
    assert reply.status_code == 200
    data = reply.json()
    assert data["order_id"] == "0071"
    assert data["refund_requested"] is False
    assert data["requires_human_review"] is False


def test_blank():
    """Reject spaces before spending a provider call."""
    # patch temporarily replaces the chain with an object that records calls.
    # When the block ends Python restores the original chain.
    with patch.object(api, "chain") as fake:
        reply = client.post("/analyze", json={"message": "   "})
        assert reply.status_code == 422
        fake.invoke.assert_not_called()
