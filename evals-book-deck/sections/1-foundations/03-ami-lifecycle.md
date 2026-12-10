---
layout: diagram-bullets
title: "Analyze, measure, improve"
diagram: ami-loop.svg
nodes: [eval-driven-development, error-analysis]
chapter: 1
status: draft
---
- **Analyze**: read traces and build a taxonomy of failure modes
- **Measure**: an evaluator for each important mode, checked against human labels
- **Improve**: fix the biggest failures, then measure again
- Restart the loop on every change to prompts, models or data

## Notes
This is the spine of the book and the reason Parts II to IV are ordered as they are. The common mistake is to start at Measure, with metrics chosen before anyone has looked at outputs.

Reading prompt: ch. 1, how the book introduces the lifecycle, and what it says about where teams usually start.

## Sources
- [Shankar & Husain, Evals for AI Engineers (parts)](https://www.oreilly.com/library/view/evals-for-ai/9798341660717/)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
