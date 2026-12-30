# 3 · Which instructions help?

Use [the keyword trap](01_prompt_parts.py) first. A prompt tells a model what to do. Zero-shot prompting gives instructions without demonstrations. Few-shot prompting adds examples. Compare [V1](v1.txt) with [V2](v2.txt).

[The template](02_langchain_template.py) fills a named space in a message. A LangChain chat wrapper offers a common interface to a model. A chain passes the output of one step to the next. Sunday adds a parser to this sequence. Complete [Lab 4](lab4.md).

[Untrusted text](03_untrusted_text.py) shows a prompt injection, a customer instruction trying to override the program. Separate roles and markers help readability. The application withholds payment authority and private records. Grounding means restricting claims to supplied evidence.

[Compare both versions](04_mini_prompt_comparison.py) against the same [cases](cases.json). The default writes ten illustrative replies. It deliberately includes wrong answers. A live run issues ten independent requests. In one local run, the model included both symptoms in A but assigned the wrong category. Record what actually happens on your run.

[Grade a reply in the playground](../../../playground/llm/index.html#prompts) · [Lab 5](lab5.md) · [Next section](../04_structured_outputs/README.md)
