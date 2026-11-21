---
layout: bullets
title: "Make sure the model hasn't seen the test"
nodes: [contamination-and-leakage, eval-dataset-versioning]
---
- Public test sets leak into web-scale training data, so models look better than they are
- A fresh, matched set exposes it: GSM1k scored up to 8% lower than GSM8k for some models
- Black-box check: if a model never saw a benchmark, item order shouldn't change its likelihood
- Keep your own eval set private and versioned, and refresh it from new traffic

## Notes
This matters most when you choose a model from public benchmark scores. Zhang et al. wrote GSM1k as a fresh copy of the GSM8k maths benchmark and found some models dropped by up to 8%, though frontier models showed little overfitting. Oren et al.'s test works without access to training data: a model that memorised a benchmark prefers its canonical order. Your private golden set is your best defence, as long as it doesn't end up in a fine-tuning run.

## Sources
- [Sainz et al. 2023](https://arxiv.org/abs/2310.18018)
- [Zhang et al. 2024, GSM1k](https://arxiv.org/abs/2405.00332)
- [Oren et al. 2023](https://arxiv.org/abs/2310.17623)
