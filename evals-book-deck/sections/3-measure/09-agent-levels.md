---
layout: bullets
title: "Three levels of agent evaluation"
nodes: [agent-task-success-evals, agent-trajectory-evals, tool-use-evals]
chapter: 8
status: draft
---
- **Outcome**: did the task succeed? Judge the final state, not the final message
- **Trajectory**: were the steps sensible, or did it loop, backtrack or skip?
- **Step**: right tool, right arguments, and a correct reading of the result
- Start with outcomes; drop to steps to diagnose

## Notes
tau-bench checks the database state after the conversation, not what the agent claims it did. Step-level checks are where code-based evaluators shine: tool names and arguments are structured.

Reading prompt: ch. 8, the book's levels of agent evaluation and its examples.

## Sources
- [Yao et al. 2024, tau-bench](https://arxiv.org/abs/2406.12045)
- practitioner: [Husain & Shankar, FAQ: evaluating agentic workflows](https://hamel.dev/blog/posts/evals-faq/how-do-i-evaluate-agentic-workflows.html)
