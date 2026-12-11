# Devil's-advocate review: "AI application evals, explained from software testing"

**Date:** 2026-12-11
**Document reviewed:** `docs/ai_application_testing_chatgpt.md` (since renamed), a ChatGPT answer pasted as Markdown. The original is kept unchanged at [`docs/ai_application_testing_chatgpt.original.md`](../ai_application_testing_chatgpt.original.md), and the line numbers below refer to it.
**Revised document:** [`docs/ai-evals-from-software-testing.md`](../ai-evals-from-software-testing.md), shown on the site as the "From testing to evals" page.

## Contents

1. [Method](#1-method)
2. [Review criteria](#2-review-criteria)
3. [Scorecard](#3-scorecard)
4. [Findings](#4-findings)
5. [What held up](#5-what-held-up)
6. [Impact on the rest of the site](#6-impact-on-the-rest-of-the-site)
7. [Open questions](#7-open-questions)

---

## 1. Method

The review took the adversarial position: for every claim, ask what a sceptical practitioner, a statistician or a tester new to the topic would push back on. Every objection was then tested before it became a finding.

| Check | What was done |
|---|---|
| Close reading | Read all 521 lines. Recorded each claim, example and piece of code. |
| Source check | Fetched both recommended sources on 2026-12-11 and compared the doc's claims with them: [Anthropic, "Demystifying evals for AI agents"](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) (dated 9 January 2026) and [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices). |
| Repo cross-check | Compared each section with the map nodes, the deck, the book deck, the quiz, the capstone and banking-eval, to find contradictions and topics the doc covers that the site doesn't. |
| Numbers | Recomputed every number: 0.95¹⁰, Wilson intervals, and the threshold of 35 passes in a row. Ran the revised harness sketch and parsed the JSON example. |

**Limits.** The review checks claims against the two cited guides and the papers the map already uses. It does not re-read those papers, and the book-deck positions it cites (binary evaluators, judge alignment) are still `status: draft`.

---

## 2. Review criteria

Eight criteria. Each finding is graded by severity.

| ID | Criterion | The question it asks | How it was checked |
|---|---|---|---|
| C1 | **Technical accuracy** | Are claims, examples and code correct, and qualified where they need to be? | Against the cited sources and recomputation |
| C2 | **Soundness of the central analogy** | Does "evals extend testing" hold, and where does it lead a reader into wrong practice? | Adversarial reading against the eval/test distinction in `CONTEXT.md`, and the stance of the deck and book deck |
| C3 | **Coverage of practice** | Does it cover what someone building an eval suite for an LLM, RAG or agent app needs first? | Against the map's 7 branches and both cited guides |
| C4 | **Statistical rigour** | Are rates, comparisons and gates treated as estimates with uncertainty? | Recomputation; the variance and interval nodes |
| C5 | **Actionability** | Could a reader build something from the examples, and are the examples complete and correct? | Ran the code; checked the schema against a real suite (banking-eval) |
| C6 | **Evidence and sourcing** | Does every factual claim link to a source, as the repo's rules require? | Counted inline citations; checked the links |
| C7 | **Consistency with this repo** | Does it use the repo's terms and agree with its existing teaching? | Against `CONTEXT.md`, the deck and the book deck |
| C8 | **Artefact integrity** | Does it render, with nothing truncated or lost? | Read the raw Markdown |

**Severity**

- **Critical:** a reader would come away doing something wrong, or the artefact is broken.
- **Major:** a material gap or a weak treatment that a practitioner would notice.
- **Minor:** polish, framing or wording.

---

## 3. Scorecard

| ID | Criterion | Original | Revised | Findings |
|---|---|---|---|---|
| C1 | Technical accuracy | Partly meets | Meets | F3, F8, F9, F14, F21 |
| C2 | Soundness of the analogy | Partly meets | Meets | F1, F2, F7, F19 |
| C3 | Coverage of practice | Does not meet | Meets for an introduction | F1, F15, F16 |
| C4 | Statistical rigour | Does not meet | Meets | F4, F5, F6, F13 |
| C5 | Actionability | Partly meets | Meets | F10, F11, F12 |
| C6 | Evidence and sourcing | Does not meet | Meets | F17 |
| C7 | Consistency with this repo | Partly meets | Meets | F2, F20, F22 |
| C8 | Artefact integrity | Does not meet | Meets | F11, F18 |

The original is a sound outline with a good frame, and it was the frame that drew most of the criticism. It teaches the parts of evaluation that look like testing (assertions, test levels, a CI pipeline) and leaves out the parts that don't: finding the criteria from data, treating results as measurements, and testing the grader properly.

---

## 4. Findings

Ordered by severity, then by criterion.

### Critical

**F1. Criteria are specified up front; error analysis is missing.** (C2, C3) Lines 348–371 and 399–404.
*The case against the original:* the doc gives a 12-dimension catalogue and a test case whose criteria are fixed in advance, which is how a requirements-driven tester would work. Practitioners who build LLM evaluators find that grading outputs is how the criteria get defined ("criteria drift", [Shankar et al. 2024](https://arxiv.org/abs/2404.12272)). OpenAI lists "overly generic metrics" and "vibe-based evals" as anti-patterns, and Anthropic says you can't tell whether graders work without reading transcripts. The repo already teaches this ([deck slide 07](../../deck/sections/0-opening/07-criteria-drift.md), [error-analysis](../../map/01-foundations/error-analysis.md), the book deck's whole Analyze part). A reader who follows the original builds graders for imagined failures.
*Change:* new section 3, "Where the criteria come from: read the data first". Section 8's catalogue is now framed as a prompt for where to look, not a scorecard. Section 14 states that evals are partly discovery.

**F4. A pass rate is presented with no uncertainty.** (C4) Lines 259–311 and 346.
*The case against the original:* "Observed success rate 80%" from 10 runs is shown as a headline number. The 95% Wilson interval for 8 out of 10 is 49%–94%, so the run barely rules out a coin flip. The one caveat (line 346) gives the reader no way to tell how much data is enough.
*Change:* a table of intervals (8/10, 19/20, 95/100, 35/35), the rule that 35 passes in a row are needed before the lower bound clears 90%, and a link to [confidence-intervals-for-evals](../../map/03-measurement-methods/confidence-intervals-for-evals.md).

**F11. The harness code is truncated and every code block is collapsed.** (C5, C8) Line 420 ends mid-expression (`passed = (  outcome_correct`). The function returns a `pass_rate` it never computes, and all seven Python blocks (lines 22, 30, 36, 97, 117, 420, 426) are flattened onto one line, so as Python they would not parse.
*Change:* complete harness sketch with a Wilson interval, a separate path for zero-tolerance graders, and a pass^k aggregate. It was smoke-tested on two tasks.

### Major

**F2. "Eval" and "test" are used interchangeably.** (C2, C7) Throughout.
*The case against the original:* the repo defines evaluation as statistical quality measurement and testing as pass/fail engineering checks ([README](../../README.md), [deck slide 05](../../deck/sections/0-opening/05-eval-vs-test.md)). Collapsing the two is how a measurement ends up treated as a verdict (F4, F13).
*Change:* new section 0 sets out the distinction, and section 14 explains where the analogy breaks.

**F3. The LLM-judge example uses a vague criterion and a continuous threshold.** (C1) Lines 114–122.
*The case against the original:* `criteria="Semantic correctness"` with `score >= 0.9`. The doc notices that "one month" is not "30 days" (line 122) but presents that as a strength of a good judge, when it shows the opposite: a vague criterion makes a judge lenient. A 0–1 judge score with a 0.9 cut-off is uncalibrated, and OpenAI recommends pairwise comparison or pass/fail instead.
*Change:* the example now makes the leniency point explicitly, with a specific binary criterion and the judge-bias evidence ([Zheng et al. 2023](https://arxiv.org/abs/2306.05685)).

**F5. Inputs and trials are given equal weight; pass@k, pass^k and paired comparison are missing.** (C4) Lines 313–320.
*The case against the original:* the two-row table doesn't say that more trials reduce only the run-to-run variance ([Miller 2024](https://arxiv.org/abs/2411.00640)), or that a set of trials can be summarized two opposite ways. Regression decisions also need paired, case-by-case comparison, not two aggregate numbers.
*Change:* subsections on the two sources of variation, on pass@k and pass^k (with Anthropic's 0.75³ ≈ 42% example), and on comparing two versions.

**F7. The pyramid mapping ignores its economics and leaves out mocking the model.** (C2) Lines 140–165.
*The case against the original:* it puts "isolated evals with real model calls" at the unit level. Those are slow, paid and variable, which is everything a unit test is supposed not to be. It mocks dependencies but never the model itself, and that is the layer that keeps CI fast and free of flakes.
*Change:* a new Level 0 (deterministic tests with the model mocked or replayed), a grader column in each table, and an explicit warning about the economics, in line with [deck slide "Layered tests"](../../deck/sections/3-gate/01-test-layers.md).

**F8. Trajectory evaluation has no method.** (C1) Lines 242–253.
*The case against the original:* it rightly says multiple paths may be valid, but gives no way to grade a path. Without one, readers fall back on checking exact sequences, which Anthropic found "too rigid", producing brittle tests.
*Change:* "check constraints, not sequences" (ordering, forbidden actions, budgets), and a note that tracing must be in place first.

**F10. The test-case schema confuses expectations with criteria.** (C5) Lines 379–407.
*The case against the original:* `evaluation_criteria` is a set of booleans (`"intent_correct": true`). Those restate the expected answer and say nothing about how to check it. There are no graders, no tiers, no slice tags and no data source, and `"authenticated": true` cannot express the cross-customer case the doc later says is fatal.
*Change:* a revised schema with order ownership, `trajectory_constraints`, `graders` with tiers, `slice` and `source`, plus guidance on hold-out sets and versioning.

**F12. The regression table has no decision content.** (C5) Lines 437–448.
*The case against the original:* all ten rows say "Yes". The real question is which tier runs and when. It also leaves out changes the team doesn't make: provider updates behind the same model name ([Chen, Zaharia & Zou 2023](https://arxiv.org/abs/2307.09009)), model retirements, and changes in what users ask. And "Model temperature change" assumes an API that exposes temperature, which not every current model API does.
*Change:* two tables, "Changes you make" and "Changes you don't make", each saying what runs.

**F13. The CI gate ignores noise.** (C4) Lines 452–470.
*The case against the original:* "Compare against thresholds and baseline", with a binary promote or block, makes a flaky gate when the measured rate is noisy, and teams learn to rerun it until it passes. The doc also doesn't separate capability evals from regression evals.
*Change:* a three-way verdict (pass, inconclusive, fail), thresholds from the measured baseline, and Anthropic's capability versus regression distinction.

**F14. "Grader calibration" is named but not specified.** (C1) Lines 480–492.
*The case against the original:* "Test the grader against human-assessed examples" leaves out how. It gives no metric, and plain accuracy misleads when most outputs pass. It has no train/test split, no check that the people agree with each other, and no correction of the judge-measured rate. "Calibration" also clashes with the statistical meaning of the word.
*Change:* a five-step procedure (TPR and TNR, a held-out set, the Rogan–Gladen correction, re-checking after changes) and a note on the term.

**F15. The human role is understated.** (C3) Lines 124–130.
*The case against the original:* people appear only as an expensive grader for expert outputs. Their main jobs are deciding what counts as failure (F1) and producing the labels that judges are tested against. Human disagreement is never mentioned.
*Change:* section 4C lists the three human roles and covers checking agreement between labellers.

**F16. Missing topics: overfitting, data provenance, and the limits of a passing suite.** (C3)
*The case against the original:* there is no hold-out set, no dataset versioning, nothing on where cases come from (production, hand-written or synthetic), and no warning that a prompt tuned against one eval set can overfit it. It also implies that a passing suite means a safe system.
*Change:* covered in sections 9 and 14, with links to red-teaming and runtime guardrails.

**F17. There is almost no sourcing.** (C6) Lines 134–136, 222–224, 474–476 and 515–516.
*The case against the original:* there are no inline citations for factual claims, which breaks the repo rule that every factual claim links to a source. The only sources are two vendor guides, with `utm_source=chatgpt.com` tracking parameters and favicon leftovers ("OpenAI API+1"). The doc is AI-generated, with no provenance note.
*Change:* inline citations throughout (papers the map already uses, plus the two verified guides), tracking parameters removed, links to map nodes, a provenance banner, and a further-reading list that isn't only vendor sources.

**F18. Content was lost in the paste.** (C8)
*The case against the original:* section 3 promises "five fundamental components" and names two (line 82). A pyramid caption has no figure (line 146). The RAG flow (lines 173–187) and the CI pipeline (452–470) became loose bold lines. An interactive simulator was pasted as static text (326–342), and the per-run list takes 50 lines (261–309). There is no H1 title.
*Change:* a title, the five components restored as the Anthropic vocabulary table, tables and an ASCII diagram in place of the lost figures, and the simulator replaced by the formula with its caveats.

### Minor

**F6. The compound-reliability caveat is incomplete.** (C4) Lines 324–344. The doc flags independence but not which way failures of the assumption push the number: correlated errors and retries move the real result in opposite directions. *Change:* both directions explained, with advice to measure end-to-end pass^k rather than forecast it.

**F9. "Reasoning validity" assumes the visible reasoning is the real reasoning.** (C1) Line 359. Chain-of-thought can be unfaithful to what drives the answer ([Turpin et al. 2023](https://arxiv.org/abs/2305.04388)). *Change:* a caution in section 8.

**F19. The "fundamental difference" is presented as new.** (C2) Lines 15–61. The oracle problem and metamorphic testing predate LLMs ([Barr et al. 2015](https://discovery-pp.ucl.ac.uk/id/eprint/1471263)). This actually strengthens the doc's own thesis that evals continue testing. *Change:* section 1 says so.

**F20. It doesn't use the standard vocabulary.** (C7) The doc keeps the testing terms. The guide it recommends defines task, trial, grader, transcript, outcome, evaluation harness and evaluation suite, which is very likely where the five missing components came from. *Change:* a vocabulary table mapping those terms to their testing equivalents.

**F21. It implies that fixing the configuration makes runs repeatable.** (C1) Line 259. It doesn't say that temperature 0 still varies on hosted models ([Atil et al. 2024](https://arxiv.org/abs/2408.04667)). *Change:* stated in section 7.

**F22. The first person is borrowed.** (C7) Lines 492, 496 and 507 ("I would prefer…"). In this repo that reads as the owner's voice for an opinion they didn't write. *Change:* a neutral voice. The recommendation to prefer code is kept and attributed to sources.

---

## 5. What held up

A devil's-advocate review should also say what survived. These parts of the original were kept, mostly unchanged:

- **The central thesis.** Evals are an extension of testing, not a replacement. It is stronger once you add that the oracle problem predates LLMs (F19).
- **"The outcome matters more than what the AI claims"** (line 220), which matches Anthropic's flight-booking example almost word for word.
- **Hard gates are not averaged** (lines 367–371). This became the three-tier structure in section 8, as banking-eval already does it.
- **Isolating a component by fixing its inputs** (line 165).
- **The superseded-policy integration failure** (line 193), which banking-eval plants deliberately.
- **Several valid paths** (line 251).
- **Prefer code to an LLM judge** (line 492).
- **The closing contrast** between "what we programmed" and "what we intended".

---

## 6. Impact on the rest of the site

**Status, 2026-12-11:** all P1 items are done. The four P1 node edits plus the pointer from prompt-versioning-and-change-management are in, the doc is renamed to `docs/ai-evals-from-software-testing.md`, and the site renders it as `primer.html`, with a sidebar link, a home-page pointer and a search entry. Relative links to repo files the site does not render (deck slides, banking-eval, audits) now point to GitHub. While doing this, the TPR/TNR sources were checked: the practitioner FAQ treats *failure* as the positive class, while the Rogan–Gladen correction, as `judgy` writes it, needs *pass* as the positive class. [llm-as-judge](../../map/03-measurement-methods/llm-as-judge.md) now warns about this. P2 and P3 items are still open.

The main result: **most of what the revision added already exists in the map, deck and book deck.** The doc was behind the site, not ahead of it. The changes below fall into three groups:

- **(a)** the site gaps the doc exposed: ideas it raised that no node teaches,
- **(b)** consistency fixes where the site and the revised doc should say the same thing,
- **(c)** plumbing, so the doc becomes part of the site.

Nothing in the map is contradicted by the revised doc.

Gaps were found with a keyword search over `map/`, `deck/`, `evals-book-deck/`, `quiz/`, `capstone/` and `banking-eval/docs/`, and each was confirmed by reading.

### 6.1 Map nodes

| Priority | Node | Change | Why (finding) | Group |
|---|---|---|---|---|
| P1 | [quality-dimensions-taxonomy](../../map/02-eval-design/quality-dimensions-taxonomy.md) | Add the three tiers (zero tolerance, statistical, tracked) as a learning objective and a "Why it matters" point. Add the failure mode "averaging a zero-tolerance dimension into a composite score", and the failure mode of using the taxonomy as a scorecard instead of a prompt for error analysis. Link [reasoning-model-evals](../../map/04-system-specific-evals/reasoning-model-evals.md) for chain-of-thought faithfulness. | Non-compensatory gating exists only in banking-eval; no node teaches it (F1, F9) | a |
| P1 | [regression-testing](../../map/05-testing-in-engineering/regression-testing.md), with a pointer from [prompt-versioning-and-change-management](../../map/05-testing-in-engineering/prompt-versioning-and-change-management.md) | Add a change-to-tier matrix that includes **knowledge-base content updates**, which no node mentions as a regression trigger, plus embedding and chunking changes, and changes you don't make. | F12 | a |
| P1 | [judge-bias-and-calibration](../../map/03-measurement-methods/judge-bias-and-calibration.md) (validation itself is owned by [llm-as-judge](../../map/03-measurement-methods/llm-as-judge.md), so put the procedure there and point to it) | Add TPR and TNR on a held-out labelled set in place of plain accuracy, and the Rogan–Gladen corrected rate. These are currently only in the *draft* book deck. Note the two meanings of "calibration". | F14 | a |
| P1 | [ci-eval-gates](../../map/05-testing-in-engineering/ci-eval-gates.md) | Add the three-way verdict as a learning objective (the quiz already tests "inconclusive" under [statistical-inference](../../map/01-foundations/statistical-inference.md)), and Anthropic's capability versus regression evals with "graduation". | F13; the concept is tested in the quiz but not taught in this node | a |
| P2 | [nondeterminism-and-variance](../../map/01-foundations/nondeterminism-and-variance.md) | Add compound reliability (p^n), with both caveats (correlated errors, retries), next to pass^k, which this node owns. Compounding is currently not taught anywhere. | F6 | a |
| P2 | [agent-trajectory-evals](../../map/04-system-specific-evals/agent-trajectory-evals.md) | Add "constraints, not sequences" (ordering, forbidden actions, budgets) as the practical form of the existing "avoid rigid step grading" point. | F8 | a |
| P2 | [eval-harness-design](../../map/03-measurement-methods/eval-harness-design.md) | Add the task schema (initial state, expected outcome, trajectory constraints, graders with tiers, slice, source) as a worked example, citing banking-eval. | F10 | a |
| P2 | [software-testing-fundamentals](../../map/01-foundations/software-testing-fundamentals.md) | Replace the UNVERIFIED oracle definition with Barr et al., which [test-oracle-problem](../../map/01-foundations/test-oracle-problem.md) already cites. Add the point that live-model evals don't keep unit-test economics. Link the doc as the bridge reading for testers. | F7, F19 | b |
| P3 | [evaluation-mindset](../../map/01-foundations/evaluation-mindset.md) | Add the failure mode "reporting a measurement as a test verdict". | F2 | b |
| P3 | [test-oracle-problem](../../map/01-foundations/test-oracle-problem.md) | Add the failure mode "a vague judge criterion passes near-misses", using the 30-days versus one-month example. Mark it as an illustration, not a sourced claim. | F3 | b |

**No change needed:** [error-analysis](../../map/01-foundations/error-analysis.md), [agent-task-success-evals](../../map/04-system-specific-evals/agent-task-success-evals.md) (already has outcome over claim), [confidence-intervals-for-evals](../../map/03-measurement-methods/confidence-intervals-for-evals.md) (already has Wilson), and [determinism-control-and-mocking](../../map/05-testing-in-engineering/determinism-control-and-mocking.md). These are the sources the revision drew on.

Each node edit must keep the node template and pass `python tools/build_views.py`. Every new claim needs a source, or an UNVERIFIED marker, under the repo rules.

### 6.2 Deck (`deck/`, 48 slides)

| Priority | Slide | Change | Why |
|---|---|---|---|
| P2 | New, after `0-opening/03-different.md` | A two-column or bullets slide, "What carries over from testing": the extensions table from section 13 of the doc, cut to 5 bullets. This takes the deck to 49 of its 40–50 budget. | The deck says what breaks, but never names what carries over, and that is the bridge its engineer audience needs. Group a |
| P3 | `0-opening/06-oracles.md` | Add the lenient-judge example (30 days versus one month) to the speaker notes. | F3 |
| P3 | `3-gate/02-ci-gate.md` | Name the three outcomes in the notes: the slide already has a "review" outcome, so call it inconclusive and give the rule for it. | F13, so the deck and doc use the same terms |

`2-measure/09-agents.md` already says "check the final state (the refund exists), not the agent's claim", and `3-gate/01-test-layers.md` already has the mocked layer. Neither needs a change.

### 6.3 Book deck (`evals-book-deck/`)

No edits now. The book deck changes only when chapter content arrives. There are two dependencies to track:

- Doc sections 3, 4B and 12 rely on positions the book deck still marks `status: draft`: application-specific criteria (ch. 1), binary evaluators, judge alignment by TPR and TNR, and the corrected rate (ch. 5). **When those chapters are confirmed, re-check the doc against them** and replace the practitioner FAQ citations with chapter citations.
- `1-foundations/07-evaluator-types.md` names **two** kinds of evaluator (code and LLM). The doc, following Anthropic, names **three** (adding people). Settle this when reading chapter 2, and add a note to that slide's reading prompt now if you want a reminder.

### 6.4 Quiz (`quiz/questions/`)

Add questions only after the matching node changes, because each question is tied to one node. Proposed:

| Node | Format | Question idea |
|---|---|---|
| quality-dimensions-taxonomy | scenario | A composite score of 4.6/5 hides one cross-customer data leak. Ship? |
| regression-testing | multi | Which of these changes need retrieval evals? (Includes a knowledge-base edit with no code change.) |
| nondeterminism-and-variance | single | 0.95¹⁰ ≈ 0.60. Which real-world effect makes the true end-to-end rate *lower* than that? |
| agent-trajectory-evals | scenario | An agent issues a correct refund without checking ownership. Which check catches it without fixing the path? |
| ci-eval-gates | single | The point estimate clears the bar but the lower bound doesn't. What does the gate return? |

Validate with `python tools/validate_quiz.py`.

### 6.5 Capstone, banking-eval and repo plumbing

| Priority | Item | Change |
|---|---|---|
| P1 | Site build | `tools/build_site.py` doesn't render `docs/`, so the doc is invisible on the site. Either add it as a "Start here: from testing to evals" page, which is a small change to the build, or at minimum link it from the README and the site's about page. |
| P1 | File name | Drop "chatgpt" from the name now that provenance is in the banner, for example `docs/ai-evals-from-software-testing.md`, and update the link in this review. Add a row to the README's Layout table. |
| P2 | Original copy | After the revision is committed, either commit `docs/ai_application_testing_chatgpt.original.md` as the record this review cites, or delete it and point this review at the commit instead. |
| P3 | Capstone step 11 | Mention trajectory constraints (ordering, forbidden calls) in the acceptance criterion. |
| P3 | `banking-eval/docs/how-banking-eval-works.md` | Link the doc as the conceptual introduction. banking-eval needs no other change, because it already does what the revised doc describes (three tiers, three-way verdict, pass^k, judge calibration, superseded documents). |
| — | `CONTEXT.md` | No change. Its glossary covers the curriculum's own terms, and the eval vocabulary (task, trial, outcome) belongs in nodes. |

### 6.6 Suggested order

1. Plumbing (6.5, P1), so the doc is findable.
2. The four P1 node edits, then `build_views.py`.
3. The P2 node edits and the deck slide, then `build_deck.py --check`.
4. Quiz questions for the changed nodes, then `validate_quiz.py`.
5. Rebuild the site.

---

## 7. Open questions

- **Audience.** The revision assumes engineers with a testing background. If the doc is also meant for PMs, sections 7 and 10 should move to an appendix.
- **Where it lives.** Should it be a standalone page, or the body of `software-testing-fundamentals`? A node would put it under the template and the status tracking. A page keeps it readable as an essay.
