"""Purpose: Inspect real Qwen subword pieces and token IDs via llama-server's /tokenize endpoint.

Install llama.cpp once:
    macOS: brew install llama.cpp | Windows: winget install ggml.llamacpp
    Download: https://github.com/ggml-org/llama.cpp/releases

Terminal 1 (leave running):
    llama-server -hf unsloth/Qwen3.5-4B-GGUF:Q4_K_M --host 127.0.0.1 --port 8080 --alias qwen-local -c 4096 --jinja --chat-template-kwargs '{"enable_thinking":false}'

Terminal 2 (run from repository root):
    python week5/day1/01_llm_inference/01_tokenize.py
"""

import sys
from pathlib import Path

import httpx

# Python only searches the current script's folder and installed packages for imports.
# Our shared model_settings.py file lives two folders up in week5/.
# __file__ is this script's path; .resolve() makes it absolute;
# .parents[0] is this chapter folder, .parents[1] is day1/, and .parents[2] is week5/.
WEEK5_DIR = Path(__file__).resolve().parents[2]
# sys.path is the list of folders Python checks when you write "import ...".
# Add week5/ once (avoiding duplicates on Streamlit reruns) so "from model_settings" works.
if str(WEEK5_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK5_DIR))

from model_settings import LOCAL_SERVER_URL, unreachable_message  # noqa: E402

SAMPLES = [
    "The cat sat on the mat.",
    "unbelievable",
    "ChatGPT!",
    "Jacob",
    "Zafar",
    "یہ ایک جملہ ہے",
    "def greet():",
]


def tokenize(text, server_url=LOCAL_SERVER_URL, post=httpx.post):
    """Call POST /tokenize on llama-server and return [(piece, token_id), ...] pairs."""
    response = post(
        f"{server_url.rstrip('/')}/tokenize",
        json={"content": text, "with_pieces": True},
        timeout=5.0,
    )
    response.raise_for_status()
    raw_tokens = response.json().get("tokens", [])
    result = []
    for item in raw_tokens:
        piece = item.get("piece", "")
        if not isinstance(piece, str):
            # Multi-byte characters (such as part of an emoji) can arrive as raw byte lists.
            piece = f"<{len(piece)} bytes>"
        result.append((piece, item.get("id")))
    return result


def main():
    """Tokenize sample inputs using the live Local Qwen model and print counts, pieces, and IDs."""
    for text in SAMPLES:
        try:
            pieces = tokenize(text)
        except httpx.HTTPError as error:
            raise SystemExit(
                unreachable_message("local", supports_gemini=False, detail=str(error))
            ) from None
        print(f"{text!r:26} | {len(pieces):2} tokens -> {pieces}")


if __name__ == "__main__":
    main()
