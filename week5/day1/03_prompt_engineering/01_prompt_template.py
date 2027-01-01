"""Purpose: Beat the keyword trap with few-shot examples and a LangChain ChatPromptTemplate.

Run from the repository root:
    python week5/day1/03_prompt_engineering/01_prompt_template.py           # Local Qwen (default)
    python week5/day1/03_prompt_engineering/01_prompt_template.py --gemini  # Gemini API
    python week5/day1/03_prompt_engineering/01_prompt_template.py --preview # print only, no call
"""

import sys
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate

RULE = (
    "Return yes only for an affirmative refund request. Else return no.\n"
    'Example: "Order #0912 came late. Please refund me." => yes\n'
    'Example: "Order #0912 came late. Please do not refund me." => no'
)
# Delimiters keep untrusted customer text separate from the system rule.
PROMPT = ChatPromptTemplate.from_messages([("system", RULE), ("human", "<message>\n{message}\n</message>")])
MESSAGES = ["Order #0912 came late. Please refund me.", "Order #0912 came late. Please do not refund me."]


def main():
    """Show why keyword search fails, render the template, and optionally call a live model."""
    for text in MESSAGES:
        print(f"contains 'refund'? {'refund' in text.lower()} | {text}")
    print("\nRendered user message:\n" + PROMPT.invoke({"message": MESSAGES[1]}).messages[1].content)

    if "--preview" in sys.argv:
        return

    from langchain_openai import ChatOpenAI
    from openai import APIError

    # Python only searches folders in sys.path; add week5/ (two folders up) for model_settings.py.
    week5_dir = Path(__file__).resolve().parents[2]
    if str(week5_dir) not in sys.path:
        sys.path.insert(0, str(week5_dir))
    from model_settings import connection, unreachable_message

    settings = connection()
    provider = "gemini" if "--gemini" in sys.argv else "local"
    chat = ChatOpenAI(
        model=settings["MODEL_NAME"], base_url=settings["MODEL_URL"],
        api_key=settings["MODEL_KEY"], temperature=0, max_retries=0, timeout=45,
    )
    chain = PROMPT | chat
    try:
        for text in MESSAGES:
            print(f"\n[{text}]\n  -> {chain.invoke({'message': text}).content}")
    except APIError as error:
        raise SystemExit(unreachable_message(provider, True, str(getattr(error, "status_code", "unreachable")))) from None


if __name__ == "__main__":
    main()
