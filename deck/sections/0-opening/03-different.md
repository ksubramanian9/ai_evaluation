---
layout: bullets
title: "Why AI breaks your testing instincts"
nodes: [evaluation-mindset, nondeterminism-and-variance]
---
- There is often no single right output, so `assert output == expected` stops working
- The same input can give different outputs, even at temperature 0
- A score is an estimate from a sample of questions, so it has error bars
- Small setup changes (prompt format, seeds, decoding) move scores without changing the model
- What counts as "good" shifts once you read real outputs

## Notes
Each of these breaks an assumption that conventional testing relies on. Miller's point is the key one for the rest of the talk: your eval questions are a sample from a larger population, so the score is an estimate, not a fact. Hochlehnert et al. showed that reported gains on reasoning benchmarks move with seeds, decoding settings and even hardware. The last bullet, criteria drift, comes back in a moment.

## Sources
- [Miller 2024](https://arxiv.org/abs/2411.00640)
- [Atil et al. 2024](https://arxiv.org/abs/2408.04667)
- [Hochlehnert et al. 2025](https://arxiv.org/abs/2504.07086)
- [Shankar et al. 2024](https://arxiv.org/abs/2404.12272)
