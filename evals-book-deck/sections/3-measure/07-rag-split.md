---
layout: diagram-bullets
title: "Evaluate retrieval and generation separately"
diagram: rag-split.svg
nodes: [rag-retrieval-evals, rag-generation-evals, rag-end-to-end-evals]
chapter: 7
status: draft
---
- A wrong answer can come from a missing chunk or a misread one; the fixes differ
- Retrieval: standard ranking metrics against labelled query-to-chunk pairs
- Generation: binary judges for faithfulness and relevance
- Then check end to end on real questions

## Notes
Component metrics tell you where to fix; the end-to-end check tells you whether users are better off. Treat RAG generation judges like any other judge: align them with labels first.

Reading prompt: ch. 7, the book's retrieval metrics and its recommended generation failure modes.

## Sources
- [Es et al. 2023, RAGAS](https://arxiv.org/abs/2309.15217)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
