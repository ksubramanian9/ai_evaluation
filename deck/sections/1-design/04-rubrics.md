---
layout: two-column
title: "Rubrics that two graders apply the same way"
nodes: [rubric-design]
---
### What a good rubric does
- One criterion per line, with anchored examples
- Pass/fail or pairwise where possible
- Written with domain experts
- Revised after reading real outputs
### Evidence that it matters
- Given a rubric and reference, Prometheus correlated 0.897 with humans
- HealthBench: 262 physicians wrote 48,562 criteria
- OpenAI: pairwise or pass/fail is more reliable
- Rubrics drift as graders read outputs

## Notes
A rubric is what makes a human or a model grader consistent. Prometheus, an open judge model, reached a Pearson correlation of 0.897 with human scores when it was given a custom rubric and a reference answer. HealthBench shows the extreme: conversation-specific rubrics written by physicians. For most teams, the practical step is simpler: binary criteria, each with a pass and a fail example, tested on a few outputs by two people before anyone builds a judge.

## Sources
- [Kim et al. 2023, Prometheus](https://arxiv.org/abs/2310.08491)
- [Arora et al. 2025, HealthBench](https://arxiv.org/abs/2505.08775)
- [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [Shankar et al. 2024](https://arxiv.org/abs/2404.12272)
