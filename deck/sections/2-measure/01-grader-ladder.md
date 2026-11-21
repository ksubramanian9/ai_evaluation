---
layout: diagram
title: "Three kinds of grader"
diagram: grader-ladder.svg
nodes: [programmatic-checks, llm-as-judge, human-evaluation]
---
Code wherever an answer is checkable, judges for open-ended quality, people to keep the judges honest.

## Notes
The dot ratings are a qualitative summary, not measurements. Anthropic's guidance is to design tasks so they can be graded automatically where possible, and to prefer many automatically graded cases over a few hand-graded ones. OpenAI's guide treats human labels as the ground truth for calibrating judges. The arrow is the important part: a judge is only as good as the human labels you checked it against.

## Sources
- [Anthropic, Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
