# Lab 6 · Break one check at a time

4:25 PM to 4:45 PM. B says “My biryani was cold.” Write a JSON draft with the category, missing number, request status and summary. Compare it with [the example](01_json.py).

1. Predict the first failed check. Change one thing at a time, restoring the record before the next change.
2. Remove the last brace. Remove category. Quote the boolean. Invent an order number. Add a field named refund_approved.
3. # TODO Write one pytest test in a new file beside ticket.py. Use a fresh fictional message. Assert that the check rejects the wrong number. Run your test with `python -m pytest` followed by its path.
4. In [the mini-project](04_mini_ticket_checker.py) supply two bad replies and then a good one. How many attempts should the program use?

Bring one accepted record, a failed example and your test to Sunday. Explain why a correct shape cannot guarantee truthful text.
