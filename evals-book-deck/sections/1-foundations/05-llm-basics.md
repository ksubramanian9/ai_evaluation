---
layout: bullets
title: "What evaluators need to know about LLMs"
nodes: [llm-basics-for-evaluators, nondeterminism-and-variance]
chapter: 2
status: draft
---
- Outputs are sampled, so one input can give different answers: judge rates, not single runs
- Small prompt changes can shift behaviour in ways nobody predicted
- At run time the model only knows its context: prompt, history, retrieved text, tool results
- Every call costs tokens and time, and LLM evaluators are calls too

## Notes
Chapter 2 is the minimum LLM background for the rest of the book. The evaluation consequences matter more than the mechanics: repeated samples, versioned prompts, logged context, and a budget for evaluator calls.

Reading prompt: ch. 2, which LLM concepts the book treats as essential (sampling, context, pre- versus post-training, prompting?), and its definitions of the eval vocabulary.

## Sources
- [Holtzman et al. 2020](https://arxiv.org/abs/1904.09751)
- [Anthropic, Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)
- [Shankar & Husain, ch. 2](https://www.oreilly.com/library/view/evals-for-ai/9798341660717/ch02.html)
