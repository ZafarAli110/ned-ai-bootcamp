"""Pydantic request and response schemas for the Ticket Tracker API.

Keeping Pydantic models in their own `schemas.py` file separates "data validation
rules" from database SQL (`db.py`) and HTTP routes (`main.py`).
"""

from typing import Literal

from pydantic import BaseModel, Field

# `Literal[...]` restricts strings to ONLY these exact choices (otherwise HTTP 422).
Priority = Literal["low", "medium", "high"]
Status = Literal["open", "in_progress", "done"]


class TicketCreate(BaseModel):
    """Expected JSON body for POST /tickets."""

    # `...` (Ellipsis) inside Field(...) explicitly marks `title` as REQUIRED (no default).
    title: str = Field(..., min_length=1, max_length=120)
    # Optional field: defaults to empty string "" if caller omits `description`.
    description: str = Field(default="", max_length=500)
    # Optional field: defaults to "medium".
    priority: Priority = "medium"


class TicketUpdate(BaseModel):
    """Expected JSON body for PATCH /tickets/{ticket_id}."""

    # `| None = None` makes both fields optional so the caller can update only status,
    # only priority, or both at once.
    status: Status | None = None
    priority: Priority | None = None


class TicketOut(BaseModel):
    """Exact JSON shape returned by the API for every ticket."""

    id: int
    title: str
    description: str
    priority: Priority
    status: Status
    created_at: str
