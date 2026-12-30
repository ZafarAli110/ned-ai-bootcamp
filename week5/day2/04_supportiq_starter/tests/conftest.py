"""Test setup provided for the class. Run the afternoon app in replay mode."""

import importlib
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(monkeypatch):
    """Load this project's API even when the morning lab ran in the same process."""
    monkeypatch.setenv("SUPPORTIQ_MODE", "replay")
    # Both classes have a file called api.py. Search the starter first and set
    # aside any earlier imports. pytest restores the original paths after the test.
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    for name in ["api", "llm_service", "schemas"]:
        monkeypatch.delitem(sys.modules, name, raising=False)
    api = importlib.import_module("api")
    with TestClient(api.app) as test_client:
        yield test_client
