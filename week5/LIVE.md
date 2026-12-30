# Optional live model setup

Begin with a replay. It lets everyone inspect the same answer. Live generation may vary. Use only fictional data and review where requests go. A provider may bill each call.

## Local Qwen on your laptop

A model file stores learned numbers. The llama.cpp server loads those numbers and listens on a port. Python asks that server for text. This is the model-only part of Tiny Harness. Our exercises need no shell tool or autonomous agent.

1. Use the classroom machine with llama.cpp installed or follow the [llama.cpp project](https://github.com/ggml-org/llama.cpp) setup for your platform. The trainer can pre-stage the [Qwen3.5-4B GGUF](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF) file named below outside Git. Check the license and hardware first. The roughly 2.7 GB download does not tell you how much working memory is needed.
2. In a separate terminal in the model folder, start the server and leave it running.

```text
llama-server -m Qwen3.5-4B-Q4_K_M.gguf --host 127.0.0.1 --port 8080 --alias qwen-local -c 4096 --reasoning off
```

3. Wait for loading to finish. Open `http://127.0.0.1:8080/health` locally. This loopback address points to the machine running Python. In Colab it points to a remote runtime.
4. In the repository root copy [the example](.env.example) to `week5/.env` if that file does not exist. On macOS or Linux run `cp -n week5/.env.example week5/.env`. In PowerShell run `if (!(Test-Path week5/.env)) { Copy-Item week5/.env.example week5/.env }`. The placeholder local-only is for this keyless local demo.
5. Use the activated environment and run the first command below. End the server with Ctrl+C when finished.

## Hosted alternative and Microsoft Foundry

Use a fresh terminal. Set MODEL_URL, MODEL_NAME and MODEL_KEY **together** using an approved configuration. Terminal variables override the file individually. Avoid mixing provider credentials and local endpoints. Keep real secrets only in a private environment. The scripts read only week5/.env and the current process environment.

These examples use a compatible Chat Completions base URL. The SDK adds the chat path. Use your deployment's assigned name, supported settings and authentication. If the deployment requires a different client or sign-in, follow the trainer's demonstration and use replay locally. Record the hosted exercise as pending. Never substitute a key from another service. No provider is required for the offline path.

## Run one exercise at a time

```bash
python week5/day1/02_build_a_chatbot/01_first_request.py --live
python week5/day1/02_build_a_chatbot/03_conversation_history.py --live
python week5/day1/02_build_a_chatbot/04_streaming.py --live
python week5/day1/02_build_a_chatbot/05_mini_chatbot.py --live
python week5/day1/03_prompt_engineering/02_langchain_template.py --live
python week5/day1/03_prompt_engineering/04_mini_prompt_comparison.py --live
python week5/day1/04_structured_outputs/03_two_output_paths.py --live
```

The first request script makes two calls. The prompt comparison makes ten. The chatbot sends a request per typed turn until /quit. Use /new between customers. The final example requires JSON schema support.

If the server is still starting, wait and check its health. If a key is missing, check its name without printing the value. For rejected settings, missing access or slow laptops, return to replay and mark unavailable timings blank. Never mistake a recorded answer for a new measurement.
