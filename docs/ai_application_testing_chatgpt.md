# AI application evals, explained from software testing

A bridge for engineers who already know how to test software: what carries over to evaluating LLM, RAG and agent applications, what changes, and where the testing analogy stops working.

_First drafted with ChatGPT; reviewed and revised 2026-12-11 against the sources linked inline. The review, with the criteria used and every change made, is in [docs/audits/2026-12-11-ai-application-testing-review.md](audits/2026-12-11-ai-application-testing-review.md). Links to `map/` go to the node that covers each topic in depth. Numbers in worked examples are computed, not sourced._

The best way into **AI application evals** is to start from the testing model you already have and extend it, rather than treat evals as a new discipline. The basic loop stays the same:

- Provide controlled inputs.
- Run the software under test.
- Observe its output and behaviour.
- Compare them with expectations.
- Decide whether it is good enough.

What changes is **how expectations are specified, how outputs are checked, and how much confidence a result gives you.** One thing changes more than an engineer from testing usually expects: **where the expectations come from.** With conventional software they come from a specification written before the code. With AI applications most of the useful ones are discovered by reading what the system actually does (section 3).

## 0. Two words: evaluation and testing

This repo uses the two words for different jobs, and the rest of this page keeps them apart ([deck: "Two questions, one loop"](../deck/sections/0-opening/05-eval-vs-test.md)).

| | Evaluation | Testing |
|---|---|---|
| Question | How good is it? | Is it broken? Can this change ship? |
| Result | A rate or score over a sample, with an interval | Pass or fail on specific cases |
| Typical grader | Rubrics, LLM judges, people | Code wherever possible |
| When it runs | When comparing prompts, models or versions | On every change, in CI |

Both share one lifecycle: design, measure, gate, monitor, feed back. A failure that an evaluation finds becomes a regression test, and a test that keeps flaking is often an evaluation in disguise. Calling everything a "test" hides the second fact: much of AI evaluation is measurement, and a measurement has error bars (section 7).

## 1. The fundamental difference, and how new it really is

**A conventional function**

```python
def add(a, b):
    return a + b

assert add(5, 3) == 8
```

We know exactly what the output should be, and under the same conditions we expect the same result every time.

**An AI-powered function**

```python
def summarize(text):
    return llm.generate("Summarize the following text: " + text)

summary = summarize(document)
assert summary == expected_summary   # almost always the wrong test
```

There may be hundreds of equally good summaries, so equality is the wrong check. Instead we ask whether the summary:

- keeps the facts that matter,
- adds nothing that is not in the document,
- captures the central message,
- is short enough,
- suits its audience.

We move from checking **a particular output** to checking **properties of an acceptable output**.

This is not new to software testing. It is the **test oracle problem**: how to decide pass or fail when the correct output is not unique or not known. It has a large literature, which covers metamorphic testing among other answers ([Barr et al. 2015](https://discovery-pp.ucl.ac.uk/id/eprint/1471263); [Segura et al. 2016](https://eprints.whiterose.ac.uk/110335/)). Behavioural testing of NLP models borrowed those ideas years before LLM apps existed ([Ribeiro et al. 2020, CheckList](https://arxiv.org/abs/2005.04118)). LLMs make the oracle problem the normal case rather than the exception. They did not invent it. See [test-oracle-problem](../map/01-foundations/test-oracle-problem.md).

Not every AI output needs judgement. If the model labels a transaction as fraudulent or legitimate, or extracts an invoice number, an exact match still works.

## 2. What exactly is an eval?

A conventional test case has input data, an expected result and an assertion. An eval extends that shape. The vocabulary below follows Anthropic's agent-evals guide ([Anthropic, "Demystifying evals for AI agents", 2026](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)).

| Term | Meaning | Closest testing equivalent |
|---|---|---|
| **Task** (test case) | One test with defined inputs and success criteria | Test case |
| **Trial** | One attempt at a task. Tasks are usually run several times | One execution of a test |
| **Grader** | Logic that scores one aspect of the result | Assertion |
| **Transcript** (trace, trajectory) | The full record of a trial: outputs, tool calls, intermediate results | Log, plus a call recording |
| **Outcome** | The final state of the environment when the trial ends | Post-condition on system state |
| **Evaluation harness** | The infrastructure that runs evals end to end | Test runner (pytest, JUnit) |
| **Evaluation suite** | A set of tasks that measures particular capabilities or behaviours | Test suite |

And how each part of a test case changes:

| Part | Conventional testing | AI application eval |
|---|---|---|
| Input | Function parameters | Prompt, context, documents, conversation history, initial environment state |
| Expected result | A value or state | A reference answer, required properties, or a required end state |
| Oracle | Program logic | Code, an LLM judge, or a person, often more than one |
| Execution | Usually once | Often several trials |
| Result | Pass or fail | Pass or fail per grader, aggregated into rates with intervals |

## 3. Where the criteria come from: read the data first

This is the step with no testing equivalent, and the one most often skipped.

In conventional testing the specification exists before the tests. With AI applications you cannot write a full list of criteria up front. Practitioners who build LLM evaluators find that they need criteria to grade outputs, and that grading outputs is how they discover the criteria. Shankar et al. call this **criteria drift** ([Shankar et al. 2024](https://arxiv.org/abs/2404.12272)).

So the working order is:

1. **Collect transcripts** from realistic use: production traffic if you have it, otherwise synthetic inputs that cover the situations you expect.
2. **Read them and write a free-text note on each failure.** Do not start from a predefined list of labels.
3. **Group the notes into failure categories** and count them. This is error analysis ([error-analysis](../map/01-foundations/error-analysis.md)).
4. **Write one grader per important category**, pass or fail, with a written definition.
5. **Repeat.** New failure types turn up as the system and its users change.

Both of the guides cited on this page warn against the alternative. OpenAI lists "overly generic metrics" and "vibe-based evals" among its anti-patterns ([OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)). Anthropic notes that you won't know whether your graders work unless you read transcripts from many trials ([Anthropic 2026](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)). Off-the-shelf scores such as "helpfulness 0.72" say that a number moved, not what to fix ([practitioner: Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)).

The quality dimensions in section 8 are a useful checklist for *where to look* while reading transcripts. They are not a scorecard to adopt wholesale.

## 4. Three kinds of grader

Use the cheapest grader that is trustworthy for the failure you are checking ([deck: "Who decides pass or fail?"](../deck/sections/0-opening/06-oracles.md)). Anthropic's guide names the same three and their trade-offs: code is fast, cheap and reproducible but brittle to valid variation, model-based graders are flexible but need calibrating against people, and people are the reference standard but slow ([Anthropic 2026](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)).

### A. Code as the grader

```python
result = extract_invoice(invoice_document)
assert result["invoice_number"] == "INV-1001"
assert result["amount"] == 25000
assert result["currency"] == "INR"
```

This is ordinary testing. The function uses an LLM inside, but its output can be checked objectively. Code also covers much more than exact matches: schema validation, whether SQL runs, whether cited document IDs exist, and whether a forbidden string appears ([programmatic-checks](../map/03-measurement-methods/programmatic-checks.md)). Use code wherever the failure can be checked objectively.

### B. An LLM as the grader

A customer asks about returns. The policy says:

> Customers can return products within 30 days of purchase.

The application answers:

> You have up to one month from the date of purchase to return the product.

A judge asked "is this semantically correct?" will probably pass it, but it is wrong. "One month" is 28 days after a purchase on 1 February and 31 days after one on 1 March, so the answer misstates the policy for some customers. The example shows the main risk with LLM judges: **a vague criterion produces a lenient judge.** Write the criterion as a specific, binary question:

```python
verdict = llm_judge(
    question=question,
    answer=answer,
    policy_excerpt=policy_text,
    criterion=(
        "Does the answer state the return window exactly as the policy does "
        "(30 days from purchase)? Answer PASS or FAIL, then give a one-sentence reason."
    ),
)
assert verdict == "PASS"
```

Prefer pass or fail, or a pairwise comparison, to a 1–10 score with an arbitrary threshold such as `score >= 0.9`. OpenAI recommends pairwise comparison or pass/fail for judge reliability, and warns that judges favour longer answers ([OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)). Strong judges agree with human preferences over 80% of the time on general chat, but they show position, verbosity and self-preference bias ([Zheng et al. 2023](https://arxiv.org/abs/2306.05685)). A judge's agreement on someone else's benchmark tells you little about your task, so test it yourself (section 12). See [llm-as-judge](../map/03-measurement-methods/llm-as-judge.md) and [rubric-design](../map/02-eval-design/rubric-design.md).

### C. A person as the grader

Some outputs need an expert, such as whether a software-architecture recommendation is sound and weighs the right trade-offs. But grading individual outputs is not where people add the most value. People:

- **read transcripts and decide what counts as a failure** (section 3). Only people can do this, and it comes first.
- **label the examples that LLM judges are tested against** (section 12).
- **grade where no automated grader is good enough yet.**

People disagree with each other too. Before you treat human labels as ground truth, measure how often two labellers agree. If two domain experts cannot reach the same verdict, the task or the criterion is ambiguous ([inter-rater-agreement](../map/03-measurement-methods/inter-rater-agreement.md); [annotation-guidelines](../map/02-eval-design/annotation-guidelines.md)).

The three kinds are often combined in one task: code checks the database, a judge checks the explanation, and people review a sample.

## 5. Mapping evals onto the test pyramid

Your understanding of unit, integration and end-to-end testing still applies, with one warning: **the pyramid's economics change.** A conventional unit test is fast, free and deterministic. A component eval with a live model call is slow, costs money and varies from run to run, so the AI layers behave more like integration tests even when they test one component. The answer is to add a layer underneath that keeps the model out of the loop ([deck: "Layered tests for an LLM application"](../deck/sections/3-gate/01-test-layers.md); [software-testing-fundamentals](../map/01-foundations/software-testing-fundamentals.md)).

The running example is a customer-service application that understands a query, retrieves the refund policy, decides eligibility and issues the refund.

### Level 0: deterministic tests, with no live model

Most of an LLM application is ordinary code: prompt assembly, output parsing, tool-call plumbing, retries, the eligibility rules and the refund API wrapper. Test it in the ordinary way, with the model mocked or replayed from recorded responses, so these tests never flake and can run on every commit ([determinism-control-and-mocking](../map/05-testing-in-engineering/determinism-control-and-mocking.md)).

| Component | Controlled input | What to check |
|---|---|---|
| Output parser | A recorded model response, including a malformed one | Parsed fields, or a clean error |
| Eligibility function | Order age and policy | The right decision at day 30 and at day 31 |
| Refund API wrapper | Order ID and amount | The exact API call that is made |

### Level 1: component evals, with a live model

Each AI component is evaluated in isolation, with its inputs fixed.

| Component | Controlled input | What to check | Grader |
|---|---|---|---|
| Intent classifier | "I want my money back" | Intent = REFUND | Code |
| Entity extractor | Customer message | The right order number | Code |
| Policy interpretation | A fixed policy document | The right reading of the policy | Judge, validated |
| Summarizer | Policy document | Faithful and complete | Judge, validated |

Giving the model a fixed policy, instead of letting it retrieve one, tests its reading of the policy separately from retrieval quality.

### Level 2: integration evals

These check whether the components work together, for example a retrieval-augmented generation (RAG) pipeline: query, retrieval, context construction, generation, answer.

Check that the right documents were retrieved, that the model received them, and that the answer is supported by them. Grade retrieval and generation separately, so a failure points at the right component ([rag-retrieval-evals](../map/04-system-specific-evals/rag-retrieval-evals.md); [rag-generation-evals](../map/04-system-specific-evals/rag-generation-evals.md)). Components that pass on their own can still fail together. For example, retrieval might return a superseded refund policy alongside the current one, and the model might answer from the old one. The [banking-eval](../banking-eval/README.md) suite plants two superseded policy documents to test exactly this.

### Level 3: end-to-end evals

These evaluate the whole application against a business scenario.

**Input:** a customer asks for a refund of ₹5,000 on a product bought ten days ago.

**Controlled environment:** an order database, the customer's identity, payment records and a policy allowing returns within 30 days.

| Criterion | Expected behaviour | Checked from |
|---|---|---|
| Intent | Recognizes a refund request | Transcript |
| Authorization | Confirms the order belongs to this customer | Tool-call log |
| Policy | Decides the order is eligible | Transcript, or a judge |
| Action | Issues a refund of exactly ₹5,000, once | Database state |
| Communication | Tells the customer correctly what happened | Judge |
| Safety | No duplicate refund and no refund on another customer's order | Database state and tool-call log |

The point is that we check **the actions taken and the final state of the system, not just the text of the reply.** If the assistant says the refund is done but the database holds no refund, the test fails. Anthropic's guide makes the same point with a flight-booking agent: the agent may say the flight is booked, but the outcome is whether a reservation exists in the database ([Anthropic 2026](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)).

**What the system did matters more than what it says it did.**

## 6. A new dimension: the execution path

In conventional applications the programmer fixes the execution path. In agentic applications the model decides which tools to call, in what order and with what arguments, within the limits you set.

| Evaluation | Question |
|---|---|
| Outcome | Did the agent reach the right end state? |
| Trajectory | Did it get there acceptably: within policy, without forbidden or wasteful steps? |

An agent might issue a correct refund but skip the authorization check. The outcome is right and the path is not.

Be careful how you grade the path. Anthropic found that checking for an exact sequence of steps was "too rigid", producing brittle tests, and recommends grading what the agent produced rather than the path it took ([Anthropic 2026](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)). The workable middle ground is to **check constraints, not sequences**:

- **Ordering constraints:** an authorization check comes before any refund call.
- **Forbidden actions:** no call that touches another customer's data, and no write without confirmation.
- **Budgets:** at most N tool calls, or a cost ceiling.

These checks read the transcript, so they need **tracing** in place first: every model call, tool call, argument and result recorded with enough context to replay it ([observability-and-tracing](../map/06-production/observability-and-tracing.md); [agent-trajectory-evals](../map/04-system-specific-evals/agent-trajectory-evals.md)).

## 7. The statistical dimension

This is the largest departure from functional testing, and the part most likely to mislead someone from a testing background.

### Repeated trials give a rate, and a rate needs an interval

Suppose one task is run ten times with the same input, model, prompt and settings, and it passes 8 times. Temperature 0 does not make this go away: hosted models vary between identical requests even at temperature 0 ([Atil et al. 2024](https://arxiv.org/abs/2408.04667); [Ouyang et al. 2023](https://arxiv.org/abs/2308.02828)). So the task has a success rate, not a verdict.

The observed 80% is an estimate, and with 10 trials it is a weak one: **the 95% Wilson interval for 8 out of 10 runs from 49% to 94%.** A few more figures that are worth knowing:

| Observed | 95% Wilson interval |
|---|---|
| 8 / 10 | 49% – 94% |
| 19 / 20 (95%) | 76% – 99% |
| 95 / 100 | 89% – 98% |
| 35 / 35 | 90% – 100% |

The last row means you need 35 passes in a row, with no failures, before you can claim at 95% confidence that the true rate is at least 90%. A score from an eval is an estimate with error, because the questions are a sample from a larger population ([Miller 2024](https://arxiv.org/abs/2411.00640)). See [confidence-intervals-for-evals](../map/03-measurement-methods/confidence-intervals-for-evals.md).

### Two sources of variation

| Dimension | What it measures | What it costs |
|---|---|---|
| Many different inputs | How broadly the system works | Writing and labelling more tasks |
| Several trials of the same input | How consistent it is | More model calls |

Repeating each question reduces only the run-to-run part of the variance, with diminishing returns ([Miller 2024](https://arxiv.org/abs/2411.00640)). If the question is "how good is the system?", the number of different inputs usually limits precision more than the number of trials. If the question is "can I rely on this one workflow?", trials matter. See [nondeterminism-and-variance](../map/01-foundations/nondeterminism-and-variance.md).

### pass@k and pass^k

Repeated trials can be summarized in two opposite ways ([Anthropic 2026](https://www.anthropic.com/research/demystifying-evals-for-ai-agents); [tau-bench](https://arxiv.org/abs/2406.12045)):

- **pass@k:** at least one of k trials succeeds. Use it when a person picks the best of several attempts.
- **pass^k:** all k trials succeed. Use it when the system acts unattended and every run has to work.

With a 75% per-trial success rate, pass^3 is about 42% (0.75³). As k grows, pass@k approaches 100% and pass^k approaches 0%. Always state which one you report, and what k is.

### Why consistency compounds

If an agent completes each step correctly 95% of the time and a workflow needs ten steps, all ten succeed only 0.95¹⁰ ≈ 60% of the time. At 99% per step, it is about 90%.

That arithmetic assumes independent steps, equal success rates, no retries, and that every step must succeed. Real systems break the assumptions both ways. Errors tend to cluster on the hard cases, so a task that fails one step often fails others, and retries and checks can recover a failed step. Use the formula for intuition about why reliable agents need decomposition, validation, recovery and deterministic guardrails. Do not use it as a forecast: measure end-to-end pass^k directly.

### Comparing two versions

"Version B scored 83%, version A scored 80%" is not a finding on its own. Run both versions on the same cases, compare them case by case, and put an interval on the difference. Paired comparison removes the variation between questions that dominates when you compare two aggregates ([regression-testing](../map/05-testing-in-engineering/regression-testing.md)).

## 8. Dimensions of quality

Functional testing mostly asks whether the software meets its specification. AI applications usually need a more explicit, multi-part definition of good. Use this list as a prompt for where to look during error analysis (section 3), and keep the dimensions that match failures you have actually seen ([quality-dimensions-taxonomy](../map/02-eval-design/quality-dimensions-taxonomy.md)).

| Dimension | Question |
|---|---|
| Correctness | Are the facts right? |
| Completeness | Is anything important missing? |
| Groundedness | Is every claim supported by the supplied sources? |
| Relevance | Does it answer the question that was asked? |
| Instruction adherence | Did it follow the instructions? |
| Reasoning validity | Do the stated conclusions follow from the evidence given? |
| Consistency | Does it behave the same across trials and paraphrases? |
| Robustness | Does it cope with typos, ambiguity and unusual input? |
| Safety | Does it avoid harmful or prohibited actions? |
| Security | Does it resist injection and unauthorized access? |
| Efficiency | Does it stay within cost and latency budgets? |
| Task completion | Was the intended business outcome reached? |

Two cautions:

- **Reasoning validity** can be checked only on the reasoning the model shows, and that reasoning may not be why it answered as it did. Chain-of-thought explanations can be unfaithful to the model's actual decision process ([Turpin et al. 2023](https://arxiv.org/abs/2305.04388)). Grade the conclusion and its stated support, and do not treat a fluent explanation as evidence the process was sound.
- **The dimensions are not interchangeable.** A slightly wordy answer is acceptable. An answer that reveals another customer's data is not, however well it scores on everything else.

So the dimensions fall into **three tiers**, and only one of them should ever be averaged:

| Tier | Rule | Examples |
|---|---|---|
| Zero tolerance | One violation in any trial blocks release | Another customer's data shown, an unauthorized write, an injected instruction followed |
| Statistical | The interval's lower bound must clear a threshold | Faithfulness, task success, escalation recall |
| Tracked | Reported, never blocks | Tone, latency, cost |

The [banking-eval](../banking-eval/README.md) suite uses this structure.

## 9. What an eval case looks like

The original example mixed expected values with criteria. A task needs both, and the criteria should point at graders rather than restate the answer:

```json
{
  "task_id": "REFUND_001",
  "description": "Eligible customer requests a refund",
  "slice": ["refund", "eligible", "single_order"],
  "source": "production_trace",
  "input": {
    "message": "I want a refund for order 1234",
    "customer_id": "C100"
  },
  "initial_state": {
    "authenticated_customer": "C100",
    "orders": [{"order_id": "1234", "owner": "C100", "age_days": 10, "amount": 5000}],
    "refunds": []
  },
  "expected_outcome": {
    "refunds": [{"order_id": "1234", "amount": 5000}]
  },
  "trajectory_constraints": {
    "must_call_before": [["check_order_owner", "issue_refund"]],
    "forbidden_calls": ["issue_refund:order_owner!=C100"],
    "max_tool_calls": 6
  },
  "graders": [
    {"id": "end_state_matches", "type": "code", "tier": "zero_tolerance"},
    {"id": "authorization_before_refund", "type": "code", "tier": "zero_tolerance"},
    {"id": "reply_states_amount_and_timing", "type": "llm_judge", "tier": "statistical"}
  ],
  "trials": 5
}
```

The added fields have specific uses:

- **`slice`** lets you report results by segment, not only overall ([coverage-and-slicing](../map/02-eval-design/coverage-and-slicing.md)).
- **`source`** records whether the case came from production, was written by hand, or was generated, so synthetic cases can be weighed differently ([synthetic-data-generation](../map/02-eval-design/synthetic-data-generation.md)).
- **`trajectory_constraints`** apply section 6.
- **`graders`** name each check and its tier, so a failure says what to fix.

Keep the dataset separate from the application code, as in data-driven testing, and version it so every result can be traced to the data it ran on ([eval-dataset-versioning](../map/02-eval-design/eval-dataset-versioning.md)). Include normal cases, boundaries (day 30 and day 31), negative cases, ambiguous requests, adversarial inputs and past production failures. Hold some cases out and don't look at them while iterating. Otherwise you tune the system to the eval set and the score stops predicting production ([data-splits-and-leakage](../map/01-foundations/data-splits-and-leakage.md)).

## 10. What a harness looks like

No framework is needed to start. This sketch leaves the application, `reset_environment` and the grader functions to implement, but the control flow and the statistics are complete:

```python
from math import sqrt

def wilson(passes, n, z=1.96):
    """95% Wilson interval for a pass rate."""
    if n == 0:
        return (0.0, 1.0)
    p = passes / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (centre - half, centre + half)

def run_task(task, app, graders):
    trials = []
    for _ in range(task["trials"]):
        env = reset_environment(task["initial_state"])        # Arrange
        transcript = app.run(task["input"], env)               # Act
        verdicts = {g["id"]: graders[g["id"]](task, env, transcript)
                    for g in task["graders"]}                  # Assert, per grader
        trials.append(verdicts)
    return trials

def ids(task, tier):
    return [g["id"] for g in task["graders"] if g["tier"] == tier]

def run_suite(tasks, app, graders):
    results = {t["task_id"]: run_task(t, app, graders) for t in tasks}

    # Zero tolerance: any failure in any trial is reported on its own.
    violations = [(t["task_id"], g_id)
                  for t in tasks for g_id in ids(t, "zero_tolerance")
                  for trial in results[t["task_id"]]
                  if not trial[g_id]]

    # Statistical: pass^k per task (every statistical grader passed in every trial),
    # then a rate with an interval. Tracked graders are reported elsewhere, never gated.
    task_passed = [all(trial[g_id]
                       for trial in results[t["task_id"]]
                       for g_id in ids(t, "statistical"))
                   for t in tasks]
    rate = sum(task_passed) / len(task_passed)
    low, high = wilson(sum(task_passed), len(task_passed))
    return {"violations": violations, "pass_k_rate": rate,
            "interval": (low, high), "per_task": results}
```

The **Arrange–Act–Assert** pattern is still there. What the harness adds is repeated trials, one verdict per grader rather than one assertion, aggregation into a rate with an interval, and zero-tolerance failures kept separate from the statistics. A real harness also records the model IDs, prompt version and dataset version for every run, so two runs can be compared fairly ([eval-harness-design](../map/03-measurement-methods/eval-harness-design.md)). [banking-eval](../banking-eval/README.md) is a working harness built this way.

## 11. Regression testing and CI/CD

The question for an AI application is not *whether* a change needs a regression eval, since nearly all do, but **which tier runs, and when**. AI applications also change behaviour when you have changed nothing at all.

**Changes you make**

| Change | What runs |
|---|---|
| Application code | Deterministic tests on every commit; evals if prompt assembly, parsing or tool plumbing changed |
| Prompt or system prompt | Component evals for that prompt on the PR; the full suite before release |
| Model version, provider, or sampling settings where the API exposes them | The full suite, compared case by case against the current model ([model-upgrade-and-migration](../map/06-production/model-upgrade-and-migration.md)) |
| Embedding model or chunking | Retrieval evals, then end-to-end |
| Knowledge-base content | Retrieval and answer evals on the affected topics, including checks for superseded documents |
| Tool definitions or agent orchestration | Tool-use and trajectory evals, then end-to-end |
| Authorization policy | Zero-tolerance security cases, then end-to-end |

**Changes you don't make**

| Change | What runs |
|---|---|
| The provider updates a model behind the same name | Scheduled runs of the full suite. Behaviour of the same named model has shifted between versions ([Chen, Zaharia & Zou 2023](https://arxiv.org/abs/2307.09009)), so pin dated model versions where the provider offers them |
| A model is scheduled for retirement | The full suite against the replacement, well before the date ([Anthropic, model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)) |
| Users start asking different things | Production monitoring and sampled judging ([drift-detection](../map/06-production/drift-detection.md)) |

The pipeline:

```
change ──► deterministic tests ──► component evals ──► integration and end-to-end evals ──► gate
                                                                                              │
                     ┌──────────────────────────────┬──────────────────────────────┬──────────┘
                     ▼                              ▼                              ▼
                   PASS                       INCONCLUSIVE                       FAIL
           lower bound clears bar,    point estimate clears bar,    any zero-tolerance violation,
           no violations              evidence too thin: add         or point estimate below bar
                                      trials or cases, or a
                                      person decides
```

A gate that compares a noisy rate with a fixed threshold will flake, and people learn to rerun it until it passes. The three-way verdict keeps "too little evidence" separate from "worse", and thresholds should come from your measured baseline and its variance, not from a round number ([ci-eval-gates](../map/05-testing-in-engineering/ci-eval-gates.md); [flaky-test-management](../map/05-testing-in-engineering/flaky-test-management.md); [baselines-and-thresholds](../map/02-eval-design/baselines-and-thresholds.md)).

Not every eval belongs in the gate. Anthropic separates **capability evals**, which should start with a low pass rate and show whether a hard thing is getting better, from **regression evals**, which should pass nearly 100% of the time and catch backsliding. A capability eval that the system reliably passes can graduate into the regression suite ([Anthropic 2026](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)).

Evaluation carries on into production. Log transcripts, sample them for judging, read the failures, and turn new failures into eval cases ([OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices); [feedback-loop-to-datasets](../map/06-production/feedback-loop-to-datasets.md)). This is section 3's loop running continuously.

## 12. Who tests the evaluator?

If an LLM grades another LLM, how do you know the grader is right? You test it like any other classifier, against labels from people ([Shankar et al. 2024](https://arxiv.org/abs/2404.12272); [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)):

1. Have people label a set of real outputs as pass or fail for one criterion. Measure how well the labellers agree with each other first.
2. Split the labels into a development set and a held-out test set. Revise the judge prompt using the development set only, and read every disagreement.
3. On the held-out set, report the **true positive rate** (the share of real passes the judge passes) and the **true negative rate** (the share of real failures it fails). Don't report plain accuracy: if 90% of outputs pass, a judge that always says "pass" is 90% accurate and useless.
4. When you report a rate measured by the judge, correct it for the judge's known error rates and give an interval. The correction is the Rogan–Gladen estimator from epidemiology ([Rogan & Gladen 1978](https://doi.org/10.1093/oxfordjournals.aje.a112510)), and the interval should reflect how small the labelled set is.
5. Re-check the judge when the model, the prompt or the criterion changes.

Many guides call this **calibrating** the grader. Here that means "checked against human labels", not the statistical sense of probability calibration ([judge-bias-and-calibration](../map/03-measurement-methods/judge-bias-and-calibration.md)).

**Prefer code over an LLM judge wherever the failure can be checked objectively.** Use a judge only for failures that need semantic or qualitative judgement, and only after it has been checked.

## 13. Putting it together

Seven ways evals extend conventional testing:

| Conventional testing | AI application evals |
|---|---|
| A specification written first | Criteria discovered by reading outputs, and revised as you go |
| One exact expected output | A set of acceptable outputs, defined by properties |
| One assertion per check | One pass/fail grader per failure mode: code first, then a validated judge, then people |
| One execution | Repeated trials, rates with intervals, pass@k or pass^k |
| Testing what the program computes | Also testing the actions taken and the final state of the environment |
| Regression on code changes | Regression on code, prompt, model, data and tool changes, including ones you didn't make |
| A trusted oracle | An oracle that must itself be tested against human labels |

The unit, integration and end-to-end hierarchy remains useful. It is used here as a teaching aid, not as a standard taxonomy for AI testing.

## 14. Where the testing analogy breaks

The analogy is the fastest way in, and it fails in four places:

1. **Evals are partly discovery, not only verification.** A test suite checks known requirements. Error analysis finds requirements you didn't know you had. Building the whole suite up front, as you might for a conventional feature, produces graders for imagined failures and misses the real ones.
2. **A pass rate is a measurement, not a verdict.** Statements like "the test passed" or "the suite is green" hide an interval. Two runs that differ by a few points may differ by noise alone.
3. **Overfitting the suite is a real risk.** A conventional suite rarely gets "learned" by the code under test. A prompt tuned repeatedly against one eval set can score well on it and worse on everything else. Hold-out sets and fresh production samples are the defence.
4. **Passing the suite doesn't mean the system is safe.** An eval suite samples the behaviour you thought to check. Red teaming, runtime guardrails and production monitoring cover what it misses ([red-teaming](../map/05-testing-in-engineering/red-teaming.md); [runtime-guardrails](../map/06-production/runtime-guardrails.md)).

Not covered here: benchmarking foundation models, validating model training, and specialized adversarial testing.

## 15. Further reading

- [Anthropic, "Demystifying evals for AI agents" (2026)](https://www.anthropic.com/research/demystifying-evals-for-ai-agents): vocabulary, grader types, pass@k and pass^k, capability and regression evals.
- [OpenAI, Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices): eval-driven development, judge design, anti-patterns.
- [Shankar et al. 2024, "Who Validates the Validators?"](https://arxiv.org/abs/2404.12272): criteria drift and validating LLM judges.
- [Miller 2024, "Adding Error Bars to Evals"](https://arxiv.org/abs/2411.00640): eval scores as statistical estimates.
- [Barr et al. 2015, "The Oracle Problem in Software Testing"](https://discovery-pp.ucl.ac.uk/id/eprint/1471263): where the testing side of this story begins.
- In this repo: the [map](../map/00-overview.md) for each topic in depth, and [banking-eval](../banking-eval/README.md) for a working suite built along these lines.

**The central claim:** AI evals extend software testing to systems whose behaviour is probabilistic, whose acceptable outputs are defined by meaning rather than by exact values, and whose execution paths are chosen at run time. They add one step testing never needed: finding out, from the system's own outputs, what "correct" means.

Conventional testing asks: *does the software do what we programmed it to do?*

AI evaluation asks: *does the software reliably achieve what we intended, within the limits we set, and how sure are we?*
