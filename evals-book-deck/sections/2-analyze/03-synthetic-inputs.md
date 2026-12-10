---
layout: diagram-bullets
title: "Synthetic inputs with deliberate coverage"
diagram: synthetic-tuples.svg
nodes: [synthetic-data-generation, coverage-and-slicing]
chapter: 3
status: draft
---
- Choose dimensions where you expect behaviour to differ
- Combine values into tuples; drop impossible ones, keep the risky ones
- Have an LLM write a natural query for each tuple, as a separate step
- Generate inputs only; the system under test makes the outputs

## Notes
Asking an LLM for '50 test queries' gives 50 similar ones. Choosing dimensions first makes coverage a decision. Writing the query in a second step keeps the wording natural.

Reading prompt: ch. 3, the book's procedure for synthetic data, its example dimensions, and how many tuples it suggests.

## Sources
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
