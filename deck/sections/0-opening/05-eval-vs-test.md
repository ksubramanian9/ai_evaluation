---
layout: two-column
title: "Two questions, one loop"
claims: false
---
You need both: evals tell you where quality is, tests stop it sliding back.
### Evaluation: how good is it?
- A score over a sample, with an interval
- Graded by rubrics, judges and people
- Compares versions, prompts and models
- Answers "is it ready?"
### Testing: is it broken?
- Pass or fail on specific cases
- Graded by code wherever possible
- Runs on every change, in CI
- Answers "can this change ship?"

## Notes
This distinction is the frame for the whole deck. Evaluation is statistical quality measurement; testing is pass/fail engineering checks. They use different tools but feed each other: a failure an eval finds becomes a regression test, and a test that keeps flaking is often an eval in disguise. Keep both in one lifecycle and they stop competing for attention.
