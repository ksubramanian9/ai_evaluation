---
layout: diagram
title: "Same prompt, different answers"
diagram: nondeterminism.svg
nodes: [nondeterminism-and-variance]
---
Temperature 0 reduces variation. It does not remove it.

## Notes
Three independent measurements. Thinking Machines sent one prompt 1,000 times at temperature 0 and got 80 distinct completions; the cause was batch size changing how GPU kernels add numbers. That's one experiment from a practitioner source, which is why it sits next to two papers. Atil et al. ran 5 models on 8 tasks 10 times each and saw accuracy move by up to 15% between identical runs. Ouyang et al. found that for 48 to 76% of coding tasks, depending on the benchmark, no two ChatGPT outputs were the same. The practical upshot: run evals more than once, and never compare two single runs.

## Sources
- practitioner: [Thinking Machines 2025](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
- [Atil et al. 2024](https://arxiv.org/abs/2408.04667)
- [Ouyang et al. 2023](https://arxiv.org/abs/2308.02828)
