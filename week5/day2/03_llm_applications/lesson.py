"""Replay C in the web lesson without needing a provider.

Run from the repository root
    python week5/day2/03_llm_applications/lesson.py

This short file combines the steps from lesson.py and 05_mini_chain.py in
the first section. Keeping it here lets the API folder run on its own.
"""

import re
from typing import Literal

from langchain_core.messages import AIMessage
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel, ConfigDict, Field, StrictBool

MESSAGE = "Order #0071 came 45 minutes late. I do not want a refund."
RAW = ('{"order_id":"0071","category":"delivery","refund_requested":false,'
       '"summary":"45 minutes late. No refund wanted."}')


class Ticket(BaseModel):
    """Specify the four generated fields before the service adds its own flag."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    order_id: str | None = Field(pattern=r"^[0-9]+$")
    category: Literal["delivery", "food_quality", "other"]
    refund_requested: StrictBool
    summary: str = Field(min_length=1)


def check(source, draft):
    """Verify the source and compute the shop's review decision."""
    ids = re.findall(r"#([0-9]+)", source)
    claimed = []
    if draft.order_id is not None:
        claimed.append(draft.order_id)
    if ids != claimed:
        raise ValueError("Check the order number")
    return draft.refund_requested or draft.order_id is None


def replay(prepared):
    """Stand in for a chat model for exactly one classroom input."""
    if prepared.messages[-1].content != MESSAGE:
        raise ValueError("Use ticket C for this recording.")
    return AIMessage(content=RAW)


prompt = ChatPromptTemplate.from_messages([
    ("system", "Draft a ticket using only the customer message."),
    ("human", "{message}"),
])
chain = prompt | RunnableLambda(replay) | PydanticOutputParser(pydantic_object=Ticket)

# Importing this module creates the chain. Only running the file starts the demo.
if __name__ == "__main__":
    draft = chain.invoke({"message": MESSAGE})
    print(draft)
    print("Needs review?", check(MESSAGE, draft))
