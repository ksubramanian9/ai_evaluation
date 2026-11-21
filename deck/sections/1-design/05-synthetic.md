---
layout: bullets
title: "Synthetic data: cheap coverage, with checks"
nodes: [synthetic-data-generation]
---
- Model-written evals can be good: across 154 datasets, crowdworkers agreed with 90–100% of labels
- They surfaced real problems, including sycophancy and inverse scaling
- Filter near-duplicates, and check generated cases for facts, fidelity and bias
- Don't let the same model write the cases and grade them
- Keep real traffic in the mix: synthetic sets drift away from production

## Notes
Perez et al. generated 154 evaluation datasets with a language model and had crowdworkers check them; agreement with the generated labels was high. Synthetic data is how you get coverage of rare cases cheaply. The risks: near-duplicates that inflate your count (Self-Instruct filters them out), factual errors, and a set that reflects the generator's idea of your users rather than your users. And a judge from the same model family as the generator will tend to favour it.

## Sources
- [Perez et al. 2022, Model-written evals](https://arxiv.org/abs/2212.09251)
- [Wang et al. 2022, Self-Instruct](https://arxiv.org/abs/2212.10560)
- [Liu et al. 2024, Synthetic data survey](https://arxiv.org/abs/2404.07503)
- [Zheng et al. 2023](https://arxiv.org/abs/2306.05685)
- [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
