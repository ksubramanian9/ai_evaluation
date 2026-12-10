---
layout: diagram-bullets
title: "Error analysis is the core skill"
diagram: error-analysis.svg
nodes: [error-analysis]
chapter: 3
status: draft
---
- Read traces one by one and note what went wrong, in your own words
- Group the notes into a small set of failure modes
- Count each mode; frequency and severity pick what to fix first
- Stop when new traces stop showing new modes (saturation)

## Notes
The counts on the right are made up, but the shape is typical: a few modes account for most failures. The method borrows open and axial coding from qualitative research.

Reading prompt: ch. 3, the book's step-by-step procedure, recommended sample sizes, and its worked example.

## Sources
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- practitioner: [Husain, Your AI product needs evals](https://hamel.dev/blog/posts/evals/)
- [Shankar et al. 2024, Who Validates the Validators?](https://arxiv.org/abs/2404.12272)
