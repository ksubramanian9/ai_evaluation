---
layout: diagram
title: "Who decides pass or fail?"
diagram: oracle-spectrum.svg
nodes: [test-oracle-problem]
---
When there is no single right answer, use the cheapest oracle that is trustworthy for the task.

## Notes
In testing, the "oracle" is whatever tells correct from incorrect behaviour. Barr et al.'s survey calls this the oracle problem. For AI systems you usually combine several. Reference checks for anything with a known answer. Property and metamorphic checks, like CheckList's invariance tests, when you can say what must stay true without knowing the exact output. An LLM judge for open-ended quality: Zheng et al. found strong judges agree with humans over 80% of the time, but they have biases we'll measure later. And humans, as the reference everything else is checked against.

## Sources
- [Barr et al. 2015](https://discovery-pp.ucl.ac.uk/id/eprint/1471263)
- [Ribeiro et al. 2020](https://arxiv.org/abs/2005.04118)
- [Zheng et al. 2023](https://arxiv.org/abs/2306.05685)
