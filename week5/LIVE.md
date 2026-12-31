# Live model setup: Gemini first, offline replay fallback, local Qwen optional

Begin with a replay. It runs instantly with zero keys so everyone inspects the same output. Live generation may vary. Use only fictional messages and review where requests go.

## 1. Gemini API (recommended primary live path)

An API is an agreement about what a program sends and what comes back. Google runs the Gemini model over the internet. The OpenAI Python library speaks a chat format that Google's compatible endpoint understands, so you need no OpenAI or Azure account.

Works identically in **VS Code (local)** and **Google Colab**.

### Get a free-tier API key privately

1. Use fictional classroom messages only. Free-tier inputs and outputs may be used to improve Google's products. Check [eligibility](https://ai.google.dev/gemini-api/terms) and [availability](https://ai.google.dev/gemini-api/docs/available-regions). You must be at least 18. If access is unavailable, stay on offline replay.
2. Sign in to [Google AI Studio](https://aistudio.google.com/apikey), select or create a free-tier project, and click **Create API key**. Leave billing off.
3. Check [pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite) for `gemini-3.1-flash-lite` and your [project limits](https://aistudio.google.com/rate-limit). Keys in the same project share one quota.
4. Stop screen sharing before copying your key. Never post it in chat, slides, notebooks or Git. Revoke an exposed key in AI Studio and create a replacement.

### Connect the key in VS Code

Activate `week5/.venv` (or run `python -m pip install -r week5/requirements.txt` in your active `.venv`) so `openai` and LangChain are installed.

| System | Create the private file once |
| --- | --- |
| macOS or Linux | `cp -n week5/.env.example week5/.env` |
| Windows PowerShell | `if (!(Test-Path week5/.env)) { Copy-Item week5/.env.example week5/.env }` |

Open `week5/.env` privately, paste your key after `GEMINI_API_KEY=`, and save. Run `git check-ignore week5/.env` and expect `week5/.env` back.

### Connect the key in Google Colab

Open the key icon (**Secrets**) in the left sidebar of Colab, add `GEMINI_API_KEY`, enable notebook access, and read it with `google.colab.userdata.get("GEMINI_API_KEY")`.

> **Note on free Colab T4 GPUs:** Running an open-weight 4B model directly on a free Colab T4 works individually, but campus Wi-Fi/shared IPs often hit GPU throttling and every fresh session re-downloads ~2.7 GB. Use Gemini API for class labs and treat T4/local Qwen as optional exploration.

### Run Saturday exercises with `--gemini`

Omit the flag for instant offline replay:

```bash
python week5/day1/02_build_a_chatbot/01_first_request.py --gemini
python week5/day1/02_build_a_chatbot/03_conversation_history.py --gemini
python week5/day1/02_build_a_chatbot/04_streaming.py --gemini
python week5/day1/02_build_a_chatbot/05_mini_chatbot.py --gemini
python week5/day1/03_prompt_engineering/02_langchain_template.py --gemini
python week5/day1/03_prompt_engineering/04_mini_prompt_comparison.py --gemini
python week5/day1/04_structured_outputs/03_two_output_paths.py --gemini
```

### Repeat on Sunday

```bash
python week5/day2/02_model_providers/live.py --fault
python week5/day2/02_model_providers/live.py --gemini
```

| Symptom | Next step |
| --- | --- |
| Missing key | Check `week5/.env` location, spelling and extension privately. No call was sent. |
| 400, 401 or 403 | Check key activation, permissions and model access. Never print the key. |
| 404 | Check current model availability and the endpoint URL. |
| 429 | Rate limit hit. Pause and switch back to offline replay. |
| Timeout or no complete reply | Keep the ticket unverified and leave missing timings blank. |

Microsoft Foundry is a conceptual paper exercise here. Map catalog, deployment name, endpoint and sign-in to the same request shape. No Azure account is required.

---

## 2. Optional: Local Qwen3.5-4B with `llama.cpp` (trainer demo / at home)

Students do **not** need to download 2.7 GB during class. Use this path at home or for an offline trainer demonstration proving open-weight models can run with zero data leaving the laptop.

1. Install [llama.cpp](https://github.com/ggml-org/llama.cpp) (macOS: `brew install llama.cpp`; Windows: `winget install ggml.llamacpp` or GitHub Releases; Linux: GitHub Releases or build from source).
2. Download `Qwen3.5-4B-Q4_K_M.gguf` (~2.7 GB) from [Qwen3.5-4B GGUF on Hugging Face](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF) outside Git.
3. Start the server in a separate terminal and leave it running:

```text
llama-server -m Qwen3.5-4B-Q4_K_M.gguf --host 127.0.0.1 --port 8080 --alias qwen-local -c 4096 --reasoning off
```

4. Check `http://127.0.0.1:8080/health` once loaded.
5. Pass `--live` instead of `--gemini` on any script above (using `MODEL_URL=http://127.0.0.1:8080/v1`, `MODEL_NAME=qwen-local`, `MODEL_KEY=local-only` in `week5/.env`). Stop the server with `Ctrl+C` when done.
