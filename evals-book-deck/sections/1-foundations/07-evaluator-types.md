---
layout: two-column
title: "Two kinds of evaluator"
nodes: [programmatic-checks, llm-as-judge]
chapter: 2
status: draft
---
Use code wherever the failure can be checked objectively.
### Code-based
- Assertions, regex, schema checks, running the output
- Cheap, fast and deterministic
- For example: valid JSON, SQL that runs, a required field
- Can't judge tone, relevance or reasoning
### LLM-as-judge
- An LLM grades against one written criterion
- For subjective or semantic failures
- Costs money and can be wrong
- Must agree with human labels before you trust it

## Notes
This split recurs in every later chapter. Zheng et al. showed strong judges can agree with people about as often as people agree with each other, but only on their benchmark; yours needs its own check (chapter 5).

Reading prompt: ch. 2, the book's taxonomy of evaluators (reference-based or reference-free? code or judge?).

## Sources
- [Zheng et al. 2023](https://arxiv.org/abs/2306.05685)
- [Anthropic, Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
