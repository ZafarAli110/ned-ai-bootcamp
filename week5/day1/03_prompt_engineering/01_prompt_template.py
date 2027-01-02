"""Purpose: Explain why keyword checks fail and test unseen complaints with a LangChain ChatPromptTemplate.

Run from the repository root:
    python week5/day1/03_prompt_engineering/01_prompt_template.py           # Local Qwen (default)
    python week5/day1/03_prompt_engineering/01_prompt_template.py --gemini  # Gemini API
    python week5/day1/03_prompt_engineering/01_prompt_template.py --preview # print only, no call
"""

import sys
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate

# Why LangChain here? It wraps repeatable LLM steps into reusable building blocks that link with "|".
# ChatPromptTemplate beats raw Python f-strings / .format() because:
#   1. It builds the full [system, user] message list as one reusable object.
#   2. It treats literal {braces} inside customer complaints as plain text (no KeyError crash).
#   3. It connects straight to a chat model with "|": chain = PROMPT | chat.
RULE = (
    "Return yes only for an affirmative refund request. Else return no.\n"
    'Example: "Order #0912 came late. Please refund me." => yes\n'
    'Example: "Order #0912 came late. Please do not refund me." => no'
)

# "human" is LangChain's name for the "user" role.
# {message} is a named placeholder slot (like ${message} in TypeScript template literals).
# Calling PROMPT.invoke({"message": text}) replaces {message} with text inside <message>...</message>.
PROMPT = ChatPromptTemplate.from_messages([
    ("system", RULE),
    ("human", "<message>\n{message}\n</message>"),
])

# Test on UNSEEN complaints, never on the same #0912 sentences already shown inside RULE.
# Notice the keyword trap flips both ways:
#   - Case 1 says "money back" (no word "refund", real answer is yes).
#   - Case 2 says "do not want a refund" (contains "refund", real answer is no).
MESSAGES = [
    "Order #4821 came 45 minutes late. I want my money back.",
    "Order #0071 came 45 minutes late. I do not want a refund.",
]


def main():
    """Show the keyword trap, preview how {message} fills in, and optionally call a live model."""
    print('Task: Answer "Is the customer requesting a refund?" (yes or no only)\n')
    for text in MESSAGES:
        keyword_hit = "refund" in text.lower()
        print(f"Message: {text}")
        print(f'  Plain Python ("refund" in text): {keyword_hit}')

    # .invoke() does NOT call the model yet; it fills {message} and returns the [system, human] message list.
    preview = PROMPT.invoke({"message": MESSAGES[1]})
    print("\n--- Messages built by ChatPromptTemplate (no model call yet) ---")
    print("[system]\n" + preview.messages[0].content)
    print("\n[human / user]\n" + preview.messages[1].content)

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
    # The pipe "|" passes the rendered [system, user] messages directly to the model.
    chain = PROMPT | chat
    print('\nQuestion: "Is the customer requesting a refund?"')
    try:
        for text in MESSAGES:
            keyword_hit = "refund" in text.lower()
            answer = chain.invoke({"message": text}).content.strip()
            print(f"\n[{text}]")
            print(f'  Plain Python ("refund" in text): {keyword_hit}  |  LLM reply: {answer}')
    except APIError as error:
        raise SystemExit(unreachable_message(provider, True, str(getattr(error, "status_code", "unreachable")))) from None


if __name__ == "__main__":
    main()
