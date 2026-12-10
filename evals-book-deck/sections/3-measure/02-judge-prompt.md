---
layout: bullets
title: "Anatomy of a judge prompt"
nodes: [llm-as-judge]
chapter: 5
status: draft
---
- The task, and the one criterion being judged
- Precise definitions of pass and fail, including edge cases
- A few labelled examples, taken from the training split only
- Structured output: a short critique first, then the verdict

## Notes
Examples are the most powerful part of a judge prompt and the easiest way to leak test data, which is why they come from a separate split (next slide). Critique-before-verdict is also Anthropic's guidance.

Reading prompt: ch. 5, the book's judge prompt template and its worked example.

## Sources
- [Anthropic, Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
