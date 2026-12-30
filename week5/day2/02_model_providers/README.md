# 2 · Can we switch models without changing shop policy?

Run [01_configuration.py](01_configuration.py) before opening [live.py](live.py). A model file stores weights. The server loads those weights and waits for requests. Python sends the messages. The endpoint is the address of an operation.

Run from the repository root.

```bash
python week5/day2/02_model_providers/01_configuration.py
python week5/day2/02_model_providers/live.py
python week5/day2/02_model_providers/03_mini_provider_choice.py
```

Use [Saturday’s connection settings](../../LIVE.md) for real inference. Configure MODEL_URL, MODEL_NAME and MODEL_KEY together in the terminal or together in week5/.env. Add `--live` to live.py to send A twice. Never print a key. Compare a first call with a warm repeat. A cold start can include loading, while a rejected request never ran successfully.

In Microsoft Foundry, choose an available text model in the catalog. Locate the assigned deployment name, endpoint and approved authentication. Use the deployment’s own client example when it requires different sign-in, URL format or parameter names. Check schema support before trying the structured path. A provider may lack top-k, native schemas or usage figures. Use the plain text parser path from [Lab 7](../01_langchain/lab7.md) for a recorded response when access is unavailable.

In Saturday’s parser path you start with text. Here the structured wrapper returns a checked Ticket under parsed and metadata under raw. Read the fields directly. Preserve the evidence check and inspect the summary either way.

[Lab 8](lab8.md) · [Connect a form](../03_llm_applications/README.md)
