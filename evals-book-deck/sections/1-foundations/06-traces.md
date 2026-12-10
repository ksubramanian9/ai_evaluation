---
layout: bullets
title: "The trace is the unit of evaluation"
nodes: [observability-and-tracing]
chapter: 2
status: draft
---
A trace records everything that happened for one request.
- Input, system prompt, every LLM call, retrieval and tool call, and the final output
- Log traces from day one; you can't analyse what you didn't keep
- Read them rendered for people, not as raw JSON
- Most evaluators judge a whole trace or one step of it

## Notes
Everything in Parts II and III starts from traces. OpenTelemetry's GenAI conventions are one standard way to record them; most observability tools capture the same fields.

Reading prompt: ch. 2, the book's definition of a trace, and whether it recommends a logging format or tool.

## Sources
- [OpenTelemetry GenAI conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
