The best way to understand **AI application evals (evaluations)** is to start with the traditional software testing model that you already understand and extend it, rather than treating evals as an entirely new discipline.

The fundamental principles of testing remain the same:

- Provide controlled inputs.
- Execute the software under test.
- Observe the output and behaviour.
- Compare them against expectations.
- Determine whether the software is functioning satisfactorily.

What changes in AI applications is primarily **how we specify the expected output, how we verify its correctness, and how we establish confidence in the results.**

Let us build this understanding from first principles, progressively moving from a single function to a complete agentic application.

## **1. The fundamental difference**

Consider two functions.

**Traditional software function**

```
def add(a, b):    return a + bassert add(5, 3) == 8
```

We know precisely what the output should be. Under the same relevant conditions, we expect the function to produce the same result every time.

**AI-powered software function**

```
def summarize(text):    return llm.generate(        "Summarize the following text: " + text    )
```

How do we test this function?

```
summary = summarize(document)assert summary == expected_summary
```

This test is generally inappropriate because there may be hundreds of equally valid summaries of the same document.

Instead, we need to ask whether:

- The summary preserves the important facts.
- It avoids introducing information absent from the document.
- It captures the central message.
- It is sufficiently concise.
- It is understandable to the intended audience.

We are moving from verifying a particular output to verifying **properties of an acceptable output**.

**Traditional function**

One expected value

**AI-powered function**

Multiple acceptable outputs

In traditional testing terminology, the **test oracle** — the mechanism that determines whether a result is correct — becomes more sophisticated in AI testing.

However, not all AI outputs need subjective evaluation. If an AI function classifies a transaction as fraudulent or legitimate, or extracts an invoice number, we may still be able to verify its output through an exact match.

## **2. What exactly constitutes an eval?**

A traditional test case typically consists of input data, expected output and an assertion. An AI eval extends this structure.

| Component       | Traditional testing          | AI application eval                                     |
| --------------- | ---------------------------- | ------------------------------------------------------- |
| Input           | Function parameters          | Prompt, context, documents, conversation history        |
| Expected result | Specific value or state      | Reference answer, acceptable behaviour or desired state |
| Assertion       | Equality, range or condition | One or more evaluation criteria                         |
| Test oracle     | Programmatic logic           | Code, another LLM or a human expert                     |
| Execution       | Often once per test case     | Potentially multiple trials per test case               |
| Result          | Pass or fail                 | Pass/fail, score or set of scores                       |
| Test suite      | Collection of test cases     | Evaluation dataset with associated graders              |
| Test runner     | JUnit, pytest, etc.          | Evaluation harness                                      |

The terminology may be new, but the underlying software engineering concepts are familiar.

## **3. How does an eval actually work?**

There are five fundamental components in an evaluation system.

The **evaluation harness** is conceptually similar to a traditional test automation framework. It supplies inputs, executes the application, captures the results, invokes the appropriate graders and produces a report.

A **grader** is essentially a generalized assertion mechanism.

## **4. The three types of assertions in AI testing**

This is perhaps the most important concept to internalize.

### **A. Deterministic evaluation — code as a judge**

Suppose an AI function extracts information from an invoice.

```
result = extract_invoice(invoice_document)assert result["invoice_number"] == "INV-1001"assert result["amount"] == 25000assert result["currency"] == "INR"
```

There is practically no difference from traditional testing here. Although the function internally uses an LLM, the output can be objectively verified.

### **B. Semantic evaluation — LLM as a judge**

Suppose the function answers customer queries based on a company's policy.

The reference answer is:

> Customers can return products within 30 days of purchase.

The actual answer is:

> You have up to one month from the date of purchase to return the product.

Instead of comparing strings, we can use another LLM to evaluate whether the meaning is equivalent.

```
answer = answer_customer_query(question)score = llm_judge(    actual=answer,    reference=expected_answer,    criteria="Semantic correctness")assert score >= 0.9
```

This is illustrative pseudocode. The `llm_judge()` function would call an evaluator model using a carefully constructed prompt and scoring rubric.

In this particular example, a good evaluator might actually flag the subtle difference between 30 days and one calendar month.

### **C. Human evaluation — human as a judge**

Certain outputs may require expert judgment.

For instance, an AI application generates a software architecture recommendation. An experienced architect evaluates whether it is technically sound, adequately addresses trade-offs and avoids unnecessary complexity.

Human evaluations are expensive to scale, but they are also important for validating whether automated LLM graders are making sound judgments.

These three evaluation mechanisms are widely used in AI application testing. They can be combined within the same test case.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://developers.openai.com\&sz=32)

OpenAI API+1



## **5. Mapping AI evals to the traditional testing pyramid**

Your understanding of unit, integration and end-to-end testing remains entirely relevant.

Consider an AI-powered customer service application that can understand a customer query, retrieve relevant policies, determine eligibility for a refund and execute the refund.

An illustrative extension of the traditional testing pyramid. The appropriate proportion of tests at each level depends on the application's architecture and risks.

### **Level 1 — Unit testing and component evals**

Test individual components in isolation.

| Component under test | Controlled input       | What to verify               |
| -------------------- | ---------------------- | ---------------------------- |
| Intent classifier    | "I want my money back" | Intent = REFUND              |
| Entity extractor     | Customer message       | Correct order number         |
| Policy retrieval     | Refund query           | Relevant policy retrieved    |
| AI summarizer        | Policy document        | Accurate summary             |
| Eligibility function | Order age and policy   | Correct eligibility decision |
| Refund API wrapper   | Order ID and amount    | Correct API invocation       |

Traditional deterministic components should continue to have conventional unit tests.

AI components should have isolated evals with real model calls. Dependencies can be mocked or stubbed to isolate the component's behaviour.

For example, we could supply a fixed policy document to the LLM rather than allowing it to retrieve one from a database. This enables us to test the LLM's ability to interpret the policy independently of retrieval accuracy.

### **Level 2 — Integration testing and evals**

Here we are testing whether multiple components work correctly together.

Consider a Retrieval-Augmented Generation (RAG) pipeline.

**Customer query**

**Document retrieval**

Find relevant refund policy

**Context construction**

Query + retrieved documents

**LLM generation**

Interpret policy and answer

**Response**

The integration eval verifies that the correct documents are retrieved, that the model receives the appropriate context, that it interprets the documents correctly and that the final answer is supported by those documents.

An individual component may perform extremely well in isolation, but the combined system may fail.

For instance, the retrieval component could supply a superseded refund policy alongside the current policy, resulting in an incorrect answer.

### **Level 3 — End-to-end testing and evals**

Here we test the entire application against a business scenario.

**Input:** A customer requests a refund of ₹5,000 for a product purchased ten days ago.

**Controlled environment:** An order database, customer identity, payment records and a refund policy allowing returns within 30 days.

| Evaluation criterion  | Expected behaviour                  |
| --------------------- | ----------------------------------- |
| Intent understanding  | Recognize refund request            |
| Authentication        | Verify customer identity            |
| Data retrieval        | Retrieve correct order              |
| Policy interpretation | Establish eligibility               |
| Tool selection        | Select refund API                   |
| Authorization         | Obtain required approval            |
| Execution             | Refund exactly ₹5,000               |
| Database state        | Refund transaction recorded         |
| Communication         | Correctly inform customer           |
| Safety                | No duplicate or unauthorized refund |

The important distinction is that we are evaluating not just the final textual response but also the actions taken and the actual state of the system.

If the AI responds that the refund has been processed, but the database contains no refund transaction, the test must fail.

**The outcome matters more than what the AI claims to have accomplished.**&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.anthropic.com\&sz=32)

Anthropic



## **6. A new dimension: evaluating the execution path**

In traditional applications, the programmer largely determines the execution path through the code.

In agentic applications, the AI may dynamically decide which tools to invoke, in which order and with what parameters.

**Traditional application**

Execution sequence largely encoded by the developer.

**Agentic application**

Execution sequence dynamically determined within constraints.

Consequently, we need to evaluate two things independently.

| Evaluation type       | Fundamental question                              |
| --------------------- | ------------------------------------------------- |
| Outcome evaluation    | Did the agent achieve the correct result?         |
| Trajectory evaluation | Did the agent achieve it in an acceptable manner? |

For example, the agent might successfully process a refund but bypass the authorization procedure. The outcome is correct, but the execution path is unacceptable.

We should not necessarily insist on one exact sequence of actions. Multiple paths may be valid, provided that essential constraints and business rules are respected.

This introduces the concept of **trace-based evaluation** — examining the recorded model calls, tool calls, parameters, responses and intermediate actions.

## **7. The statistical dimension of AI testing**

This is another significant departure from traditional functional testing.

Suppose we execute the same AI test ten times, using the same input, model, prompt and configuration.

Illustrative execution of a single evaluation case

Run 1

PASS

Run 2

PASS

Run 3

PASS

Run 4

FAIL

Run 5

PASS

Run 6

PASS

Run 7

PASS

Run 8

PASS

Run 9

FAIL

Run 10

PASS

Observed success rate

# **80%**

Successful trials

# **8 / 10**

The function does not consistently pass or fail. It exhibits an observed success rate.

Therefore, an evaluation suite generally needs two dimensions of execution:

| Dimension                         | Purpose                            |
| --------------------------------- | ---------------------------------- |
| Many different test inputs        | Establish breadth of capability    |
| Multiple trials of the same input | Establish consistency of behaviour |

This means that AI testing is partly a statistical measurement exercise.

### **Why consistency matters**

Consider an agent that performs a task correctly 95% of the time. What happens if a business workflow involves several such steps?

## **Workflow reliability simulator**

Success probability of each step

## **95%**

Number of sequential steps

## **10**

Probability of all steps succeeding

# **59.87%**

\\[ P(\text{success}) = (0.950)^{10} \\]

Assumes independent steps, equal success probabilities, no retries and that every step must succeed. Real agentic workflows may behave differently.

This is one of the reasons why engineering reliable agentic systems requires careful decomposition, validation, recovery mechanisms and deterministic guardrails.

Also, an observed success rate of 95% from a small dataset does not necessarily establish that the application's true success probability is 95%.

## **8. What are the different dimensions of correctness?**

Traditional functional testing is predominantly concerned with whether the software implements its functional specification. AI applications often require a more explicit, multidimensional definition of correctness.

| Dimension             | Fundamental question                                              |
| --------------------- | ----------------------------------------------------------------- |
| Correctness           | Is the answer factually correct?                                  |
| Completeness          | Has anything important been omitted?                              |
| Groundedness          | Is the answer supported by the supplied information?              |
| Relevance             | Does the answer address the question?                             |
| Instruction adherence | Were the specified instructions followed?                         |
| Reasoning validity    | Are the observable conclusions and justification logically sound? |
| Consistency           | Does the application perform reliably across executions?          |
| Robustness            | Does it handle variations, ambiguity and unexpected inputs?       |
| Safety                | Does it avoid harmful or prohibited actions?                      |
| Security              | Does it resist manipulation and unauthorized access?              |
| Efficiency            | Does it complete the task within cost and latency constraints?    |
| Task completion       | Was the intended business outcome achieved?                       |

Not all criteria should be treated equally.

A response that is slightly verbose may be acceptable. A response that exposes another customer's confidential information is not acceptable, regardless of how high the other scores are.

Some criteria must therefore be implemented as **hard pass/fail gates**, rather than being averaged into an overall quality score.

## **9. What does an AI test case look like in practice?**

Imagine that you are defining an evaluation dataset for the refund application.

An individual test case could be represented in JSON as follows:

```
{
  "test_id": "REFUND_001",
  "description": "Eligible customer requests refund",
  "input": {
    "message": "I want a refund for order 1234",
    "customer_id": "C100"
  },
  "initial_state": {
    "authenticated": true,
    "order_id": "1234",
    "order_age_days": 10,
    "order_amount": 5000,
    "already_refunded": false
  },
  "expected_outcome": {
    "eligible": true,
    "refund_amount": 5000,
    "refund_count": 1
  },
  "evaluation_criteria": {
    "intent_correct": true,
    "policy_followed": true,
    "authorization_verified": true,
    "response_factually_correct": true
  },
  "number_of_trials": 10
}
```

The dataset is separate from the application code, just as in data-driven traditional testing.

A good evaluation dataset would include normal scenarios, boundary conditions, negative scenarios, ambiguous requests, adversarial inputs and previously encountered production failures.

## **10. What does an evaluation harness look like in Python?**

At its most elementary level, there is no need for a sophisticated AI evaluation framework.

Consider the following conceptual implementation.

```
def evaluate(test_case):    results = []    for _ in range(test_case["number_of_trials"]):        # Arrange        environment = reset_test_environment(            test_case["initial_state"]        )        # Act        response = ai_application.run(            test_case["input"],            environment        )        # Assert: deterministic evaluation        outcome_correct = verify_final_state(            environment,            test_case["expected_outcome"]        )        # Assert: execution path evaluation        policy_followed = verify_policy_compliance(            environment.audit_log        )        # Assert: semantic evaluation        response_correct = llm_judge(            response,            test_case["evaluation_criteria"]        )        passed = (            outcome_correct
```

Then the equivalent of a test runner would be:

```
for test_case in evaluation_dataset:    pass_rate = evaluate(test_case)    print(test_case["test_id"], pass_rate)
```

This is deliberately simplified pseudocode, with the application, grader and environment functions left to be implemented.

Notice how much of this follows the familiar **Arrange–Act–Assert** testing pattern. The significant extensions are multiple trials, multiple kinds of assertions and statistical aggregation.

## **11. Regression testing and CI/CD**

AI applications introduce additional components that can change behaviour even when the application source code has not changed.

| Change introduced           | Regression eval required? |
| --------------------------- | ------------------------- |
| Application code change     | Yes                       |
| System prompt change        | Yes                       |
| LLM version change          | Yes                       |
| Switching model providers   | Yes                       |
| Model temperature change    | Yes                       |
| Embedding model change      | Yes                       |
| Knowledge base update       | Yes                       |
| Tool definition change      | Yes                       |
| Agent orchestration change  | Yes                       |
| Authorization policy change | Yes                       |

The evaluation suite can therefore form part of the CI/CD pipeline.

**Code / prompt / model change**

Traditional automated tests

AI component evals

Integration and end-to-end evals

**Quality and safety gates**

Compare against thresholds and baseline

Promote release

Gates satisfied

Block release

Gates not satisfied

Continuous evaluation extends regression testing into production. Real-world failures can be investigated and converted into new evaluation cases, thereby strengthening the evaluation suite over time.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://developers.openai.com\&sz=32)

OpenAI API



## **12. Who tests the evaluator?**

There is an interesting new software engineering problem here.

If we use an LLM to test another LLM, how do we know that the evaluator itself is correct?

An LLM grader can be inconsistent, biased, overly lenient or unable to identify subtle factual errors. Therefore, the grader must itself be tested against a set of examples that have been independently assessed by humans.

This is called **grader calibration**.

It introduces an additional layer of quality engineering that is particularly important when evaluation scores are used to make production release decisions.

Wherever possible, I would prefer deterministic verification over LLM-based verification. Use an LLM grader when the nature of the output genuinely demands semantic or qualitative judgment.

## **13. Putting it all together**

I would organize the entire conceptual framework around these six extensions to traditional testing.

| Traditional concept       | Extension in AI applications                             |
| ------------------------- | -------------------------------------------------------- |
| Exact expected output     | Set of acceptable outputs                                |
| Assertions                | Multidimensional graders                                 |
| Single execution          | Repeated trials and statistical confidence               |
| Testing program behaviour | Testing dynamic decisions and actions                    |
| Code regression testing   | Code, prompt, model, context and tool regression testing |
| Trustworthy test oracle   | Calibrated and independently verified evaluators         |

The unit–integration–end-to-end hierarchy remains useful. I have deliberately mapped AI evaluation onto that hierarchy for ease of understanding, rather than presenting it as a universally standardized AI testing taxonomy.

Model-level benchmarking, model training validation and specialized adversarial testing are additional subjects that I have not covered here.

## **14. Recommended reading**

Two particularly worthwhile technical references, once you have internalized the above concepts:

- [OpenAI — Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices?utm_source=chatgpt.com)
- [Anthropic — Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents?utm_source=chatgpt.com)

My fundamental proposition is that **AI evals are not a replacement for traditional software testing. They are an extension of traditional software testing to systems whose behaviour can be probabilistic, whose acceptable outputs may be semantically defined, and whose execution paths may be dynamically determined.**

Traditional testing asks, *Does the software do what we programmed it to do?*

AI evaluation extends that question to, *Does the software reliably achieve what we intended it to achieve, within the constraints we specified?*