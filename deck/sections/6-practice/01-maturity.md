---
layout: diagram
title: "Where is your team today?"
diagram: maturity.svg
nodes: [eval-maturity-model]
---
A synthesized model: there is no standard LLM-eval maturity model yet. This one borrows from MLOps levels and the NIST AI RMF.

## Notes
Be clear with the audience that this ladder is a synthesis, not an industry standard. It borrows the shape of Google Cloud's MLOps levels (manual, automated pipelines, CI/CD) and the evidence NIST's AI Risk Management Framework asks for: documented test sets and metrics, monitoring plans, and a review of whether the evaluation itself works. Most teams are at level 0 or 1. Getting to level 2 is the biggest single improvement, and it's mostly the Measure and Gate sections of this talk.

## Sources
- [Google Cloud, MLOps levels](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning)
- [NIST AI 100-1, AI RMF](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf)
