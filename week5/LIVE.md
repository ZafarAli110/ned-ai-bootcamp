# Live model setup: Local Qwen first, Gemini API second, offline replay fallback

Start Saturday with **Local Qwen3.5-4B** running on your own laptop with `llama.cpp`. You get full access to `/tokenize`, real next-token `logprobs`, and `/apply-template` with zero API keys and zero data leaving your machine.

Then switch to the **Gemini API** using the exact same Python OpenAI client by passing `--gemini` (or selecting Gemini in the Streamlit sidebar). If neither is available right now, every script and Streamlit mini-app falls back cleanly to **Offline Snapshot / Replay**.

---

## 1. Local Qwen3.5-4B with `llama.cpp` (primary path)

You need about 3 GB of free disk space once (the 4-bit quantized model download is about 2.7 GB).

### Step A: Install `llama.cpp`

- **macOS:** `brew install llama.cpp`
- **Windows PowerShell:** `winget install ggml.llamacpp` (or download a release from [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp/releases))
- **Linux:** download a release or build from [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp)

Open a new terminal after installing so `llama-server` is on your `PATH`.

### Step B: Start the local server

Leave this terminal running while you work:

```text
llama-server -hf unsloth/Qwen3.5-4B-GGUF:Q4_K_M --host 127.0.0.1 --port 8080 --alias qwen-local -c 4096 --jinja --chat-template-kwargs '{"enable_thinking":false}'
```

- `-hf unsloth/Qwen3.5-4B-GGUF:Q4_K_M` downloads and caches the model outside Git automatically on first run. If you already have the `.gguf` file on disk, replace `-hf ...` with `-m path/to/Qwen3.5-4B-Q4_K_M.gguf`.
- `--host 127.0.0.1 --port 8080` keeps the server private on your own laptop (loopback only).
- `--chat-template-kwargs '{"enable_thinking":false}'` gives fast, direct answers suited for classroom experiments.
- Check readiness at `http://127.0.0.1:8080/health` (HTTP 200 means ready; 503 means still loading).

Local Qwen defaults (`http://127.0.0.1:8080/v1`, `qwen-local`, `local-only`) are built into `week5/model_settings.py`, so you do not even need a `.env` file to run `--local`. Copy `week5/.env.example` to `week5/.env` only if you want to override those settings.

### Step C: Launch the Day 1 Streamlit mini-apps

Activate `week5/.venv` in a second terminal, then launch one chapter app at a time:

```bash
streamlit run week5/day1/01_llm_inference/app.py
streamlit run week5/day1/02_build_a_chatbot/app.py
streamlit run week5/day1/03_prompt_engineering/app.py
streamlit run week5/day1/04_structured_outputs/app.py
```

### Step D: Run Day 1 scripts against Local Qwen (default for Ch 1 and Ch 2)

```bash
python week5/day1/01_llm_inference/01_tokenize.py
python week5/day1/01_llm_inference/02_next_token_odds.py
python week5/day1/01_llm_inference/03_sampling_and_stopping.py
python week5/day1/02_build_a_chatbot/01_first_request.py
python week5/day1/02_build_a_chatbot/02_history_and_streaming.py
python week5/day1/02_build_a_chatbot/03_mini_chatbot.py
python week5/day1/03_prompt_engineering/01_prompt_template.py
python week5/day1/03_prompt_engineering/02_compare_v1_v2.py
python week5/day1/04_structured_outputs/02_live_extraction.py
```

Stop `llama-server` with `Ctrl+C` when finished.

---

## 2. Gemini API (hosted comparison path & low-RAM / Colab alternative)

An API defines what a program sends and what comes back. Google runs the Gemini model over the internet. The OpenAI Python client speaks the same chat format, so switching from Local Qwen to Gemini changes only the URL, model name, and key.

### Get a free-tier API key privately

1. Use fictional classroom messages only. Free-tier inputs and outputs may be used to improve Google's products. Check [eligibility](https://ai.google.dev/gemini-api/terms) and [availability](https://ai.google.dev/gemini-api/docs/available-regions). You must be at least 18.
2. Sign in to [Google AI Studio](https://aistudio.google.com/apikey), select or create a free-tier project, and click **Create API key**. Leave billing off.
3. Check [pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite) for `gemini-3.1-flash-lite` and your [project limits](https://aistudio.google.com/rate-limit).
4. Stop screen sharing before copying your key. Never post it in chat, slides, notebooks, or Git. Revoke an exposed key in AI Studio and create a replacement.

### Store the key in VS Code (`week5/.env`)

| System | Create the private file once |
| --- | --- |
| macOS or Linux | `cp -n week5/.env.example week5/.env` |
| Windows PowerShell | `if (!(Test-Path week5/.env)) { Copy-Item week5/.env.example week5/.env }` |

Open `week5/.env` privately, paste your key after `GEMINI_API_KEY=`, and save. Confirm Git ignores it with `git check-ignore week5/.env`.

### Store the key in Google Colab

Open the key icon (**Secrets**) in the left sidebar of Colab, add `GEMINI_API_KEY`, enable notebook access, and read it with `google.colab.userdata.get("GEMINI_API_KEY")`.

### Run scripts with `--gemini`

Add `--gemini` on any supported script (note `01_tokenize.py` and `02_next_token_odds.py` require Local Qwen because Gemini does not expose `/tokenize` or `logprobs`):

```bash
python week5/day1/01_llm_inference/03_sampling_and_stopping.py --gemini
python week5/day1/02_build_a_chatbot/01_first_request.py --gemini
python week5/day1/02_build_a_chatbot/02_history_and_streaming.py --gemini
python week5/day1/02_build_a_chatbot/03_mini_chatbot.py --gemini
python week5/day1/03_prompt_engineering/01_prompt_template.py --gemini
python week5/day1/03_prompt_engineering/02_compare_v1_v2.py --gemini
python week5/day1/04_structured_outputs/02_live_extraction.py --gemini
```

### Repeat on Sunday

```bash
python week5/day2/02_model_providers/live.py --fault
python week5/day2/02_model_providers/live.py --local
python week5/day2/02_model_providers/live.py --gemini
```

---

## 3. Troubleshooting

| Symptom | Next step |
| --- | --- |
| Local Qwen unreachable | Confirm `llama-server` is running and `http://127.0.0.1:8080/health` returns 200. |
| 503 from local server | The model is still loading into memory. Wait a few seconds and retry. |
| Missing `GEMINI_API_KEY` | Check `week5/.env` location, spelling, and extension privately. |
| 400, 401, or 403 | Check key activation, permissions, and model access. Never print the key. |
| 404 | Check current model availability and the endpoint URL. |
| 429 | Rate limit hit. Pause and switch back to Local Qwen or Offline Snapshot. |
| Timeout or incomplete reply | Keep the ticket unverified and leave missing timings blank. |

Microsoft Foundry is a conceptual paper exercise here: map catalog, deployment name, endpoint, and sign-in to the same three connection settings. No Azure account is required.
