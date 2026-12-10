---
layout: diagram-bullets
title: "Align the judge with human labels"
diagram: judge-alignment.svg
nodes: [llm-as-judge, judge-bias-and-calibration, data-splits-and-leakage]
chapter: 5
status: draft
---
- Split labelled traces into train, dev and test sets
- Iterate on the prompt using dev only; read every disagreement
- Report TPR and TNR, not accuracy: failures are usually rare
- Use the test set once, for the final numbers

## Notes
Accuracy is misleading when 90% of traces pass: a judge that always says 'pass' scores 90%. TPR and TNR show whether it catches failures and lets real passes through. This is the same train/dev/test discipline as in ML, applied to a prompt.

Reading prompt: ch. 5, the book's split proportions, label counts, and target TPR/TNR.

## Sources
- [Shankar et al. 2024, Who Validates the Validators?](https://arxiv.org/abs/2404.12272)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
