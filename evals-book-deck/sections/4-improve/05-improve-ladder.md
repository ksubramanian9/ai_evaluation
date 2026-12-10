---
layout: diagram-bullets
title: "Fix the cheapest way first"
diagram: improve-ladder.svg
nodes: [eval-driven-development, prompt-versioning-and-change-management, model-upgrade-and-migration]
chapter: 12
status: draft
---
- Specification failures: clarify the prompt, add examples, constrain the output
- Then restructure: split the task, move deterministic logic into code
- Generalization failures may need better retrieval, tools or a different model
- Fine-tune last, and only with evals that prove it helped

## Notes
The gulfs from chapter 1 return here as a guide to fixes. Each rung costs more and risks more, so climb only when the cheaper rung didn't move the failure rate.

Reading prompt: ch. 12, the book's list and order of improvement strategies.

## Sources
- [Shankar et al. 2025, DocWrangler](https://arxiv.org/abs/2504.14764)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
