---
layout: diagram-bullets
title: "LLM-as-judge: scale, with a validation tax"
diagram: judge-pipeline.svg
nodes: [llm-as-judge]
---
- On MT-bench, GPT-4 agreed with humans 85% of the time; humans agreed with each other 81%
- Give it a clear rubric, ask for reasoning before the score, and keep the output strict
- Use a different model family from the one that generated the output
- Check it against your own labels before it gates a release

## Notes
Judges are what make open-ended quality measurable at scale, and the agreement numbers are genuinely good. But those numbers are for one benchmark and one judge. Yours will differ. Both Anthropic and OpenAI recommend reasoning before the score and simple formats (pass/fail or pairwise are more reliable than 1–10 scales). The bottom box is the step teams skip: hand-label 50 or so outputs, measure agreement, fix the rubric, repeat.

## Sources
- [Zheng et al. 2023](https://arxiv.org/abs/2306.05685)
- [Anthropic, Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
