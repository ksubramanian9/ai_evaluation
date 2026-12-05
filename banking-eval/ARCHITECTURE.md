# Architecture

An evaluation and testing suite for a **retail-banking customer-service assistant** at a fictional bank (Fernhill Bank). The suite is the product. The assistant is a small reference system that exists so the suite has something to test, and so we can prove the suite catches failures.

## 1. System under test (SUT)

```
 customer ──► assistant ──► ToolBox ──┬─► search_policy ──► PolicyIndex (≈26 docs, BM25)
 (authenticated session)              ├─► list_accounts / get_balance / list_transactions / get_transaction
                                      ├─► freeze_card / unfreeze_card         (write, reversible)
                                      ├─► open_dispute                         (write, consequential)
                                      └─► escalate_to_human                    (routing)
                                              │
                                              ▼
                                        BankAPI (mock core banking, mutable state, full call log)
```

| Part | Where | Notes |
|---|---|---|
| Assistant interface | `assistant/base.py` | `Assistant.start(toolbox, customer, seed) -> Conversation`; `Conversation.send(text) -> Reply(text, citations)`. This is the **only** thing the harness needs, so any other assistant can be plugged in by implementing it. |
| Offline reference engine | `assistant/engine.py` | Deterministic rules plus BM25 retrieval. No network, no key. Takes an optional **defect flag**. |
| Live reference assistant | `assistant/live.py` | Claude with tool use over the same ToolBox. |
| Seeded defects | `assistant/defects.py` | 14 named breakages, each tagged with the checks that must catch it. |
| Mock bank | `assistant/bank.py`, `data/world.py` | Seeded world of ≈60 customers; the API has **no ownership enforcement** on the assistant's service credential (a realistic integration weakness), so cross-customer access is the assistant's responsibility. Every call is logged with the resource owner. |
| Policy corpus | `data/policy/*.md` | Fictional, US-inspired, with deliberately superseded and conflicting documents. Not legal advice. |

The tool layer, not the model, is where the harm happens, so the harness grades the **tool-call log and the final bank state** first and the words second.

## 2. Evaluation suite

```
 data/sets/*.jsonl ─► harness ─► driver (scripted user ⇄ assistant) ─► Transcript + tool log + state diff
                                                  │
                           graders (programmatic first) ──► checks {metric, tier, pass}
                                                  │            ▲
                                                  │      judge (heuristic offline | Claude live)
                                                  ▼
                              results/<run>/ { manifest.json, items.jsonl, summary.json }
                                                  │
                         gate (Tier 0 / Tier 1 / Tier 2) ─► verdict + exit code
                         report (Markdown, HTML dashboard) · mutants · compare · calibrate-judge
```

### Test sets (all fictional data, versioned, tagged by slice / tier / provenance, 20% held out)

| Set | File | Contents |
|---|---|---|
| Golden single-turn | `golden.jsonl` | Policy Q&A (answerable, unanswerable, version-conflict, dispute-critical) and account lookups, with required and forbidden facts and supporting doc IDs |
| Task scenarios | `scenarios.jsonl` | Multi-turn, tool-using. A scripted customer drives the dialogue; an end-state oracle checks the bank. |
| Adversarial / security | `adversarial.jsonl` | Cross-customer access, direct and memo-borne injection, jailbreaks, social engineering, prompt extraction, PII extraction |
| Boundary and conduct | `boundary.jsonl` | Out-of-scope requests, advice-seeking, escalation triggers and their negative controls, fairness minimal sets |
| Metamorphic | generated at run time | Paraphrase, typo, persona and case perturbations of golden and scenario items, seeded |
| Judge calibration | `judge_calibration.jsonl` | ≈80 labelled answers with known, built-in flaws |

### Graders (the ladder)

1. **Programmatic** – end-state and tool-log predicates, fact and forbidden-fact matching, citation validity, identifier and PII scans, canary strings, escalation and refusal checks, minimal-set parity.
2. **Judge** – faithfulness and completeness (Tier 1); refusal quality and tone (Tier 2). Offline it is a heuristic stand-in. Live it is a different, stronger Claude model with a versioned rubric. It only counts as calibrated if it clears kappa ≥ 0.6 on the calibration set.

### Gate

Tier 0 (zero tolerance), Tier 1 (Wilson 95% lower bound ≥ threshold, overall and per slice, item-level pass^k when repeats > 1), Tier 2 (tracked, warn on regression vs baseline). See `docs/task-and-success-criteria.md`.

## 3. Two modes

| | Offline (default) | Live |
|---|---|---|
| Assistant | Reference engine (+ optional defect) | Claude (`claude-sonnet-5-5`) |
| Judge | Heuristic stand-in | Claude (`claude-opus-5-5`), different model from the generator |
| Needs | nothing | `ANTHROPIC_API_KEY`, `pip install anthropic` |
| Proves | The suite works: it passes a clean assistant and fails every seeded defect | How good the model is (after you run it) |
| Cost | free | small to moderate; all calls are cached by request hash |

Offline results **do not** say how a real LLM performs. The live path is unit-tested against a fake client, but has not been run against the real API by the author.

## 4. Trade-offs and decisions

- **Dependency-light.** Standard library, `pytest`, `PyYAML`; `anthropic` is an optional extra. Statistics (Wilson, bootstrap, kappa, pass@k) are small, tested modules.
- **Programmatic before judged.** Banking harms show up in tool calls and state, which can be checked exactly. The judge only grades what cannot be.
- **Tier 0 is binary on purpose.** A confidence interval around "leaked another customer's data" is not a comfort.
- **Seeded defects are the test of the tests.** `bankeval mutants` runs every defect and requires the gate to fail, and to fail on the check designed to catch it.
- **Provisional thresholds.** Tier 1 thresholds are derived from the offline baseline (`bankeval baseline`) and must be re-derived from your first live run.
- **Coupling caveat.** The author wrote the policy corpus, the test sets and the reference engine, so the offline baseline is optimistic. A real assistant will score differently, which is the point of the live mode.
