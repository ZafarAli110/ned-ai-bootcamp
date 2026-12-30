"""Start with the form message. Add the ticket and response rules here."""

from pydantic import BaseModel


class Complaint(BaseModel):
    """Hold the customer's input before any model call."""

    # TODO Strip surrounding spaces and reject the empty result before inference.
    message: str


class Ticket(BaseModel):
    """Describe only the fields the model may generate."""

    # TODO Replace this practice type and add the other three required fields.
    # Preserve leading zeros, allow a missing number and forbid extra actions.
    order_id: str


class Response(Ticket):
    """Add a field calculated by our own Python code."""

    # TODO Declare the boolean that tells the clerk whether review is required.
    pass
