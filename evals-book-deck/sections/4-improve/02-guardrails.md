---
layout: two-column
title: "Guardrails are not evaluators"
nodes: [runtime-guardrails]
chapter: 9
status: draft
---
### Guardrails
- Run inline, before the user sees the output
- Must be fast and cheap
- Block, retry or fall back
- Tuned to avoid false alarms
### Evaluators
- Run afterwards, often on a sample
- Can be slower and more thorough
- Measure and alert; never block a user
- Tuned for trustworthy rates

## Notes
The same check can serve both roles, but the trade-offs differ: a guardrail that fires wrongly blocks real users, so it must be precise and fast. Llama Guard is an example of a model built for the guardrail role.

Reading prompt: ch. 9, how the book draws this line.

## Sources
- [Inan et al. 2023, Llama Guard](https://arxiv.org/abs/2312.06674)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
