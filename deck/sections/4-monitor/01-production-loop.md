---
layout: diagram
title: "From live traffic to a quality signal"
diagram: monitor-loop.svg
nodes: [observability-and-tracing, traffic-sampling-and-logging, production-evals-with-judges]
---
Trace everything, judge a sample, alert on what matters.

## Notes
OpenTelemetry now has semantic conventions for generative AI, so model calls, retrieval and tool steps can share one trace schema; the spec is still marked as in development. Sampling decides cost: head sampling is cheap but random, tail sampling can keep every error trace, and OpenTelemetry suggests combining them at scale. The cost figure comes from a vendor's documentation, so treat it as an order of magnitude. Online judges are the same judges you validated in Measure, run on a sample of live traffic.

## Sources
- [OpenTelemetry, GenAI spans](https://raw.githubusercontent.com/open-telemetry/semantic-conventions-genai/main/docs/gen-ai/gen-ai-spans.md)
- [OpenTelemetry, Sampling](https://opentelemetry.io/docs/concepts/sampling/)
- practitioner: [Langfuse, LLM-as-a-judge](https://langfuse.com/docs/evaluation/evaluation-methods/llm-as-a-judge)
- [Zheng et al. 2023](https://arxiv.org/abs/2306.05685)
