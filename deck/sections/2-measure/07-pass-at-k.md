---
layout: diagram
title: "Succeed once, or succeed every time?"
diagram: pass-at-k.svg
nodes: [nondeterminism-and-variance, agent-task-success-evals]
---
tau-bench found pass^8 below 25% in its retail domain: agents that usually work are not yet reliable.

## Notes
Same task, two very different stories. pass@k asks whether at least one of k attempts succeeds, which is right when a person picks the best suggestion. pass^k asks whether all k succeed, which is right when the system acts on its own. Anthropic's example: 75% per trial is about 42% at pass^3. The curves assume independent trials; for real reporting of pass@k, use the unbiased estimator from the Codex paper rather than 1 − (1 − p)^k.

## Sources
- [Chen et al. 2021](https://arxiv.org/abs/2107.03374)
- [Yao et al. 2024, tau-bench](https://arxiv.org/abs/2406.12045)
- [Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
