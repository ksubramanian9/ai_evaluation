---
id: llm-as-judge
title: "LLM-as-judge"
branch: 03-measurement-methods
depth: L3
status: not-started
bridge: none
prerequisites: [rubric-design, human-evaluation]
tags: [llm-judge, human-labels]
---
# LLM-as-judge

Using a model to grade outputs: prompt design, scoring formats, and when it is appropriate.

_Researched 2026-11-20; full notes in [research/03-measurement-methods.md](../../research/03-measurement-methods.md). Items marked UNVERIFIED were not confirmed from a fetched primary page. Verified in full text on 2026-11-21: Zheng et al., Liu et al., Kim et al. and Shankar et al. (arXiv HTML; Kim and Shankar first ~100k characters, covering all cited sections), the Anthropic develop-tests page and the OpenAI evaluation best-practices page. Supplemented 2026-11-21: [research/supplements/2026-11-21-llm-as-judge.md](../../research/supplements/2026-11-21-llm-as-judge.md). Exercises and mastery checks are proposed designs, not sourced claims. Updated 2026-12-11 after the [primer review](../../docs/audits/2026-12-11-ai-application-testing-review.md)._

**Owns:** judge design and validation; see also [judge-bias-and-calibration](judge-bias-and-calibration.md), [production-evals-with-judges](../06-production/production-evals-with-judges.md).

## Learning objectives
You can:
- Write a judge prompt with a rubric, a reasoning step and a strict output format.
- Validate a judge against held-out human labels with TPR, TNR and kappa, iterating the rubric on a separate development set, and correct a judge-measured pass rate for the judge's errors.
- Compare binary, Likert and pairwise judging formats and choose one for a task.
- Critique a judge setup (unvalidated, same model family as the generator, uncontrolled versioning) and decide whether it is fit for regression gating.

**Done bar.** Practiced: the judge prompt; TPR, TNR, kappa and confusion matrices on a held-out test split for two judge models on 50 labeled outputs; one rubric iteration made on the development split, with its effect on agreement; and a corrected pass rate with a bootstrap interval. Mastered: written answers to all four mastery-check questions, checked against Zheng et al., Liu et al., Kim et al., Shankar et al., Rogan and Gladen, and the Anthropic and OpenAI guides, plus a design or critique of a real judge that decides whether it can gate releases and states the trade-off between cost, bias and agreement.

## Why it matters
- Strong LLM judges can approximate human preference at scale.
- Zheng et al. report GPT-4 judges reaching over 80% agreement with controlled and crowdsourced human preferences, the same level as human-human agreement; on MT-bench without ties, GPT-4 agreed with humans 85% versus 81% human-human (section 4.2, Table 5) ([Zheng et al. 2023](https://arxiv.org/abs/2306.05685)).
- G-Eval has the LLM generate chain-of-thought evaluation steps, scores in a form-filling paradigm, and takes a probability-weighted sum of score tokens (section 2); it reports Spearman 0.514 with humans on SummEval with GPT-4 (Table 1) ([Liu et al. 2023](https://arxiv.org/abs/2303.16634)).
- Prometheus (open 13B judge trained on the 100K-response Feedback Collection; inputs are instruction, response, custom score rubric and a score-5 reference answer) reports Pearson 0.897 with humans on 45 custom rubrics (GPT-4 0.882, ChatGPT 0.392; section 5.1, Figure 4) ([Kim et al. 2023](https://arxiv.org/abs/2310.08491)).
- Vendor guidance: have detailed, clear rubrics; be empirical or specific (e.g. output only 'correct' or 'incorrect', or a 1-5 scale); encourage reasoning before the score; and it is "generally best practice to evaluate with a different model from the one used to generate the evaluated output" (Tips for LLM-based grading and code examples, [Anthropic docs](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)).
- OpenAI: "use the most capable model to grade if you can", add reasoning before scoring, "use pairwise comparison or pass/fail for more reliability", and validate agreement against human labels before optimizing for cost ([OpenAI guide](https://developers.openai.com/api/docs/guides/evaluation-best-practices)).
- Validation procedure from practitioners: split labelled examples into training, development and test sets, revise the judge prompt against the development set, set the test set aside until finished, and track TPR ("how many actual failures the evaluator catches") and TNR ("how many good outputs the evaluator correctly passes") ([Husain & Shankar, evals FAQ, practitioner](https://hamel.dev/blog/posts/evals-faq/how-do-i-know-if-i-can-trust-my-automated-eval.html)). Report both rates, not accuracy alone: when most outputs pass, a judge that always says pass has high accuracy and catches nothing (author judgement; see [ml-metrics](../01-foundations/ml-metrics.md)).
- A judge's raw pass rate is biased by its errors. The Rogan–Gladen estimator from screening-test epidemiology corrects it: θ = (p_obs + TNR − 1) / (TPR + TNR − 1), valid when TPR + TNR > 1 ([Rogan & Gladen 1978](https://doi.org/10.1093/oxfordjournals.aje.a112510)). The `judgy` package, by Shankar, implements this with a bootstrap confidence interval ([judgy on PyPI, practitioner](https://pypi.org/project/judgy/)).
- Fix which class is positive before reporting. The FAQ above treats failure as positive (TPR = failures caught). In the correction formula, with p_obs the observed pass rate, TPR has to be the share of true passes the judge passes (author judgement, from the form of the formula). Plugging in rates from the other convention gives a wrong corrected rate.

## Common failure modes
- Position, verbosity and self-enhancement bias, plus limited math and reasoning grading (default prompt failed 14 of 20 math judgments; reference-guided grading cut this to 15%) (sections 3.3-3.4, [Zheng et al.](https://arxiv.org/abs/2306.05685)).
- Possible bias toward LLM-generated text, which the authors call "a preliminary study" (section 4, [G-Eval](https://arxiv.org/abs/2303.16634)).
- Proprietary judges are closed-source, have uncontrolled versioning and prohibitive costs (section 1, [Prometheus](https://arxiv.org/abs/2310.08491)).
- LLM evaluators "inherit all the problems of the LLMs they evaluate, requiring further human validation"; criteria drift: "users need criteria to grade outputs, but grading outputs helps users define criteria" (qualitative study with 9 practitioners, section 6) ([Shankar et al.](https://arxiv.org/abs/2404.12272)).
- Reporting accuracy or percent agreement on an imbalanced label set, so a judge that never fails anything looks good (author judgement).
- Iterating the judge prompt on the same labels used to report its agreement, which overfits the judge ([Husain & Shankar, evals FAQ, practitioner](https://hamel.dev/blog/posts/evals-faq/how-do-i-know-if-i-can-trust-my-automated-eval.html)).
- Reporting the judge's raw pass rate as the system's pass rate, with no correction or interval ([judgy on PyPI, practitioner](https://pypi.org/project/judgy/)).

## Practice exercise (2-3 h)
Take 50 outputs from a small task with your own pass/fail labels, and split them into a development set (30) and a test set (20). Write a judge prompt with a rubric, a reasoning step and a strict output format. Run it with two judge models, and iterate the rubric once using the development set only. On the test set, report TPR and TNR (pass as the positive class), kappa and the confusion matrix. Then run the judge on all 50 outputs and correct its pass rate with the Rogan–Gladen formula, with a bootstrap interval.

## Mastery check
1. Why validate a judge against human labels before using it for regression gating?
2. Compare binary, Likert and pairwise judging formats.
3. Show what changes when the judge shares a model family with the generator.
4. A judge passes 92% of outputs. On held-out labels its TPR is 0.95 and its TNR is 0.70, with pass as the positive class. What is the corrected pass rate, and why is its interval wide when the test set is small?

## Sources
- [Zheng et al. 2023, MT-Bench paper](https://arxiv.org/abs/2306.05685)
- [Liu et al. 2023, G-Eval](https://arxiv.org/abs/2303.16634)
- [Kim et al. 2023, Prometheus](https://arxiv.org/abs/2310.08491)
- [Shankar et al. 2024, Who Validates the Validators?](https://arxiv.org/abs/2404.12272)
- [Anthropic, develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- [OpenAI, evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [Rogan & Gladen 1978, Estimating prevalence from the results of a screening test](https://doi.org/10.1093/oxfordjournals.aje.a112510)
- practitioner: [Husain & Shankar, How do I know if I can trust my automated eval?](https://hamel.dev/blog/posts/evals-faq/how-do-i-know-if-i-can-trust-my-automated-eval.html)
- practitioner: [judgy (PyPI)](https://pypi.org/project/judgy/)
