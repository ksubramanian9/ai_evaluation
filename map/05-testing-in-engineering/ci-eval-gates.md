---
id: ci-eval-gates
title: "CI/CD eval gates"
branch: 05-testing-in-engineering
depth: L3
status: not-started
bridge: testing
prerequisites: [regression-testing, eval-harness-design]
tags: [statistics, cost]
---
# CI/CD eval gates

Running evals in the pipeline and blocking releases on thresholds.

_Researched 2026-11-20; full notes in [research/05-testing-in-engineering.md](../../research/05-testing-in-engineering.md). Items marked UNVERIFIED were not confirmed from a fetched primary page. Most paper claims were read at abstract level; check numbers against the papers before relying on them. Exercises and mastery checks are proposed designs, not sourced claims. Updated 2026-12-11 after the [primer review](../../docs/audits/2026-12-11-ai-application-testing-review.md)._

## Learning objectives
You can:
- Build a CI workflow that runs an eval suite on prompt changes, publishes a report and fails on a threshold.
- Justify a gate threshold from measured baseline variance, and return pass, inconclusive or fail from the interval rather than the point estimate.
- Design a tiered gate that decides which checks block merge, which warn, which run nightly and which capability evals stay out of the gate, trading cost and time against coverage.
- Critique a gate for flakiness, stale caches and data leakage in logs, and prevent a flaky gate from being bypassed.

**Done bar.** Practiced: a GitHub Actions workflow running a 50-case suite (cached deterministic checks plus 10 live LLM-graded cases) that publishes JUnit output, fails below baseline minus 2 SE and reports inconclusive when the interval straddles the bar, with fast PR and nightly tiers. Mastered: written answers to all four mastery questions checked against the promptfoo CI/CD docs, the ML Test Score and the Anthropic agent-evals guide, plus a review of a real gate (yours or a team's) that finds a flaw this node covers and states the cost-versus-coverage trade-off of the fix.

## Why it matters
- The ML Test Score rubric (28 tests/monitoring items from production systems, IEEE Big Data 2017) is the foundational "is this ML system production-ready" checklist ([Breck et al.](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/)).
- Tooling example: promptfoo runs evals on PRs touching `prompts/**` or the config, supports `--fail-on-error`, custom pass-rate gates (docs example 95%), caching via `actions/cache`, JUnit XML output, and scheduled red-team runs ([promptfoo CI/CD docs](https://www.promptfoo.dev/docs/integrations/ci-cd/), tool docs, as-of 2026-11-20).
- Not every eval belongs in a gate. Anthropic separates capability evals, which "should start at a low pass rate", from regression evals, which "should have a nearly 100% pass rate"; a capability eval the system passes reliably can graduate into the regression suite ([Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)).
- A pass rate near the bar gives three outcomes, not two: pass when the interval's lower bound clears the bar, inconclusive when only the point estimate does (add cases or trials, or a person decides), and fail when the point estimate is below it. Zero-tolerance checks sit outside this rule and fail on any single violation (author judgement; implemented in [banking-eval](../../banking-eval/README.md); intervals in [confidence-intervals-for-evals](../03-measurement-methods/confidence-intervals-for-evals.md), tiers in [quality-dimensions-taxonomy](../02-eval-design/quality-dimensions-taxonomy.md)).

## Common failure modes
- Gating on a noisy metric: flaky gate trains people to rerun/ignore (see flaky node).
- Binary pass/fail on a point estimate close to the bar, so the same build passes and fails on reruns; return inconclusive instead (author judgement).
- Gating on capability evals, which are meant to start low and so block every release ([Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)).
- Cost/time blowup: running full eval on every commit; mitigations include caching and path filters ([promptfoo](https://www.promptfoo.dev/docs/integrations/ci-cd/)).
- Rate limits in CI; docs suggest caching and `-j 1` ([promptfoo](https://www.promptfoo.dev/docs/integrations/ci-cd/)).
- Cache key not covering all inputs, giving stale passes ([promptfoo troubleshooting](https://www.promptfoo.dev/docs/integrations/ci-cd/)).
- Leaking data in CI logs/artifacts; promptfoo offers `PROMPTFOO_STRIP_RESPONSE_OUTPUT` and `PROMPTFOO_STRIP_TEST_VARS` ([same](https://www.promptfoo.dev/docs/integrations/ci-cd/)).
- Threshold chosen arbitrarily rather than from baseline variance (author judgement).

## Practice exercise (4 h)
GitHub Actions workflow: on PR changing prompts, run a 50-case suite (cached/cassette for deterministic checks, live for 10 LLM-graded cases), publish JUnit report, fail if pass rate < baseline minus 2 SE, and report inconclusive when the point estimate clears the bar but the 95% lower bound does not. Two tiers: fast PR gate, nightly full suite plus red-team.

## Mastery check
1. Justify your threshold from measured baseline variance.
2. Which checks block merge vs. warn vs. run nightly, and why?
3. How do you stop a failing-but-flaky gate being bypassed?
4. The point estimate is 0.91, the bar is 0.90 and the 95% lower bound is 0.84. What does the gate return, and what happens next?

## Sources
- [promptfoo CI/CD docs](https://www.promptfoo.dev/docs/integrations/ci-cd/)
- [Breck et al., The ML Test Score](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/)
- [Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
