"""Run python -m pytest -q from the starter folder. No live calls in tests."""

import pytest

# pytest supplies the offline client defined in conftest.py.
MESSAGE = "Order #0071 came 45 minutes late. I do not want a refund."


def test_form_reaches_service(client):
    """Confirm that the practice message can make a round trip."""
    response = client.post("/analyze", json={"message": MESSAGE})
    assert response.status_code == 200
    assert "preview" in response.json()  # TODO Replace this with the five-field check.
    # TODO Check the exact ID, category, review decision and refund request.


@pytest.mark.skip(reason="Remove this decorator when the input rule is ready.")
def test_blank(client):
    """Reject empty input before any call to the provider."""
    response = client.post("/analyze", json={"message": "   "})
    assert response.status_code == 422
    # TODO Count provider calls with a mock, as in Lab 10.


# TODO Add tests for a mixed complaint, a missing number, an unsafe instruction,
# a broken reply and a provider outage. Use at least five representative tests.
