---
layout: diagram-bullets
title: "A score is an estimate: report the interval"
diagram: confidence-intervals.svg
nodes: [confidence-intervals-for-evals, statistical-inference]
---
- Under a few hundred items, textbook (CLT) intervals understate uncertainty; use Wilson intervals
- Compare models on the same items with a paired test: at correlation 0.5 it cuts variance by a third
- Grouped questions need clustered errors: over 3× the naive estimate on DROP
- 14 of 24 assessed benchmarks ran no repeated evaluations and reported no significance

## Notes
The chart uses illustrative numbers, but the interval width is real arithmetic: at 400 items and about 70% accuracy, a 95% interval is roughly plus or minus 4.5 points. So "71.2 versus 70.5" is not a finding. Pairing helps: because both models answer the same questions, per-question differences are far less noisy than the two scores separately, as Miller shows. Bowyer et al. show the usual formula breaks down on small sets. Reuel et al.'s BetterBench found most benchmarks don't report uncertainty at all, so don't assume the numbers you're given include it.

## Sources
- [Bowyer et al. 2025](https://arxiv.org/abs/2503.01747)
- [Miller 2024](https://arxiv.org/abs/2411.00640)
- [Reuel et al. 2024](https://arxiv.org/abs/2411.12990)
