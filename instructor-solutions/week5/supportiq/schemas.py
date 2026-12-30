"""Instructor reference · Define the input and the two stages of the answer."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool


class Complaint(BaseModel):
    """Reject a blank or unexpectedly shaped submission before calling a model."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    message: str = Field(min_length=1, max_length=2000)


class Ticket(BaseModel):
    """Only these four fields may come from the provider."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    order_id: str | None = Field(pattern=r"^[0-9]+$")
    category: Literal["delivery", "food_quality", "other"]
    refund_requested: StrictBool
    summary: str = Field(min_length=1, max_length=400)


class Response(Ticket):
    """Add the review decision after checking the evidence."""

    requires_human_review: StrictBool
