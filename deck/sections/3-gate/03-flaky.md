---
layout: two-column
title: "Flaky, or actually regressed?"
nodes: [flaky-test-management, determinism-control-and-mocking]
---
### Classic flakiness
- Async waits, concurrency, test order
- Network, time and randomness
- Fix the test or its environment
- Mock or replay model calls in logic tests
### New with LLMs
- Up to 15% accuracy swing between runs
- Server load changes numerics at temperature 0
- Repeat runs and compare with intervals
- Never rerun failures until they pass

## Notes
Luo et al.'s study of flaky tests in Apache projects found async waits, concurrency and test-order dependence as the top causes; all of those still apply. LLMs add variance in the output itself, and Thinking Machines traced part of it to batch sizes changing GPU numerics. The rule: logic tests must be deterministic, so mock or record the model. Behaviour tests are statistical, so run them several times and judge them with intervals. Rerunning a red test until it goes green is how real regressions ship.

## Sources
- [Luo et al. 2014](https://huang.isis.vanderbilt.edu/cs8395/paper/flakytest.pdf)
- [Atil et al. 2024](https://arxiv.org/abs/2408.04667)
- practitioner: [Thinking Machines 2025](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
