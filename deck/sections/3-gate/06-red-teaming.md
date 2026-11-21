---
layout: bullets
title: "Red teaming: attacking on purpose"
nodes: [red-teaming, safety-and-harm-evals]
---
- Anthropic released 38,961 red-team attacks; RLHF models got harder to break as they scaled
- Models can attack models: one study found tens of thousands of offensive replies from a 280B chatbot
- HarmBench compares 18 attack methods on 33 targets, because results weren't comparable before
- Score attack success with a validated judge, or the scorer's errors dominate the result
- Red-team before launch and on a schedule after it

## Notes
Human red teaming finds creative failures; automated red teaming, where one model generates attacks against another, finds volume. Both need a scorer, and an unvalidated scorer makes attack-success rates meaningless, which is part of why HarmBench was built. NIST's generative AI profile treats red teaming as structured pre-deployment testing. Open-source tools such as garak and PyRIT are a practical starting point.

## Sources
- [Ganguli et al. 2022](https://arxiv.org/abs/2209.07858)
- [Perez et al. 2022, Red teaming LMs with LMs](https://arxiv.org/abs/2202.03286)
- [Mazeika et al. 2024, HarmBench](https://arxiv.org/abs/2402.04249)
- [NIST AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf)
