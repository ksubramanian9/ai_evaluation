---
layout: diagram-bullets
title: "Programmatic checks: cheap, exact, narrow"
diagram: programmatic-funnel.svg
nodes: [programmatic-checks]
---
- Fast, free to rerun, and reproducible
- Grade code by running it: HumanEval checks functional correctness, not text similarity
- IFEval checks instruction following with 25 verifiable instruction types and no judge
- Sampling moves the score: Codex solved 28.8% of HumanEval with 1 sample, 70.2% with 100

## Notes
Layer your checks. A structured-output feature can guarantee schema adherence, but OpenAI's own docs say your code still has to validate business rules the schema can't express, like a refund not exceeding the order total. For code, run it, in a sandbox with a timeout. And be explicit about how many samples a score used: the same model looks very different at 1 sample and at 100.

## Sources
- [Chen et al. 2021](https://arxiv.org/abs/2107.03374)
- [Zhou et al. 2023](https://arxiv.org/abs/2311.07911)
- [OpenAI, Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
