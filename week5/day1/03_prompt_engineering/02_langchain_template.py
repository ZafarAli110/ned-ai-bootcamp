"""Week 5 · Which step actually contacts the model?

Run from the repository root
    python week5/day1/03_prompt_engineering/02_langchain_template.py

Use --live to send the two rendered prompts. The default just prepares them.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from openai import APIError

RULE = "Return yes only for a refund request. Else return no."
TEMPLATE = "Customer text: {message}"
# LangChain calls the user's role human. The system message carries our rule.
PROMPT = ChatPromptTemplate.from_messages([("system", RULE), ("human", TEMPLATE)])
MESSAGES = ["Please do not refund me.", "Please refund me."]


def demo_1():
    """Fill the same named slot in ordinary Python and in a chat template."""
    for message in MESSAGES:
        plain = TEMPLATE.format(message=message)
        # invoke runs this component. The template returns prepared messages.
        prepared = PROMPT.invoke({"message": message})
        print(prepared.messages[0].content)
        print(prepared.messages[1].content)
        print("Same words?", plain == prepared.messages[1].content)


def live():
    """Add a model wrapper after the template and read the response text."""
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    chat = ChatOpenAI(
        model=os.environ["MODEL_NAME"], base_url=os.environ["MODEL_URL"],
        api_key=os.environ["MODEL_KEY"], temperature=0, max_retries=0, timeout=45,
    )
    # The pipe hands the filled messages to the model. Only now do we send them.
    chain = PROMPT | chat
    for message in MESSAGES:
        answer = chain.invoke({"message": message})
        print(message, "Live reply", answer.content)
        # Read the actual reply. A fluent answer might still disobey our format.


if __name__ == "__main__":
    demo_1()
    if "--live" in sys.argv:
        try:
            live()
        except KeyError as error:
            raise SystemExit(f"Missing {error}. See week5/.env.example.") from None
        except APIError:
            raise SystemExit("Model call failed. Check the server, settings and access.") from None
