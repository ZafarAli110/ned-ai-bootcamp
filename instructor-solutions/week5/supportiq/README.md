# SupportIQ · Instructor reference

Use this folder only after teams have attempted the Sunday project. Hand out the [starter](../../../week5/day2/04_supportiq_starter/README.md) separately. Keep the classroom replay, team repository and reference in separate working folders.

## Run

Activate the Week 5 Python 3.12 environment. Stop any morning web servers first. Open two terminals in this folder. In the first run the tests and start the API.

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn api:app
```

In the second run `python -m streamlit run app.py`. Select a fictional message from [fixtures.json](fixtures.json). Replay needs no server beyond the API and form. The privacy example is declined locally.

To demonstrate local inference start Qwen using [the classroom instructions](../../../week5/LIVE.md). Copy .env.example to .env in this folder, set SUPPORTIQ_MODE to live and restart FastAPI. Use the supplied local values only for a keyless loopback server. Terminal mode settings override the file as a single set. For a compatible hosted demonstration use the deployment's approved base URL, name and credential. Never record a key in the evidence table.

## What to demonstrate

- Compare the five synthetic cases against the starter rubric. Record draft quality separately from HTTP status. In live mode inspect the actual text every time.
- Submit spaces. Show zero provider calls. Simulate two broken replies, a mismatched ID, access failure and an expired deadline using tests/test_reference.py. Explain why the deadline wraps the entire operation.
- Trigger a provider outage after a valid ticket. The form must show a safe failure and clear the last ticket. Check the [offline trace](../../../playground/llm/index.html#request) for the expected attempt counts.
- Withhold a fresh variation of C until teams freeze their prompt. Ask what would happen with two different order numbers in the same sentence.

The provider adapter is supplied to students so they can concentrate on validation and integration. The reference uses a single eight-second budget and a minimum two-second allowance after a requested wait. Tune this assumption on classroom hardware. One successful run is not a general model evaluation.
