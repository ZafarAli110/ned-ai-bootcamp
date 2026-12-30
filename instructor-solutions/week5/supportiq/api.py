"""Instructor reference · Run python -m uvicorn api:app."""

import asyncio
import logging
import time
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

import llm_service as service
from schemas import Complaint, Response

app = FastAPI(title="SupportIQ")
log = logging.getLogger("uvicorn.error")


@app.exception_handler(RequestValidationError)
async def invalid_input(request, error):
    """Do not echo provider keys or customer text in a validation error."""
    return JSONResponse(status_code=422, content={"detail": "Enter one valid message."})


@app.get("/mode")
def mode():
    """Let the clerk distinguish a recording from a live request."""
    return {"mode": "live" if service.MODE == "live" else "replay"}


@app.post("/analyze", response_model=Response)
async def submit(body: Complaint):
    """Limit the total wait and expose only checked data or safe error messages."""
    start = time.monotonic()
    event = {"attempts": 0}
    status = 500
    try:
        # The outer timer covers provider calls, retries and waits together.
        async with asyncio.timeout(service.BUDGET):
            result = await service.analyze(body.message, event)
        status = 200
        return result
    except service.InvalidDraft:
        status = 502
        raise HTTPException(status, "No checked draft. Ask staff to review.") from None
    except service.Unavailable:
        status = 503
        raise HTTPException(status, "Unavailable. Check access or the recording.") from None
    except TimeoutError:
        status = 504
        raise HTTPException(status, "The request timed out.") from None
    finally:
        # Operational metadata is enough to link events. Never log the actual input.
        log.info("request=%s prompt=v2 mode=%s status=%d seconds=%.3f attempts=%d",
                 uuid.uuid4().hex, mode()["mode"], status, time.monotonic() - start,
                 event["attempts"])
