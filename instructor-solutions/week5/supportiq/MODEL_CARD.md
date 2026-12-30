# SupportIQ · Classroom model card

This exercise drafts fictional delivery tickets for a human clerk. It has no payment, address lookup or scheduling capability. It is unsuitable for customer-facing deployment.

- Default behavior uses deterministic replies for five messages. Optional live tests use Qwen3.5-4B through a local compatible endpoint with prompt v2 and temperature zero.
- The app checks fields, marked order numbers and a few known unsafe patterns. It preserves leading zeros. Missing IDs and affirmative refund requests trigger staff review. No flag grants payment authority.
- The synthetic replay tests cover all five cases, invalid text, extra claims, a wrong or ambiguous ID, provider unavailability, a long rate-limit wait and a timeout. The classroom local run returned the expected IDs, categories and review flags for A through D. E uses a fixed refusal. This small set cannot establish real-world reliability.
- Limitations include narrow English examples, the #digits convention and a small set of phrase checks. The privacy rule recognizes the classroom example, not arbitrary private content. The approval filter can miss paraphrases or flag a negated statement. Compare every summary with the source and escalate any uncertainty.
- Never use real personal information. Hosted settings can send text off the laptop. Log request metadata only. Avoid committing keys, model weights and raw replies. Staff should stop use and add a regression test after a harmful result.
