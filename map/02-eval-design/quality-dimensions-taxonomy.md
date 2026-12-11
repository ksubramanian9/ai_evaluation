---
id: quality-dimensions-taxonomy
title: "Quality dimensions taxonomy"
branch: 02-eval-design
depth: L2
status: not-started
bridge: none
prerequisites: [task-definition-and-success-criteria]
tags: [fairness, privacy, cost]
---
# Quality dimensions taxonomy

Correctness, faithfulness, helpfulness, safety, tone, and latency as separate dimensions to measure.

_Researched 2026-11-20; full notes in [research/02-eval-design.md](../../research/02-eval-design.md). Items marked UNVERIFIED were not confirmed from a fetched primary page. Most paper claims were read at abstract level; check numbers against the papers before relying on them. Exercises and mastery checks are proposed designs, not sourced claims. Updated 2026-12-11 after the [primer review](../../docs/audits/2026-12-11-ai-application-testing-review.md)._

## Learning objectives
You can:
- Build a dimension x scenario matrix for an app and compute its coverage percentage.
- Select dimensions from failures observed in real outputs, and justify the ones marked not relevant.
- Separate retrieval quality from generation faithfulness when evaluating RAG.
- Assign each dimension a gating tier (zero tolerance, statistical or tracked), and identify dimensions that trade off or need no model or human judge.

**Done bar.** Practiced: a filled dimension x scenario matrix with a justification per cell, your HELM-style coverage % and a tier for each measured dimension. Mastered: written answers to all four mastery-check questions, checked against HELM, Anthropic and RAGAs, plus the matrix applied to a real system or the capstone with the gaps it exposed recorded.

## Why it matters
- HELM maps use cases (scenarios) and desiderata (metrics) and measures seven metric categories: accuracy, calibration, robustness, fairness, bias, toxicity, efficiency; 30 models x 42 scenarios, coverage of core scenarios raised from 17.9% to 96.0% ([HELM](https://arxiv.org/abs/2211.09110)).
- Anthropic lists example dimensions: task fidelity, consistency, relevance/coherence, tone/style, privacy, context utilization, latency, price ([Anthropic, develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)).
- RAG-specific separation: faithfulness, answer relevance, context relevance ([RAGAs](https://arxiv.org/abs/2309.15217)).
- Healthcare example of behavioral dimensions: accuracy, instruction following, communication ([HealthBench](https://arxiv.org/abs/2505.08775)).
- A catalogue is a place to look, not a scorecard. OpenAI lists "Overly generic metrics" among eval anti-patterns ([OpenAI guide](https://developers.openai.com/api/docs/guides/evaluation-best-practices)), and criteria are discovered by grading real outputs ("criteria drift", [Shankar et al. 2024](https://arxiv.org/abs/2404.12272)). Use the dimensions as prompts during [error-analysis](../01-foundations/error-analysis.md) and keep the ones that match observed failures.
- Dimensions are not interchangeable. Some failures, such as showing another customer's data or an unauthorized write, are unacceptable at any rate and must block on a single occurrence; averaging them into a composite lets good scores elsewhere offset them. One workable scheme has three tiers: zero tolerance (any violation blocks), statistical (an interval's lower bound must clear a threshold) and tracked (reported, never blocks) (author judgement; worked example in [banking-eval](../../banking-eval/README.md); gating in [ci-eval-gates](../05-testing-in-engineering/ci-eval-gates.md)).
- Reasoning quality can only be graded on the reasoning shown, and stated chain-of-thought can be unfaithful to what drove the answer ([Turpin et al. 2023](https://arxiv.org/abs/2305.04388); see [reasoning-model-evals](../04-system-specific-evals/reasoning-model-evals.md)).

## Common failure modes
- Single aggregate score hiding trade-offs (HELM's motivation: broad multi-metric measurement, not accuracy alone) ([HELM](https://arxiv.org/abs/2211.09110)).
- Conflating retrieval quality with generation faithfulness in RAG ([RAGAs](https://arxiv.org/abs/2309.15217)).
- Applying an irrelevant dimension (citation accuracy matters in medical, less in casual chat) ([Anthropic, develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)).
- Adopting a full dimension catalogue before reading outputs, so graders measure imagined failures ([OpenAI guide](https://developers.openai.com/api/docs/guides/evaluation-best-practices); [Shankar et al. 2024](https://arxiv.org/abs/2404.12272)).
- Averaging a zero-tolerance dimension (privacy, unauthorized actions) into a composite score, so a leak is offset by good tone (author judgement).
- Treating a fluent stated rationale as evidence that the reasoning was sound ([Turpin et al. 2023](https://arxiv.org/abs/2305.04388)).

## Practice exercise (2 h)
For one app, build a dimension x scenario matrix (rows: dimensions from HELM/Anthropic lists; columns: 3-5 scenarios). Mark each cell: measured / not measured / not relevant, with justification. Compute your own "coverage %" like HELM. Then give every measured dimension a tier (zero tolerance, statistical, tracked) and write one sentence on why each zero-tolerance dimension cannot be averaged.

## Mastery check
1. Name two dimensions that trade off and show a pair of outputs illustrating it.
2. For RAG, which dimension fails if retrieval is poor but the answer is fluent?
3. Which dimensions need no model/human judge?
4. Which of your dimensions are zero tolerance, and what goes wrong if you average them into a composite score?

## Sources
- [HELM](https://arxiv.org/abs/2211.09110)
- [Anthropic, develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- [RAGAs, Es et al.](https://arxiv.org/abs/2309.15217)
- [HealthBench, Arora et al.](https://arxiv.org/abs/2505.08775)
- [OpenAI, evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [Shankar et al. 2024, Who Validates the Validators?](https://arxiv.org/abs/2404.12272)
- [Turpin et al. 2023, Language Models Don't Always Say What They Think](https://arxiv.org/abs/2305.04388)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework): RMF 1.0 released 2023-01-26, GenAI Profile NIST-AI-600-1 released 2024-07-26 (the page does not list trustworthiness characteristics; the list itself is UNVERIFIED here; page notes RMF is being revised, as-of 2026-11-20)
