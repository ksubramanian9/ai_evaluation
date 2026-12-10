---
layout: diagram-bullets
title: "Evaluators in CI and in production"
diagram: ci-online.svg
nodes: [ci-eval-gates, production-evals-with-judges, feedback-loop-to-datasets]
chapter: 9
status: draft
---
- CI: run code checks and aligned judges on a fixed reference set for every change
- Keep the CI set small and fast; cost and flakiness grow with it
- Production: run the same evaluators asynchronously on sampled traces
- Production failures go back into error analysis and the reference set

## Notes
Same evaluators, two places. In CI they gate known regressions; in production they reveal drift and new failure modes. The dashed arrow is the part that keeps the reference set honest.

Reading prompt: ch. 9, the book's CI setup, thresholds, and how it handles nondeterministic results in CI.

## Sources
- [Breck et al., The ML Test Score](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
