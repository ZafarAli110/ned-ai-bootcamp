"""Week 5 · One checked ticket over HTTP.

From this folder run python -m uvicorn api:app
Open http://127.0.0.1:8000/docs and try the POST operation.
"""

from fastapi import FastAPI, HTTPException
from langchain_core.exceptions import OutputParserException
from pydantic import BaseModel, ConfigDict, Field

from lesson import MESSAGE, Ticket, chain, check

app = FastAPI(title="Morning replay · Ticket C")


class Complaint(BaseModel):
    """Describe what the form sends before any model work starts."""

    # Strip spaces first. A message of three spaces then has zero characters.
    model_config = ConfigDict(str_strip_whitespace=True)
    message: str = Field(min_length=1)


class Response(Ticket):
    """Keep the four fields from Ticket and require a fifth field from Python."""

    requires_human_review: bool


# A route pairs an HTTP operation with a path. FastAPI converts the incoming
# JSON to Complaint, or answers 422 if the request does not fit the definition.
@app.post("/analyze", response_model=Response)
def analyze(body: Complaint):
    """Use the service, compare with the source and return only checked fields."""
    if body.message != MESSAGE:
        # This classroom recording cannot produce answers to fresh inputs.
        raise HTTPException(400, "Use ticket C for this replay")
    try:
        draft = chain.invoke({"message": body.message})
        fields = draft.model_dump()  # Convert the four fields into a dictionary.
        fields["requires_human_review"] = check(body.message, draft)
    except (OutputParserException, ValueError):
        raise HTTPException(502, "Ask staff to check this draft.") from None
    return fields  # FastAPI checks the response model before sending JSON.


if __name__ == "__main__":
    print("In this folder run python -m uvicorn api:app")
