"""Choose one model destination (Local Qwen first, Gemini second). No request happens here."""

import os
import sys
from pathlib import Path

from dotenv import dotenv_values

LOCAL_SERVER_URL = "http://127.0.0.1:8080"
LOCAL_API_URL = "http://127.0.0.1:8080/v1"
LOCAL_MODEL = "qwen-local"
LOCAL_KEY = "local-only"
LLAMA_CPP_URL = "https://github.com/ggml-org/llama.cpp/releases"
LOCAL_START_COMMAND = (
    "llama-server -hf unsloth/Qwen3.5-4B-GGUF:Q4_K_M "
    "--host 127.0.0.1 --port 8080 --alias qwen-local "
    "-c 4096 --jinja --chat-template-kwargs '{\"enable_thinking\":false}'"
)

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
GEMINI_MODEL = "gemini-3.1-flash-lite"


def unreachable_message(provider="local", supports_gemini=True, detail=""):
    """Build a friendly copy-paste error message when Local Qwen or Gemini fails."""
    suffix = f" ({detail})" if detail else ""
    if provider == "gemini":
        return f"Gemini API request failed{suffix}. Check GEMINI_API_KEY and quota. Full setup: week5/LIVE.md"

    lines = [
        f"Local Qwen is not running at {LOCAL_SERVER_URL}{suffix}.",
        "Start it in Terminal 1 first:",
        f"  {LOCAL_START_COMMAND}",
        f"Install llama.cpp (macOS: brew install llama.cpp | Win: winget install ggml.llamacpp | Download: {LLAMA_CPP_URL})",
    ]
    if supports_gemini:
        lines.append("Or run with Gemini API instead: add --gemini")
    lines.append("Full setup: week5/LIVE.md")
    return "\n".join(lines)


def _read_env_file():
    """Read week5/.env privately without modifying the current terminal."""
    return dotenv_values(Path(__file__).with_name(".env"), interpolate=False)


def get_connection(provider="local"):
    """Return MODEL_URL, MODEL_NAME, and MODEL_KEY for 'local' or 'gemini'.

    Raises ValueError on missing credentials so Streamlit apps can show a friendly hint.
    """
    saved = _read_env_file()

    if provider == "gemini":
        key = os.environ.get("GEMINI_API_KEY", saved.get("GEMINI_API_KEY"))
        if not key or not key.strip():
            raise ValueError(
                "Missing GEMINI_API_KEY. Add it to week5/.env or Colab Secrets. See week5/LIVE.md."
            )
        return {
            "MODEL_URL": GEMINI_URL,
            "MODEL_NAME": GEMINI_MODEL,
            "MODEL_KEY": key.strip(),
            "PROVIDER": "gemini",
        }

    if provider in ("local", "live"):
        names = ["MODEL_URL", "MODEL_NAME", "MODEL_KEY"]
        # Honor a complete terminal override; otherwise read .env, falling back to local Qwen defaults.
        if any(name in os.environ for name in names):
            for name in names:
                if not os.environ.get(name):
                    raise ValueError(f"Missing {name}. Supply all three values or clear them.")
            return {name: os.environ[name] for name in names} | {"PROVIDER": "local"}

        return {
            "MODEL_URL": saved.get("MODEL_URL") or LOCAL_API_URL,
            "MODEL_NAME": saved.get("MODEL_NAME") or LOCAL_MODEL,
            "MODEL_KEY": saved.get("MODEL_KEY") or LOCAL_KEY,
            "PROVIDER": "local",
        }

    raise ValueError(f"Unknown provider {provider!r}. Choose 'local' or 'gemini'.")


def local_server_ready(base_url=LOCAL_SERVER_URL, timeout=1.5):
    """Return True if the local llama-server /health endpoint responds with HTTP 200."""
    try:
        import httpx

        response = httpx.get(f"{base_url.rstrip('/')}/health", timeout=timeout)
        return response.status_code == 200
    except Exception:
        return False


def connection():
    """CLI helper: choose --local (or --live) for local Qwen, or --gemini for Google."""
    use_gemini = "--gemini" in sys.argv
    use_local = "--local" in sys.argv or "--live" in sys.argv

    if use_gemini and use_local:
        raise SystemExit("Choose one destination. Use --local (or --live) or --gemini.")

    provider = "gemini" if use_gemini else "local"
    try:
        settings = get_connection(provider)
    except ValueError as error:
        raise SystemExit(str(error)) from None

    if provider == "gemini":
        print("Sending fictional messages to Google using", settings["MODEL_NAME"])
    else:
        print("Sending messages to local server", settings["MODEL_URL"], "using", settings["MODEL_NAME"])

    return {
        "MODEL_URL": settings["MODEL_URL"],
        "MODEL_NAME": settings["MODEL_NAME"],
        "MODEL_KEY": settings["MODEL_KEY"],
    }
