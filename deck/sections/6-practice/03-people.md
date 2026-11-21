---
layout: two-column
title: "Who does what"
nodes: [team-roles-and-process, risk-and-governance-frameworks]
---
### Roles
- Domain experts define "good" and grade samples
- Engineers build the harness, gates and viewers
- A named owner signs off on results
- Everyone keeps reading real outputs
### Governance anchors
- NIST AI RMF: Govern, Map, Measure, Manage
- MEASURE 2.13: check your evals actually work
- EU AI Act: test reports signed by accountable people
- Use frameworks as structure, not a checklist

## Notes
The split that works: domain experts own the definition of quality, because criteria drift means they have to keep grading; engineers own the tooling that makes grading cheap. Name an owner for each eval suite. On governance, the NIST AI RMF is voluntary and use-case agnostic, but its MEASURE function maps directly onto this talk, including 2.13, which asks whether your evaluation process itself is effective. For high-risk systems, the EU AI Act's Annex IV asks for test reports dated and signed by the people accountable.

## Sources
- [Shankar et al. 2024](https://arxiv.org/abs/2404.12272)
- [NIST AI 100-1, AI RMF](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf)
- [EU AI Act, Annex IV](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-4)
- practitioner: [Hamel Husain, Your AI product needs evals](https://hamel.dev/blog/posts/evals/)
