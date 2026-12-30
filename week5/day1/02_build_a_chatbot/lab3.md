# Lab 3 · Repair the second turn

12:30 PM to 1:00 PM. Read the [history example](03_conversation_history.py) before opening a blank file named client.py.

1. Trace the first choice of the [single request](01_first_request.py). Predict which field contains the reply. Complete the two TODOs in practice() in the history example and uncomment its call.
2. Send or print “Which order?” by itself. Then start a separate list with “My order is #4821.” Keep the system instruction fixed.
3. # TODO Append an assistant message containing the first reply. # TODO Append the second user question. Compare what each request actually contains.
4. Repeat from scratch with a fresh fictional number. Save both lists and compare input tokens if available.
5. Run the [chatbot](05_mini_chatbot.py). With live access type /new between customers. Which facts disappeared?

Record a short SupportIQ brief. Name the input, four expected fields and two prohibited behaviors. Explain how you would tell an unsupported guess from a fact.
