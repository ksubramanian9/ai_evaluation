---
layout: diagram-bullets
title: "Four parts, one loop"
diagram: ami-loop.svg
nodes: [evaluation-mindset]
status: draft
---
The book is organised around one lifecycle: analyze, measure, improve.
- **Part I, Foundations**: why evals, and the LLM basics they rest on
- **Part II, Analyze**: read traces and name the failures
- **Part III, Measure**: an evaluator per failure, for chats, RAG and agents
- **Part IV, Production**: CI, review tools, trace analysis and fixes

## Notes
The structure of the book is the structure of the method. Analysis comes before measurement on purpose: you can't choose good metrics until you know how your system fails. Part IV closes the loop, because production traffic is where new failures show up.

Reading prompt: check the book's own wording for the lifecycle in the introduction and the part openers.

## Sources
- [Shankar & Husain, Evals for AI Engineers (contents)](https://www.oreilly.com/library/view/evals-for-ai/9798341660717/)
