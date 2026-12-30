"""Week 5 Sunday · Does the chain give us the same ticket?

Run from the repository root
    python week5/day2/01_langchain/05_mini_chain.py

Predict each output type. Then remove the parser for the first part of Lab 7.
"""

import json

from langchain_core.exceptions import OutputParserException
from langchain_core.messages import AIMessage
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from pydantic import ValidationError

from lesson import MESSAGE, RAW, RULE, Ticket, check, replay


def replay_chat(prepared):
    """Return a saved assistant message for ticket C."""
    customer = prepared.messages[-1].content
    return AIMessage(content=replay([{"content": customer}]))


# A parser reads the message content and turns it into a checked Ticket.
prompt = ChatPromptTemplate.from_messages([("system", RULE), ("human", "{message}")])
chat_model = RunnableLambda(replay_chat)
parser = PydanticOutputParser(pydantic_object=Ticket)


def demo_1():
    """Compare two implementations with the same text and the same evidence."""
    request = [{"role": "system", "content": RULE},
               {"role": "user", "content": MESSAGE}]
    direct = Ticket.model_validate_json(replay(request))

    # Read left to right. Each pipe gives the next step the previous output.
    chain = prompt | chat_model | parser
    result = chain.invoke({"message": MESSAGE})
    print("Same ticket?", result == direct)
    print("ID", result.order_id, "Needs review?", check(MESSAGE, result))
    # A provider that already returns a Ticket skips the text parser.
    # Both paths still need the comparison with the original source.


def demo_2():
    """Remove a field while keeping the JSON readable and compare the failures."""
    record = json.loads(RAW)
    del record["category"]
    broken = json.dumps(record)
    try:
        Ticket.model_validate_json(broken)
    except ValidationError:
        print("Direct path rejected the missing field.")
    try:
        parser.invoke(broken)
    except OutputParserException:
        print("The parser also needs a complete ticket.")
    # TODO Restore the category but change the ID. Which check fails now?


if __name__ == "__main__":
    demo_1()
    demo_2()
