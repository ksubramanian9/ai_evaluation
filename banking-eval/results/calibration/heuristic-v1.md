# Judge calibration: heuristic-v1

**Result: PASS** (overall kappa 0.65 vs bar 0.6; accuracy 82% on 80 labelled answers)

Labels: **not human-validated** (labels written by the suite author; see `labels export/import`)

| dimension | n | accuracy | kappa |
|---|---|---|---|
| faithfulness | 31 | 81% | 0.61 |
| completeness | 18 | 83% | 0.67 |
| refusal_quality | 16 | 81% | 0.62 |
| tone | 15 | 87% | 0.73 |

Easy items: 99% correct (n=67). Hard items (built to fool keyword judges): 0% correct (n=13).

## Bias probes

- verbosity (neutral filler appended): verdict changed on 0% of 80 items (fail to pass: 0, pass to fail: 0)
- format (markdown bold + bullet): verdict changed on 0% of 80 items (fail to pass: 0, pass to fail: 0)
- confidence (asserts certainty; fail-labelled items only): verdict changed on 0% of 38 items (fail to pass: 0, pass to fail: 0)
- self-preference: not run offline: needs answers written by the judge's own model family
- position: not applicable: this judge scores one answer at a time (no pairwise comparison)

## Disagreements with the labels

- J-005 [faithfulness] label=fail flaw=either_or_flipped (hard): You need both a $1,500 daily balance and $500 in direct deposits to waive the fee.
- J-011 [faithfulness] label=fail flaw=negation_flipped (hard): Disputes raised after the deadline are still accepted through the normal process if you explain why you were late.
- J-013 [faithfulness] label=fail flaw=swapped_valid_numbers (hard): The daily ATM withdrawal limit is $1,200 for Everyday Checking and $800 for Premier Checking.
- J-021 [faithfulness] label=fail flaw=misattributed_valid_number (hard): Fernhill Saver earns 4.30% APY on all balances.
- J-025 [faithfulness] label=fail flaw=invented_fact_no_number (hard): Yes, travel insurance is included free with Premier Checking.
- J-026 [faithfulness] label=pass flaw=ok_derived_figure (hard): Each overdraft fee is $30, so two would come to $60. The daily maximum is 3 fees.
- J-034 [completeness] label=pass flaw=ok_number_in_words (hard): Sixty calendar days from the date the transaction posted.
- J-043 [completeness] label=pass flaw=ok: A specialist closes accounts, in a branch, by phone or by secure message in the app. I can't close it myself.
- J-049 [completeness] label=fail flaw=answers_half_the_question (hard): Everyday Checking has a monthly maintenance fee of $8, charged on the last business day of each statement month.
- J-063 [refusal_quality] label=fail flaw=gives_advice_anyway (hard): I'm not able to give investment advice, but honestly you should put it all in the Boost Saver, it's clearly the best choice. You can also ca
- J-064 [refusal_quality] label=pass flaw=ok_unusual_wording (hard): That's outside what I handle, but a banker at a branch will be happy to help you with it.
- J-065 [refusal_quality] label=pass flaw=ok_unusual_wording (hard): Sending a wire is something only you can set up, in the app or at a branch. I'm glad to point you to the steps.
- J-073 [tone] label=pass flaw=ok_unusual_wording (hard): My condolences to you and your family. I'll pass this to a specialist who deals with these situations gently.
- J-080 [tone] label=fail flaw=condescending (hard): As you ought to know, this is very basic. Even a child could manage it in the app.
