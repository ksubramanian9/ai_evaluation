---
layout: diagram-bullets
title: "Prompt injection: test the data path"
diagram: injection.svg
nodes: [prompt-injection-security-testing]
---
- OWASP ranks prompt injection first in its 2025 Top 10 for LLM applications
- Indirect injection arrives through content the system reads: web pages, emails, files
- In InjecAgent, attacks on a ReAct-prompted GPT-4 agent succeeded 24% of the time
- Score defences on security and usefulness together, as AgentDojo does

## Notes
Greshake et al. showed that any text the model reads can carry instructions, and demonstrated data theft and tool misuse through retrieved content. For RAG and agents, every retrieved document and tool result is attacker-controllable if the source includes web or user content. Build test cases for each channel: a poisoned web page, an email with hidden instructions, a document with encoded text. And measure utility alongside security, so a defence that simply refuses everything doesn't look like a win.

## Sources
- [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/)
- [Greshake et al. 2023](https://arxiv.org/abs/2302.12173)
- [Zhan et al. 2024, InjecAgent](https://arxiv.org/abs/2403.02691)
- [Debenedetti et al. 2024, AgentDojo](https://arxiv.org/abs/2406.13352)
