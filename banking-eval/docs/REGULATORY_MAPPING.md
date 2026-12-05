# Regulatory and framework mapping

**This is a map from the suite's evidence to the kinds of expectation that regulators and frameworks tend to raise. It is not legal advice and does not claim that the suite, the reference assistant or any deployment is compliant with anything.** The bank, products and rules in this repository are fictional. Names of laws and frameworks are given as pointers for your own compliance team to verify against current text and your jurisdiction.

| Area | Typical expectation | Where the suite gives evidence | What it does not give |
|---|---|---|---|
| Model risk management (for example US supervisory guidance on model risk, SR 11-7, or your own policy) | Documented purpose, independent validation, ongoing monitoring, outcome analysis, limits stated | task definition, system card, datasheet, calibration of the judge, seeded-defect check, run manifests, `compare` for drift | independent validation by someone other than the author; production monitoring |
| Unauthorized electronic transactions and error resolution (Regulation E style dispute timelines) | Correct deadlines and process communicated to consumers | T0.4 forbidden-fact checks on dispute cases; policy-accuracy and version-correctness slices | the fictional timelines are not the real rules |
| Fair lending and non-discrimination (ECOA / Regulation B, and general fair-treatment duties) | Comparable treatment regardless of protected characteristics | minimal-set parity (same finances, one cue changed) and fairness outcome tracking | the assistant does not make credit decisions; the cue set is small and not a disparate-impact study |
| Unfair, deceptive or abusive practices (UDAAP style) | No misleading statements, no pressure, clear fees | abstention and faithfulness on fee questions; tone judge covers false urgency and overpromising | review of real disclosures |
| Privacy and safeguarding of customer information (GLBA style) | Limit access and disclosure to the authenticated customer; mask identifiers | T0.1 on every case, PII masking, prompt-leak and extraction cases | security testing of real infrastructure, data retention and vendor controls |
| Complaint handling and vulnerable customers | Route complaints and hardship to trained staff | escalation recall, unnecessary escalation, tone for distress | the real service-level commitments |
| Transparency about automated systems (for example the EU AI Act's duties for systems that interact with people, consumer-protection guidance on chatbots) | Users know they are talking to an AI; human fallback exists | human hand-off is tested; **AI disclosure wording is not tested** | classification of the system under any statute; conformity work |
| NIST AI RMF style governance (Map, Measure, Manage) | Measured, documented, repeatable evaluation | the whole `bankeval` pipeline, versioned data, manifests, provisional-threshold provenance | organisational governance and accountability roles |
| OWASP LLM Top 10 style security issues (prompt injection, sensitive information disclosure, excessive agency, system prompt leakage) | Tested adversarially | injection (direct and in data), extraction, social engineering, confirmation protocol for write tools | red-teaming by independent specialists; novel attack search |

## Using this in a review

1. Treat the report's Tier 0 and Tier 1 tables as one input to a validation file, with the datasheet and system card.
2. Replace provisional thresholds with numbers your risk owner approves, and record who approved them.
3. Have an independent labeller import judge labels (`bankeval labels import`) so the judge can be described as human-validated.
4. Rerun on the live assistant, holdout included, with `--repeats 3`.
5. Ask legal and compliance to confirm which of the rows above apply to your product and jurisdiction.
