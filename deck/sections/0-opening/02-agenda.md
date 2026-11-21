---
layout: diagram-bullets
title: "One loop, five stages"
diagram: lifecycle.svg
claims: false
---
Evaluation and testing are one lifecycle, not two disciplines.
- **Design**: decide what "good" means and collect the cases
- **Measure**: turn outputs into numbers you can trust
- **Gate**: block regressions before they ship
- **Monitor** and **feed back**: real traffic finds new failures, which become new test cases

## Notes
This is the map for the whole session. Each section starts with this loop, highlighting where we are. The loop matters more than any single stage: teams that only measure once, or only test, end up with either a number nobody trusts or a test suite that misses what users actually hit.
