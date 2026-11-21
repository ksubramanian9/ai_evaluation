---
layout: diagram
title: "Layered tests for an LLM application"
diagram: test-layers.svg
nodes: [llm-unit-tests, determinism-control-and-mocking, metamorphic-and-property-testing]
---
Fast, deterministic checks on every commit; statistical evals where behaviour is the question.

## Notes
Most of an LLM application is ordinary code: parsing, tool calls, prompt assembly, retries. Test that the ordinary way, with the model mocked or replayed from recordings, so those tests never flake. Behavioural checks in the style of CheckList (properties and invariances) sit in the middle. The eval suite runs when prompts or models change, and it's statistical. Red teaming sits on top: slow, expensive, and it finds what nothing else does. The ML Test Score is the classic production-readiness checklist behind this layering.

## Sources
- [Ribeiro et al. 2020](https://arxiv.org/abs/2005.04118)
- [Breck et al. 2017, ML Test Score](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/)
- [Anthropic, Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
