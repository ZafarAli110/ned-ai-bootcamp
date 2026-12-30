# Lab 10 · Catch a regression

12:30 PM to 12:45 PM. A regression is behavior that worked before and now fails. In the morning folder run `python -m pytest -q test_api.py`. The test client sends requests in memory.

1. Predict each assertion in [test_api.py](test_api.py). The mock stands in for the chain and counts calls. Why is checking 422 alone insufficient?
2. In your practice copy of api.py temporarily set the returned order_id to "71" after the evidence check. Read the first failing assertion.
3. Restore the source and run both tests again. Write a third test that supplies another nonblank input. Expect the classroom replay to reject it.
4. Separately read one live or recorded summary. Grade correctness, relevance, completeness, format and safety. Accept faithful paraphrases.

12:45 PM to 1:00 PM. Run `python 02_mini_evaluation.py`. Compare the same five cases twice. Which case changed? Which failure repeated? Turn one failure into a future regression test. Explain why seven passes in ten attempts cannot establish general reliability. Freeze one input for the team to see only after its prompt is chosen.
