---
layout: diagram-bullets
title: "Averages hide failures: slice the results"
diagram: slicing.svg
nodes: [coverage-and-slicing]
---
- Held-out accuracy often overestimates real-world performance
- CheckList's capability × test-type grid found critical failures in commercial models
- Teams using it wrote twice as many tests and found about 3× as many bugs
- Report per slice, and check each slice has enough items for a stable estimate

## Notes
The numbers in the chart are illustrative, but the pattern is common: a healthy average built on top of a few failing groups. Decide your slices in Design (language, input length, user type, task type) so the dataset has enough cases in each. Model cards made disaggregated reporting standard for exactly this reason. Small slices have wide intervals, so a slice with 12 items can't tell you much on its own.

## Sources
- [Ribeiro et al. 2020](https://arxiv.org/abs/2005.04118)
- [Mitchell et al. 2019, Model Cards](https://arxiv.org/abs/1810.03993)
- [Miller 2024](https://arxiv.org/abs/2411.00640)
