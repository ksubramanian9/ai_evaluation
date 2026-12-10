---
layout: bullets
title: "Generating multi-turn test cases"
nodes: [user-simulation-evals, conversational-evals]
chapter: 6
status: draft
---
- Replay a real conversation's opening turns and regenerate only the last turn
- Explore with an LLM-simulated user that has a persona and a goal
- Simulated users tend to be too cooperative; read their transcripts
- Compare simulated conversations with real ones before trusting results

## Notes
Replaying real prefixes is the most faithful option. Simulated users, as in tau-bench, scale better but behave differently from real users, which recent work measures directly.

Reading prompt: ch. 6, the book's approach to test generation for conversations.

## Sources
- [Yao et al. 2024, tau-bench](https://arxiv.org/abs/2406.12045)
- [Zhou et al. 2026, Sim2Real gap in user simulation](https://arxiv.org/abs/2603.11245)
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
