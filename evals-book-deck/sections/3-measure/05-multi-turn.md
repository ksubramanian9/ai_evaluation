---
layout: diagram-bullets
title: "Evaluating conversations"
diagram: multi-turn.svg
nodes: [conversational-evals]
chapter: 6
status: draft
---
- Judge the whole session first: did the user get what they needed?
- Then find the first turn that went wrong; later errors are often knock-on effects
- If the failure doesn't need the history, reproduce it as a single-turn test
- Memory and consistency failures need multi-turn tests

## Notes
Single-turn tests are cheaper, more stable and easier to debug, so convert whenever you can. Keep multi-turn tests for failures that only exist in context.

Reading prompt: ch. 6, the book's session-level versus turn-level guidance and its taxonomy of conversation failures.

## Sources
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
