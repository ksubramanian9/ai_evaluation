---
layout: bullets
title: "Keep evals affordable"
nodes: [eval-cost-management]
---
- Batch APIs cut the cost of offline eval runs by 50%
- Cache the long, repeated part of judge prompts, such as the rubric
- Size eval sets with a power calculation: enough items, not every item
- Cascade judges: a cheap judge first, escalate the unsure cases, and re-validate it against humans
- Run the full suite only when prompts, models or data change

## Notes
Evals that are too expensive get skipped, which is worse than a smaller eval that always runs. Both Anthropic and OpenAI offer batch processing at half price and list evaluations as a use case. Prompt caching makes repeated judge prompts much cheaper. Miller's power analysis tells you how many items you need to detect the difference you care about. FrugalGPT showed cascades can cut cost sharply, though its results were for specific 2023 models; if you switch to a cheaper judge, re-check its agreement with human labels.

## Sources
- [Anthropic, Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing)
- [Anthropic, Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Miller 2024](https://arxiv.org/abs/2411.00640)
- [Chen, Zaharia & Zou 2023, FrugalGPT](https://arxiv.org/abs/2305.05176)
