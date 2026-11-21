---
layout: diagram-bullets
title: "Write the eval before the feature works"
diagram: capability-regression.svg
nodes: [eval-driven-development]
---
- Evaluate early and often; "vibe-based" checking is an anti-pattern
- Write evals for capabilities you plan, then iterate until you clear the bar
- When a capability eval saturates, promote it to the regression suite
- Read transcripts: grader bugs are often mistaken for model failures

## Notes
This is test-driven development adapted to probabilistic systems. OpenAI's guide names it eval-driven development. Anthropic's agent-evals guidance adds the two-stage idea in the diagram: capability evals are hills to climb, and once one passes reliably it stops telling you anything new, so it moves into the regression suite where its job is to stay green. And if a task scores near zero, suspect the task or the grader before the model.

## Sources
- [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
