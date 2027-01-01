"""Purpose: Request real first-token probabilities (logprobs) from Local Qwen to see why LLMs favor certain tokens.

Install llama.cpp once:
    macOS: brew install llama.cpp | Windows: winget install ggml.llamacpp
    Download: https://github.com/ggml-org/llama.cpp/releases

Terminal 1 (leave running):
    llama-server -hf unsloth/Qwen3.5-4B-GGUF:Q4_K_M --host 127.0.0.1 --port 8080 --alias qwen-local -c 4096 --jinja --chat-template-kwargs '{"enable_thinking":false}'

Terminal 2 (run from repository root):
    python week5/day1/01_llm_inference/02_next_token_odds.py

Gemini's OpenAI-compatible endpoint does not expose token logprobs, so this script targets Local Qwen.
"""

import math
import sys
from pathlib import Path

from openai import APIError, OpenAI

# Python only searches the current script's folder and installed packages for imports.
# Our shared model_settings.py file lives two folders up in week5/.
# __file__ is this script's path; .resolve() makes it absolute;
# .parents[0] is this chapter folder, .parents[1] is day1/, and .parents[2] is week5/.
WEEK5_DIR = Path(__file__).resolve().parents[2]
# sys.path is the list of folders Python checks when you write "import ...".
# Add week5/ once (avoiding duplicates on Streamlit reruns) so "from model_settings" works.
if str(WEEK5_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK5_DIR))

from model_settings import get_connection, unreachable_message  # noqa: E402

PROMPTS = [
    "Pick a random number between 1 and 10. Reply with the number only.",
    "Complete with one word: The capital of France is",
]


def format_odds(logprobs_content):
    """Convert OpenAI-format logprob objects into readable '(token, percent)' strings."""
    lines = []
    for token_info in logprobs_content or []:
        options = [
            f"{item.token!r} {math.exp(item.logprob) * 100:.1f}%"
            for item in token_info.top_logprobs
        ]
        lines.append(f"Chosen {token_info.token!r} <-  " + "  ".join(options))
    return lines


def main():
    """Call Local Qwen with logprobs=True and print the top 5 candidate tokens for each prompt."""
    settings = get_connection("local")
    client = OpenAI(
        base_url=settings["MODEL_URL"],
        api_key=settings["MODEL_KEY"],
        timeout=30,
        max_retries=0,
    )
    for prompt in PROMPTS:
        print(f"\nPrompt: {prompt}")
        try:
            # llama-server reports logprobs AFTER applying sampling settings, so ask with
            # neutral settings (temperature=1, top_p=1, top_k=0, min_p=0) to see real odds.
            reply = client.chat.completions.create(
                model=settings["MODEL_NAME"],
                messages=[{"role": "user", "content": prompt}],
                temperature=1,
                top_p=1,
                max_tokens=4,
                logprobs=True,
                top_logprobs=10,
                extra_body={"top_k": 0, "min_p": 0},
            )
        except APIError as error:
            status = getattr(error, "status_code", "unreachable")
            raise SystemExit(
                unreachable_message("local", supports_gemini=False, detail=str(status))
            ) from None
        content = reply.choices[0].logprobs.content or []
        if content:
            first_real = next((tok for tok in content if tok.token.strip()), content[0])
            for line in format_odds([first_real]):
                print(" ", line)


if __name__ == "__main__":
    main()
