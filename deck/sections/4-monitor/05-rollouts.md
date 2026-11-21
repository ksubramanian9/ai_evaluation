---
layout: diagram
title: "Ship gradually: shadow, then canary"
diagram: rollout.svg
nodes: [shadow-and-canary-releases]
---
A canary only catches a defect if enough traffic reaches it, so set thresholds and duration before you start.

## Notes
Shadow testing sends a copy of live requests to the new version and logs its answers without showing them to anyone, which is ideal for comparing a new model or prompt on real inputs. A canary then exposes a small share of real users, compared against a control group. Google's SRE Workbook stresses picking thresholds in advance, running one canary at a time, and checking absolute targets as well as the comparison with control.

## Sources
- [Google SRE Workbook, Canarying releases](https://sre.google/workbook/canarying-releases/)
- [AWS, SageMaker shadow tests](https://docs.aws.amazon.com/sagemaker/latest/dg/shadow-tests.html)
