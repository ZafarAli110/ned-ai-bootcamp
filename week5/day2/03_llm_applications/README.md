# 3 · From a message to a checked response

A clerk clicks a button. What has to run before we show any answer?

| Program | Listens on | What crosses the boundary |
| --- | --- | --- |
| Streamlit | 8501 | The browser displays a form. The Python app submits a message. |
| FastAPI | 8000 | POST /analyze takes a single message. On success the API returns five checked fields. |
| Model server in live mode | 8080 | The service sends instructions and a complaint. The model drafts four fields. |

The service function runs inside the API process. The morning exercise replaces the model with [the saved chain](lesson.py). It works offline with no keys. Only ticket C is recorded.

## 11:30 AM · Trace the request

Read [api.py](api.py) and [app.py](app.py). An API route pairs an action like POST with a path. The request model decides which inputs can reach the service. The response model decides which fields can leave it.

Open two terminals at the repository root. Activate [your Week 5 environment](../../README.md) in both. Run these commands in terminal one.

```bash
cd week5/day2/03_llm_applications
python -m uvicorn api:app
```

In terminal two run the following.

```bash
cd week5/day2/03_llm_applications
python -m streamlit run app.py
```

Open [the form](http://127.0.0.1:8501) and submit the prefilled message. Compare with [the API docs](http://127.0.0.1:8000/docs). The docs interface may require internet access. For an offline alternative use the form or the test client.

```json
{"message":"Order #0071 came 45 minutes late. I do not want a refund."}
```

Expect 0071 as text, delivery, a false refund request, a summary and a false review flag. A blank submission gets 422. Any other nonblank message gets 400 because no matching recording exists. Complete [Lab 9](lab9.md).

## 12:15 PM · Break the system deliberately

A status code is a number describing the outcome. Explore [the request trace](../../../playground/llm/index.html#request) and run `python 01_deadline.py` in this folder. The trace describes the afternoon policy. The morning app covers only the simpler replay.

| Condition | What the program should do |
| --- | --- |
| Empty after trimming | Return 422 before inference. |
| Cutoff, broken JSON or invalid fields | Ask for one correction if time remains. Return 502 on another failure. |
| Wrong or ambiguous ID | Stop and refer to staff immediately. Return 502. |
| Provider too busy | Respect its wait if it fits, otherwise return 503. |
| Deadline reached | Return 504 without starting another call. |
| Missing key or denied access | Show a safe unavailable message. Tell the operator to check access. Never retry blindly. |

A timeout limits waiting. A deadline covers the whole submission. A rate limit restricts how many calls a provider allows over time. Backoff spaces attempts apart. Count an SDK's automatic retries too. Allow two calls total in the project.

Record only an opaque request ID, prompt version, model alias, status, elapsed seconds and attempt count. For example, R17, v2, qwen-local, 502, 4.1 seconds, 2 calls. Keep secrets, personal data, prompts and replies out of logs.

Complete [Lab 10](lab10.md). Stop both servers with Ctrl+C before changing to the [team project](../04_supportiq_starter/README.md).
