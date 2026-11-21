---
layout: bullets
title: "Drift: the world changes, and so does the model"
nodes: [drift-detection]
---
- Inputs drift: new topics, languages, document types and user groups
- The hosted model drifts: provider updates change behaviour without a deploy
- For input drift, two-sample tests on learned representations worked best in a large comparison
- Not every shift is harmful: alert on quality impact, not on statistics alone

## Notes
Two kinds of drift matter. Input drift is the classic ML problem, and Rabanser et al.'s "Failing Loudly" study found that reducing inputs with a pretrained model and running two-sample tests on the result worked best across the shifts they tried. Model drift is newer: with a hosted model, the system can change underneath you, as the GPT-4 example in Gate showed. The trap is alert fatigue: plenty of statistical shifts don't hurt quality, so tie alerts to your quality scores per slice.

## Sources
- [Rabanser et al. 2019](https://arxiv.org/abs/1810.11953)
- [Chen, Zaharia & Zou 2023](https://arxiv.org/abs/2307.09009)
- [Gama et al. 2014](https://eprints.bournemouth.ac.uk/22491/)
