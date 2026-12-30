"""Week 5 · Which program is listening?

Run from the repository root
    python week5/day2/02_model_providers/01_configuration.py

The slide example uses three processes. We can inspect addresses without
sending a request or printing a key.
"""

from urllib.parse import urlparse


def demo_1():
    """Separate the computer, the listening program and the operation."""
    addresses = [
        "http://127.0.0.1:8501",
        "http://127.0.0.1:8000/analyze",
        "http://127.0.0.1:8080/v1/chat/completions",
    ]
    for address in addresses:
        # urlparse separates an address into named parts. It makes no connection.
        parts = urlparse(address)
        print("Computer", parts.hostname, "| port", parts.port, "| path", parts.path)
    # The form sends a complaint to 8000. Only the service talks to 8080.


def demo_2():
    """Outline which settings change when another computer runs the model."""
    # Configuration means values we can change without rewriting shop policy.
    local = {"name": "qwen-local", "url": "http://127.0.0.1:8080/v1"}
    hosted = {"name": "class-deployment", "url": "https://example.invalid/v1"}
    for settings in [local, hosted]:
        print("Example only", settings["name"], settings["url"])
    # The hosted address is deliberately fictional. A deployment is a chosen
    # model made available under a name. Read its real address from the provider.
    # A credential proves access. Keep it out of source files and printouts.


if __name__ == "__main__":
    demo_1()
    demo_2()
