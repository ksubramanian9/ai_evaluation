---
layout: diagram-bullets
title: "Report a corrected rate, with an interval"
diagram: judge-correction.svg
nodes: [confidence-intervals-for-evals, judge-bias-and-calibration]
chapter: 5
status: draft
---
- A judge's raw pass rate is skewed by its own errors
- Correct it with the TPR and TNR measured on the test set
- Bootstrap the labelled set to get a confidence interval
- The `judgy` package implements both steps

## Notes
The correction is the Rogan-Gladen estimator from epidemiology, used there to adjust disease prevalence for an imperfect screening test. The bootstrap interval reflects uncertainty from the small labelled set, which usually dominates.

Reading prompt: ch. 5, whether the book presents this correction, and how it suggests reporting it.

## Sources
- [Rogan & Gladen 1978](https://doi.org/10.1093/oxfordjournals.aje.a112510)
- practitioner: [judgy (PyPI)](https://pypi.org/project/judgy/)
