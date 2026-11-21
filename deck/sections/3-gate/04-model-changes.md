---
layout: bullets
title: "The model can regress without a deploy"
nodes: [regression-testing, model-upgrade-and-migration]
---
- GPT-4's accuracy on a prime-number task fell from 84% to 51% between its March and June 2023 versions
- Providers retire models on a schedule: Anthropic gives at least 60 days' notice, OpenAI at least 6 months for GA models
- A newer model is not better at everything: rerun the full suite before you switch
- Compare old and new on the same items, with intervals, not against memory

## Notes
Chen, Zaharia and Zou tracked the same hosted model over a few months and found large swings on specific tasks, in both directions. That's why your regression suite must run on a schedule, not only when your code changes. Retirement is the other forcing function: every model you depend on will go away, and OpenAI's advice is to run representative requests against the replacement and compare outputs, latency and cost well before the deadline.

## Sources
- [Chen, Zaharia & Zou 2023](https://arxiv.org/abs/2307.09009)
- [Anthropic, Model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)
- [OpenAI, Deprecations](https://developers.openai.com/api/docs/deprecations)
