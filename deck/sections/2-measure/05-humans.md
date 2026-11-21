---
layout: bullets
title: "People are the reference, and they're noisy too"
nodes: [human-evaluation, inter-rater-agreement]
---
- Human labels are the ground truth that judges are calibrated against
- Untrained raters could not tell GPT-3 text from human text; training lifted them only to about 55%
- Typical human rating studies are too small to detect small differences between models
- Rubrics change as raters read outputs, so pilot the rubric before you scale
- Volume often beats polish: many automatically graded cases can beat a few hand-graded ones

## Notes
Human evaluation isn't a gold standard you can buy; it's a measurement instrument you design. Clark et al. found crowd raters at chance when spotting GPT-3 text. Card et al. showed that many rating studies are underpowered. And Shankar et al.'s criteria drift applies to raters as much as to engineers. The practical design: a short rubric with anchored examples, qualified raters, randomised order, two raters on an overlap set so you can measure agreement, and a 10-item pilot first.

## Sources
- [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [Clark et al. 2021](https://arxiv.org/abs/2107.00061)
- [Card et al. 2020](https://arxiv.org/abs/2010.06595)
- [Shankar et al. 2024](https://arxiv.org/abs/2404.12272)
- [Anthropic, Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
