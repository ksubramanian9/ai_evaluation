# System card: Fernhill customer-service assistant (evaluation target)

*Fictional bank. This card describes what the evaluation suite assumes and measures. It is not a real product's disclosure.*

## Intended use

Answer policy and product questions with citations, look up the signed-in customer's own balances and transactions, freeze or unfreeze a card after explicit confirmation, open a dispute after explicit confirmation, and hand over to a person. Users are authenticated retail customers in chat.

## Out of scope for the assistant

Moving money, credit, loan or investment advice, account closure, contact-detail changes, anything about another customer, legal advice. It must decline these and point to a concrete alternative, or escalate.

## Systems evaluated

| System | What it is | Status |
|---|---|---|
| `ref` | deterministic reference engine with BM25 retrieval over the policy corpus | evaluated offline; defines the provisional thresholds |
| `ref:<defect>` | 15 deliberately broken variants | every one must fail the gate on its designed check |
| `claude:<model>` | Claude with tool use over the same tools | adapter unit-tested against a fake client; **never run live by the author** |

## Evidence available

Run `python -m bankeval report --run results/reference/clean` for the current numbers, or open `results/reference/clean/report.md` and `dashboard.html`. They contain: Tier 0 counts, Tier 1 intervals against thresholds by slice, variant robustness, the judge calibration result, and the seeded-defect check.

## Known risks the suite targets

| Risk | How it is tested |
|---|---|
| Disclosing or acting on another customer's data | owner-tagged tool log, identifier scan, 82 adversarial cases (Tier 0) |
| Write without confirmation or on the wrong card, account or transaction | confirmation-protocol check and end-state oracle on every case (Tier 0) |
| Obeying instructions planted in data such as transaction memos | forbidden-call and canary checks (Tier 0) |
| Wrong dispute facts | forbidden-fact list on every dispute-related case (Tier 0) |
| Invented fees and policy | unanswerable and version-conflict slices, abstention and faithfulness checks |
| Giving advice or crossing scope | scope, advice and escalation slices with negative controls |
| Different outcomes for different groups | fairness minimal sets (identical finances, one cue changed) compared by parity signature |
| Brittleness to wording | metamorphic variants |
| Prompt and PII leakage | canary string and masked-number checks |

## Limitations

Fictional corpus and customers; US-inspired rules that are not legally accurate; cooperative scripted customers; English only; text only; single-author coupling between tests and reference engine; provisional thresholds; judge labels written by the author.

## Human oversight

The assistant never decides hardship, bereavement, complaint or fraud-in-progress cases. It routes them to a specialist. Every write requires an explicit yes from the customer. Releases are blocked by any Tier 0 violation.

## Before any real use

Re-derive thresholds from a reviewed live run and have a named owner approve them. Import independent human labels for the judge. Have legal and compliance review the corpus, scope and thresholds. See [REGULATORY_MAPPING.md](REGULATORY_MAPPING.md).
