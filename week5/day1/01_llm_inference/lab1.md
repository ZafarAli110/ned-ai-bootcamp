# Lab 1 · Tokens, Real Odds & Stopping Rules

**Purpose:** See inside one real LLM call by inspecting Qwen subword pieces, live next-token probabilities, sampling settings, and `finish_reason` cutoffs. You leave able to explain why replies truncate or vary across runs.
**Mini App:** `streamlit run week5/day1/01_llm_inference/app.py`
**Time:** 10:15 AM to 10:30 AM

Start **Local Qwen** first (see [LIVE.md](../../LIVE.md)). If your laptop cannot run `llama-server`, switch the Streamlit sidebar to **Gemini API** or **Offline Snapshot**, and pass `--gemini` to `03_sampling_and_stopping.py`.

## Steps

0. **Start Local Qwen in Terminal 1** (leave it running). Install `llama.cpp` once if missing: macOS `brew install llama.cpp` | Windows `winget install ggml.llamacpp` | [Download llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases).

   ```bash
   llama-server -hf unsloth/Qwen3.5-4B-GGUF:Q4_K_M --host 127.0.0.1 --port 8080 --alias qwen-local -c 4096 --jinja --chat-template-kwargs '{"enable_thinking":false}'
   ```

1. Open the Chapter 1 mini-app (`1. Tokens` tab). Compare `Jacob` vs `Zafar`, `unbelievable`, `ChatGPT!`, and an Urdu sentence. Note how many tokens and chars/token each produces.
2. Open `3. Odds & 10 Tries`. Click **Load first-token odds** on `"Pick a random number between 1 and 10."` (uses real Qwen `logprobs` when local). Move `top_k`, `top_p`, and `temperature` and watch which candidates survive.
3. Click **Ask 10 times** at `temperature=0`, then at `temperature=1.5`. Record the tally for both runs.
4. Open `2. Ask & Stop`. Ask `"Describe a cat in three sentences."` with `max_tokens=8`, then with `stop=["."]`, then with `max_tokens=120`. Confirm when `finish_reason` is `"length"` vs `"stop"`.
5. Run the real LLM Python scripts:

   ```bash
   python week5/day1/01_llm_inference/01_tokenize.py
   python week5/day1/01_llm_inference/02_next_token_odds.py
   python week5/day1/01_llm_inference/03_sampling_and_stopping.py
   ```

6. **# TODO:** In `03_sampling_and_stopping.py`, add a fourth stop test `("max_tokens=3", {"max_tokens": 3})` and confirm your code labels it `TRUNCATED`.

## Check before break

Write one sentence explaining why `temperature=0` guarantees consistency, not correctness.
