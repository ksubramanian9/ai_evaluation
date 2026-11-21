---
layout: bullets
title: "Start with success criteria, not a dataset"
nodes: [task-definition-and-success-criteria]
---
- Write criteria that are specific and measurable before you build the eval
- Most features need several at once, e.g. F1 ≥ 0.85, 99.5% non-toxic, 95% of replies under 200 ms
- "Good performance" without an operational definition can't be tested
- Check that each metric measures what you care about, not just something nearby

## Notes
The example criteria come straight from Anthropic's guidance: a single feature usually needs a quality number, a safety number and a latency number. The last bullet is the measurement-theory point from Jacobs and Wallach: what you care about (say, "helpfulness") can't be observed directly, so every metric is a stand-in, and you should check the stand-in actually tracks the thing. Expect to revise these criteria once you read outputs; that's criteria drift, from the opening.

## Sources
- [Anthropic, Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [Jacobs & Wallach 2021](https://arxiv.org/abs/1912.05511)
