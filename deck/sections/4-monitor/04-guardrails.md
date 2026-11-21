---
layout: diagram-bullets
title: "Runtime guardrails: test them like features"
diagram: guardrails.svg
nodes: [runtime-guardrails]
---
- Classifiers screen prompts and responses against a policy, e.g. Llama Guard
- Measure both sides: attacks stopped, and good requests wrongly refused
- One classifier system survived 3,000+ hours of red teaming, at +0.38% refusals and 23.7% overhead
- You own what your bot says: a tribunal held Air Canada liable for its chatbot's answer

## Notes
Guardrails are models too, so they need their own evals. The Constitutional Classifiers paper is a good template because it reports all three numbers: robustness under extensive red teaming, the increase in refusals on real traffic, and the compute overhead. The Air Canada case is the business reason: in Moffatt v. Air Canada, a Canadian tribunal held the airline responsible for incorrect information its chatbot gave a customer.

## Sources
- [Inan et al. 2023, Llama Guard](https://arxiv.org/abs/2312.06674)
- [Sharma et al. 2025, Constitutional Classifiers](https://arxiv.org/abs/2501.18837)
- [Moffatt v. Air Canada, 2024 BCCRT 149](https://decisions.civilresolutionbc.ca/crt/crtd/en/525448/1/document.do)
