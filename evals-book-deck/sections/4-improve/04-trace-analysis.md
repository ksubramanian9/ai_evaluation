---
layout: bullets
title: "Analysing traces at scale"
nodes: [coverage-and-slicing, observability-and-tracing]
chapter: 11
status: draft
---
- Slice failure rates by metadata: feature, user segment, model version, tool path
- Cross failure modes with those slices to see where problems concentrate
- Cluster traces to surface failure modes you haven't named yet
- Treat each cluster as a hypothesis, and confirm it by reading traces

## Notes
Once evaluators label traces automatically, ordinary data analysis applies. Slice discovery methods such as Domino find groups where a model underperforms; the same idea works on traces.

Reading prompt: ch. 11, the analyses the book recommends and the tools it uses.

## Sources
- [Eyuboglu et al. 2022, Domino](https://arxiv.org/abs/2203.14960)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
