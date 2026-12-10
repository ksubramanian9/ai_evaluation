---
layout: two-column
title: "With or without a reference answer"
nodes: [reference-based-metrics, test-oracle-problem]
chapter: 2
claims: false
status: draft
---
### Reference-based
- Compare the output to a known good answer
- Suits offline sets with labelled answers
- Exact match, overlap, or a judge given the reference
- Can't run on live traffic
### Reference-free
- Check properties of the output itself
- "Cites a retrieved source", "gives no dosage"
- Runs anywhere, including production
- Needs a sharp criterion to be reliable

## Notes
A useful second axis next to code versus judge. Reference-free checks are what make production monitoring possible, because live traffic has no answer key.

Reading prompt: ch. 2, confirm whether the book uses this distinction and its terms for it.
