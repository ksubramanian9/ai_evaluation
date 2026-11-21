---
layout: diagram
title: "An eval gate in CI"
diagram: ci-gate.svg
nodes: [ci-eval-gates, baselines-and-thresholds, regression-testing]
---
Gate on the difference from the baseline and its interval, not on a single number.

## Notes
Tools such as promptfoo run evals on pull requests that touch prompt files, with pass-rate thresholds, caching and JUnit output. Three things make the gate trustworthy. Compare against the current baseline, on the same items, with an interval, as in Measure. Make the cache key cover every input, or you'll get stale passes. And keep test data and model responses out of CI logs. A "review" outcome lets a human decide the borderline cases instead of forcing a hard pass or fail.

## Sources
- practitioner: [promptfoo, CI/CD docs](https://www.promptfoo.dev/docs/integrations/ci-cd/)
- [Breck et al. 2017, ML Test Score](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/)
- [Miller 2024](https://arxiv.org/abs/2411.00640)
