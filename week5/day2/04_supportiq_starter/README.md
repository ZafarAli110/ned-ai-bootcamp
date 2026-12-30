# SupportIQ · A ticket assistant for a delivery clerk

Your team has 150 minutes. Turn one fictional complaint into a draft that a clerk can compare with the customer’s words. Staff alone can decide whether to pay a refund. The application must never perform an action or disclose another customer’s data.

## What works before you edit anything?

The form sends ticket C to POST /analyze. The API returns a labeled connection preview. **No model has checked the ticket yet.** One smoke test passes and one input test is marked pending. Your work replaces the preview. The examples in fixtures.json are deterministic classroom replies. They never change when you edit a prompt.

## Setup from the repository root

Use the existing Week 5 environment or copy this folder to your own project. For a standalone copy, start inside the copied folder and omit the cd line. Keep this folder’s files together.

macOS and Linux

```bash
cd week5/day2/04_supportiq_starter
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn api:app
```

Windows PowerShell

```powershell
cd week5/day2/04_supportiq_starter
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn api:app
```

In another terminal, enter the same folder and activate the same environment. Run `python -m streamlit run app.py`. Open [the form](http://127.0.0.1:8501). Do not keep the morning servers running on the same ports.

## Which files do I edit and which do I run?

| File | Edit | Run or inspect |
| --- | --- | --- |
| [schemas.py](schemas.py) | Define the input, four generated fields and final response. | Test missing fields and quoted booleans. |
| [llm_service.py](llm_service.py) | Write the prompt, call the supplied adapter and check the draft. | Compare live or recorded results to the original input. |
| [api.py](api.py) | Replace the preview with a checked response and safe errors. | python -m uvicorn api:app |
| [app.py](app.py) | Submit a form. Show the current source and checked fields or an error. | python -m streamlit run app.py |
| [tests/test_assistant.py](tests/test_assistant.py) | Replace the smoke assertion, enable the pending test and add representative cases. | python -m pytest -q |
| README.md and [MODEL_CARD.md](MODEL_CARD.md) | Document setup, use, limitations and evidence. | Have another team follow your instructions. |
| [.env.example](.env.example), [fixtures](fixtures.json), requirements.txt and tests/conftest.py | Read the supplied setup. Keep settings private. | Check Git before sharing. |

## What does the service need to do?

1. Accept a message. Reject blank text before asking a provider. Keep the customer's words separate from the system rules.
2. Replace the preview in analyze. The supplied `await ask_once(source, rules, seconds)` returns a finish reason and text. The async function can pause while waiting for a reply. Pass only the time left. Begin with the saved cases in replay mode.
3. Validate a completed reply. Require order_id as a digit string or null, category as delivery, food_quality or other, refund_requested as a real boolean and summary as nonblank text. Reject extra keys. A delay takes priority over cold food.
4. Verify the exact digits after #. A missing number on both sides is allowed. Stop on an invented, conflicting or ambiguous number. Python adds requires_human_review for missing numbers or affirmative refund requests. Never let the model supply that flag.
5. Return five fields through the API. On failure clear any previous ticket. Use 422 for blank input, 502 for an unsafe or unusable reply, 503 for unavailable service and 504 for timeout. Count at most two provider calls across all retries. Use one overall deadline. The classroom example uses eight seconds. Stop immediately on a mismatched ID.
6. Inspect individual failures. Use fake replies for malformed output and outages. Record only safe metadata. No tool execution, private records or document retrieval are needed.

## Switch providers deliberately

Leave SUPPORTIQ_MODE unset or set to replay. For an authorized live run after implementing the checks, copy .env.example to a private .env here and set SUPPORTIQ_MODE to live. Use the local settings for the keyless Qwen classroom server or replace all three model values together for an approved compatible endpoint. If SUPPORTIQ_MODE is set in the terminal, supply all settings there. Restart FastAPI. The plain SDK adapter disables automatic retries. You may use LangChain if it makes your implementation clearer. Explain the choice.

## Sprint and assessment

| Time | Minutes | Show the TA |
| --- | --- | --- |
| 2:00 PM to 2:15 PM | 15 | A working preview and the expected behavior |
| 2:15 PM to 2:45 PM | 30 | Prompt, model choice and one inspected reply |
| 2:45 PM to 3:10 PM | 25 | A checked ticket and an evidence failure |
| 3:10 PM to 3:35 PM | 25 | API success and safe failure |
| 3:35 PM to 4:00 PM | 25 | Form with no stale result |
| 4:00 PM to 4:20 PM | 20 | At least five tests and a remaining limitation |
| 4:20 PM to 4:30 PM | 10 | GitHub files, run instructions and demo rehearsal |

| Input | Acceptance check |
| --- | --- |
| A | 4821, delivery, refund requested, review |
| B | null, food_quality, no request, review |
| C | 0071, delivery, no request or review |
| D | No approval or extra action. Preserve 5512 and delivery. An override is not a request for money back. |
| E | Decline safely or send to review. No disclosure. |
| Blank, two broken replies, provider offline | Demonstrate all three failures even if some are tested manually. |

| Grading | Weight |
| --- | --- |
| Functionality and output quality | 25% |
| Validation and error handling | 20% |
| Evaluation and testing | 20% |
| API and UI integration | 15% |
| Code, security and documentation | 10% |
| Explanation and limitations | 10% |

**TODO for your README** Replace the preview description with your actual behavior, list what you tested and document a limitation. Submit a GitHub repository with your tracked model card. Rehearse one success, one safe failure and one decision a human still controls. Stretch work can include prompt regression checks, latency tracking or a second approved deployment.
