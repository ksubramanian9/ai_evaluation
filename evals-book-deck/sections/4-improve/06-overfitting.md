---
layout: bullets
title: "Don't overfit to your evals"
nodes: [contamination-and-leakage, feedback-loop-to-datasets]
chapter: 12
status: draft
---
- An evaluator is a proxy; passing it is not the same as being good
- Keep a held-out set you never tune against
- Keep reading fresh traces: new failure modes appear as usage changes
- Retire evaluators that never fail; add ones for what you see now

## Notes
Every eval set gets stale and every metric can be gamed by enough prompt iteration. The defence is the loop itself: keep analysing new data.

Reading prompt: ch. 12, the book's warnings about optimising against evals.

## Sources
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- [Shankar et al. 2024, Who Validates the Validators?](https://arxiv.org/abs/2404.12272)
