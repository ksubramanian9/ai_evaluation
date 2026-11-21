---
layout: bullets
title: "When it breaks: incidents and postmortems"
nodes: [incident-response-and-postmortems]
---
- Agree what counts as an incident in advance: visible quality drops, harmful output, rollbacks
- Run blameless postmortems: fix the system, not the person
- AI failures are hard to reproduce, so keep traces you can replay
- Every postmortem should end with at least one new regression test
- Learn from others' failures: the AI Incident Database collects real cases

## Notes
Google's SRE practice applies almost unchanged: define triggers in advance, declare incidents early, assign roles, and write blameless postmortems that record impact, root cause and follow-ups. The AI-specific twist is reproduction. Non-determinism and provider-side model changes mean you often can't replay the failure, unless you stored the trace. And an action item that doesn't become a test tends to get forgotten.

## Sources
- [Google SRE book, Postmortem culture](https://sre.google/sre-book/postmortem-culture/)
- [Google SRE book, Managing incidents](https://sre.google/sre-book/managing-incidents/)
- [McGregor 2021, AI Incident Database](https://arxiv.org/abs/2011.08512)
- [Chen, Zaharia & Zou 2023](https://arxiv.org/abs/2307.09009)
