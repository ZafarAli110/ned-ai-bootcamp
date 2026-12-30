"""Week 5 Sunday · Which line actually asks for an answer?

Run from the repository root
    python week5/day2/01_langchain/04_prompt_and_reply.py

Read lesson.py first. This file still needs no provider, key or network.
"""

from langchain_core.messages import AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from lesson import MESSAGE, RULE, replay

# A template names the places we will fill later. Human is the user role.
prompt = ChatPromptTemplate.from_messages([
    ("system", RULE),
    ("human", "{message}"),
])


def demo_1():
    """Compare a missing slot with literal braces inside a provided value."""
    # invoke runs a step with its input. Here it turns a dictionary into messages.
    prepared = prompt.invoke({"message": "My {order} is cold."})
    print(prepared.messages[1].content)
    try:
        prompt.invoke({})
    except KeyError:
        print("No message supplied. The model has not been called.")


def replay_chat(prepared):
    """Give the saved text the same outer shape as a chat model's reply."""
    # The last entry is our customer's message. Reuse the plain Python fixture.
    text = prepared.messages[-1].content
    return AIMessage(content=replay([{"content": text}]))


def demo_2():
    """Wrap a Python function as one LangChain step and inspect its result."""
    # A runnable is a component we can call with invoke. RunnableLambda gives
    # our ordinary function that interface without changing what it does.
    chat_model = RunnableLambda(replay_chat)
    prepared = prompt.invoke({"message": MESSAGE})
    answer = chat_model.invoke(prepared)
    print("Outer object", type(answer).__name__)
    print("Inner text", answer.content)


if __name__ == "__main__":
    demo_1()
    demo_2()
