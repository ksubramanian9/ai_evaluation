---
layout: diagram-bullets
title: "The data flywheel"
diagram: flywheel.svg
nodes: [feedback-loop-to-datasets, eval-dataset-versioning]
---
- Mine production for failures: judge scores, user feedback, incidents
- Have domain experts label them, and record why they failed
- Add them to the golden set as a new version, with a changelog
- From then on, the gate makes sure that failure never comes back

## Notes
Interviews with ML engineers by Shankar et al. found that successful teams treat monitoring and data updates as part of one loop. Criteria drift adds a second reason: as you read more outputs, you learn what "good" means, so the dataset has to keep up. Anthropic's guidance to mirror the real task distribution is only achievable if the set keeps absorbing real traffic. Keep each new case's source and version, so you can trace any score back to the data it was measured on.

## Sources
- [Shankar et al. 2022, Operationalizing ML](https://arxiv.org/abs/2209.09125)
- [Shankar et al. 2024](https://arxiv.org/abs/2404.12272)
- [Anthropic, Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
