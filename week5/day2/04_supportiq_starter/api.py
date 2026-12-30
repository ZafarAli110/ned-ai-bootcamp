"""Run python -m uvicorn api:app in this folder."""

from fastapi import FastAPI, HTTPException

from llm_service import Unavailable, analyze
from schemas import Complaint

app = FastAPI(title="SupportIQ · Starter preview")


# TODO Require the team's five-field Response after replacing the preview.
@app.post("/analyze")
async def submit(body: Complaint):
    """Demonstrate the route from form to service without releasing any draft."""
    try:
        return await analyze(body.message)
    except Unavailable:
        raise HTTPException(503, "No recording available.") from None
    # TODO Map a rejected draft, busy provider and timeout to safe responses.
    # Never return a raw provider exception or private text.


if __name__ == "__main__":
    print("Run python -m uvicorn api:app from this folder.")
