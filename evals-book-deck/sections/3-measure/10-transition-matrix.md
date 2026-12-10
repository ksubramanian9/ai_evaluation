---
layout: diagram-bullets
title: "Where agents break: transition failure matrices"
diagram: transition-matrix.svg
nodes: [agent-trajectory-evals]
chapter: 8
status: draft
---
- In error analysis, record the last state that succeeded and the first that failed
- Count those pairs in a matrix over the agent's states
- The darkest cells show where to look first
- Lay out the states to match your own agent's workflow

## Notes
The authors' FAQ uses a text-to-SQL agent where generated SQL that fails to execute is the biggest cell. The other counts here are illustrative.

Reading prompt: ch. 8, the book's version of the matrix and its worked example.

## Sources
- practitioner: [Husain & Shankar, FAQ: evaluating agentic workflows](https://hamel.dev/blog/posts/evals-faq/how-do-i-evaluate-agentic-workflows.html)
