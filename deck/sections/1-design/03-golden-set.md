---
layout: diagram
title: "What goes into a golden dataset"
diagram: golden-set.svg
nodes: [golden-datasets, eval-dataset-versioning]
---
Start with 20–50 cases from real failures, mirror real traffic, and include what should not happen.

## Notes
Anthropic's advice for a first agent eval set is 20 to 50 tasks drawn from real failures, not hundreds of invented ones. OpenAI lists production data, expert-written references, synthetic data and historical logs as sources. Two common mistakes: a one-sided set that only tests when a behaviour should happen, which rewards overdoing it; and a set that doesn't look like production traffic. The proportions in the diagram are illustrative. Version the set like code, so a score always says which version it was measured on.

## Sources
- [Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
- [Anthropic, Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
