---
layout: diagram
title: "Judges have biases you can measure"
diagram: judge-biases.svg
nodes: [judge-bias-and-calibration]
---
Each bias can reorder a leaderboard, and each has a cheap mitigation.

## Notes
Position: Wang et al. had ChatGPT judge Vicuna-13B against ChatGPT. Put Vicuna's answer second and it won 66 of 80 queries; put it first and it won 2.5%. Consistency: in Zheng et al., GPT-4 gave the same verdict after swapping order 65% of the time, Claude-v1 only 23.8%. Length: Dubois et al. showed that just telling a model to be concise or verbose moved its AlpacaEval win rate from 22.9% to 64.3%; length control shrank that to 41.9–51.6%. There is also self-preference, judges favouring their own model family, which is why you use a different family for judging.

## Sources
- [Wang et al. 2023](https://arxiv.org/abs/2305.17926)
- [Zheng et al. 2023](https://arxiv.org/abs/2306.05685)
- [Dubois et al. 2024](https://arxiv.org/abs/2404.04475)
