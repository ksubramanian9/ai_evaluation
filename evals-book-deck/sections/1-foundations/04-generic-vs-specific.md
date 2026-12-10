---
layout: two-column
title: "Generic metrics vs your own failure modes"
nodes: [metric-selection, error-analysis]
chapter: 1
status: draft
---
Start from what breaks, not from a catalogue of metrics.
### Generic metrics
- Off-the-shelf "helpfulness" or "faithfulness" scores
- Easy to adopt, hard to act on
- Often disagree with your own judgement
- Say a number moved, not why
### Application-specific evals
- One check per observed failure mode
- Defined by someone who knows the domain
- Pass or fail, so a fail points at a fix
- Checked against your own labels

## Notes
Generic metrics aren't useless, but they're a poor starting point: a 0.72 faithfulness score doesn't tell you what to change. Shankar et al. found that even LLM evaluators need validating against human judgement for the specific task.

Reading prompt: ch. 1, does the book name specific generic metrics to avoid, and what it recommends instead?

## Sources
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- [Shankar et al. 2024, Who Validates the Validators?](https://arxiv.org/abs/2404.12272)
