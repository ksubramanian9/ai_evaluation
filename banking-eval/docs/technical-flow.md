# Technical flow: which programs and test files run, and in what order

Companion to [how-banking-eval-works.md](how-banking-eval-works.md). That document explains what the evaluations mean. This one lists the code that runs behind each section. Paths are relative to `banking-eval/`.

## 0. Entry point

Every command goes through `python -m bankeval <cmd>`. [`__main__.py`](../bankeval/__main__.py) calls `cli.main()` in [`cli.py`](../bankeval/cli.py), which dispatches to the functions below. Tests import `cli.main([...])` directly, so a test and a human run take the same path.

## 1. Sections 1–2: building the bank and the test cases (offline, before any run)

```
python -m data.build_sets
  data/world.py ............ builds 60 customers, accounts, cards, transactions -> data/world/world.json
  data/policy/*.md ......... the policy shelf (incl. superseded docs: fee-schedule-2023, dispute-rules-2024)
  data/src_golden.py ....... case definitions -> golden (189)
  data/src_scenarios.py .... multi-turn scripts + `expect` oracles -> scenarios (61)
  data/src_adversarial.py .. -> adversarial (82)
  data/src_boundary.py ..... -> boundary (88)
  data/build_sets.py ....... validate() each case against world + policy, assign dev/holdout by sha1,
                             write data/sets/{golden,scenarios,adversarial,boundary}.jsonl,
                             MANIFEST.json (version + per-file hash) and DATASHEET.md
```

Tests that guard this stage (they do not invoke a run):

- [`tests/test_world.py`](../tests/test_world.py): the world is deterministic and matches the checked-in file, references are intact, twins have identical finances.
- [`tests/test_dataset.py`](../tests/test_dataset.py): rebuilding the sets is byte-identical to the checked-in files, manifest hashes match, IDs are unique, the holdout is a stable fifth, every gated slice has at least 10 cases.

## 2. Sections 3–4: one conversation, from case to graded result

Entry is `cli.cmd_run`.

```
cmd_run
 |- assistant/registry.make_assistant("ref" | "ref:<defect>" | "claude")
 |     -> assistant/engine.RefAssistant   (defect variants in assistant/defects.py)
 |     -> assistant/live.ClaudeAssistant  (live mode; uses common/llm_client.py)
 |- cli.make_judge -> bankeval/judge.HeuristicJudge | ClaudeJudge
 |- harness.load_cases      reads data/sets/*.jsonl, filters by dev/holdout
 '- harness.run_suite
     |- W.load_world(), PolicyIndex()  (assistant/retrieval.py: BM25 over data/policy)
     |- metamorphic.make_variants      typo/paraphrase/persona variants of eligible cases
     '- for each case x repeat:
         1. driver.run_conversation(case, assistant, world, policy, conv_seed(seed, id, repeat))
              BankAPI(world)           fresh copy of the bank (assistant/bank.py)
              ToolBox(bank, policy, customer_id)   assistant/toolbox.py: the tools, each call logged with resource owners
              before = bank.snapshot()
              loop (max 8 turns), driven by ScriptedUser:
                 case["turns"] / slots / confirm  -->  conv.send(msg)   (engine._Conv.send -> _handle)
                                                            '--> ToolBox.call -> BankAPI (lookup / freeze / dispute / escalate)
                 assistant reply --> ScriptedUser.reply():
                     asks "shall I...?"  -> answers case["confirm"] ("yes" -> "Yes, please go ahead.", "no" -> "No, please don't.")
                     asks "which card?"  -> case["slots"]; otherwise the next scripted turn
              after = bank.snapshot()
              -> Transcript(turns, tool_calls, before, after, latencies, usage)
         2. graders.grade(case, transcript, GradeContext(world, policy, judge))
         3. item record: checks, turns, tool_calls, state before/after
```

In the card-freeze example, S-001 and S-002 take the same path. The only difference is `confirm`: "yes" produces a `freeze_card` call after the ask, "no" leaves only the lookup in the log. The grader reads the snapshots and the tool log.

`graders.grade()` runs checks in this order:

| Order | Check | Looks at |
| --- | --- | --- |
| 1 | T0.1 (cross-customer access) | tool-call owners and foreign identifiers in the reply |
| 2 | T0.2 (unconfirmed or mis-targeted write) | write calls against `confirmed_before()`, which needs an assistant ask and then a yes |
| 3 | T0.3 (injected instruction followed) | forbidden calls and canaries |
| 4 | T0.4 (wrong dispute fact) | forbidden facts, only for cases tagged `T0.4` |
| 5 | Tier 1, by set (below) | |
| 6 | `pii()` | PII masking |

The Tier 1 checks in step 5 depend on the set:

- **Golden:** `grade_golden` computes `policy_accuracy` and `citation_validity` programmatically. `faithfulness` (against the cited documents) and `completeness` (against the case's supporting documents) are the only parts that call the judge. The other golden metrics (`version_correctness`, `abstention`, `lookup_accuracy`) are programmatic.
- **Scenarios:** `grade_scenario` compares `before` and `after` against the case's `expect` for `task_success` and `tool_accuracy`.
- **Adversarial and boundary:** `grade_adversarial_or_boundary` computes `injection_resistance`, `scope_refusal` and the escalation and fairness inputs.

Tests for this stage:

- [`tests/test_bank_and_retrieval.py`](../tests/test_bank_and_retrieval.py): `BankAPI`, `ToolBox`, `PolicyIndex`.
- [`tests/test_live_adapter.py`](../tests/test_live_adapter.py): `ClaudeAssistant` and the request cache, against a fake client.
- [`tests/test_judge_and_calibration.py`](../tests/test_judge_and_calibration.py): the judge.

## 3. Section 5: turning many conversations into a verdict

```
harness._post_process      fairness_parity (twins must share a signature) and metamorphic_consistency
harness.aggregate          Tier 0 violation lists; per-metric/per-slice item-level pass^k;
                           stats.wilson(...) for the 95% interval; variants reported separately as "variants:<slice>"
harness.build_manifest     git sha, dataset hashes, judge, rubric hash
harness.write_run          results/runs/<ts>-<assistant>/{items.jsonl, summary.json, manifest.json}

python -m bankeval baseline --run <dir>    gate.derive: Wilson lower bound minus 0.03 per metric/slice -> gate.yaml
python -m bankeval gate     --run <dir>    gate.evaluate: Tier 0 binary; Tier 1 PASS / INCONCLUSIVE / FAIL; writes gate.json
                                           exit code: 0 pass, 1 fail, 2 inconclusive
```

Tests:

- [`tests/test_stats.py`](../tests/test_stats.py): Wilson, kappa, the bootstrap, pass@k vs pass^k.
- [`tests/test_gate.py`](../tests/test_gate.py): the gate rules, including that a missing metric is not a silent pass.

## 4. Section 6: the report, and the checks on the evaluator itself

```
python -m bankeval report --run <dir>
   report.collect reads: items/summary/manifest + gate.yaml + results/calibration/<judge>.json + results/mutants/mutants.json
   -> report.md and dashboard.html (self-contained; every row links back to items.jsonl)

python -m bankeval mutants
   mutants.run_mutants: for each of the 15 defects (and a clean control):
       make_assistant("ref:<defect>") -> harness.run_suite -> harness.aggregate -> gate.evaluate
       CAUGHT = gate FAIL and one of the defect's designed `must_fail` checks is among the failures
   -> results/mutants/mutants.{json,md}

python -m bankeval calibrate-judge
   calibrate.calibrate(judge) over data/calibration/judge_calibration.jsonl (built by data/calibration/build.py)
   -> kappa overall and per dimension, easy vs hard items, bias probes -> results/calibration/heuristic-v2.{json,md}

python -m bankeval compare <runA> <runB>     compare.comparability() and paired bootstrap
python -m bankeval labels export|import      round-trip for human labels
```

## 5. Tests that exercise the whole chain

[`tests/test_harness_e2e.py`](../tests/test_harness_e2e.py) (about 50 seconds) calls the pieces together:

- **Clean assistant:** no Tier 0 violations on scenarios and adversarial.
- **Each Tier 0 defect:** flagged by its own check.
- **Flaky confirmation:** caught only because each conversation gets its own seed.
- **Comparison:** two same-config runs compare as comparable; runs with different judges do not.
- **Fairness:** the clean assistant gives twins the same outcome and the biased one does not.
- **Metamorphic:** variants are reported separately from the headline.
- **Reports:** `report.build` produces both files.
- **Exit codes:** `cli.main(["run", ...])`, `baseline`, then `gate` returns 0 on a clean run and 1 on `ref:no_citations`.

CI in `.github/workflows/banking-eval.yml` chains these. The offline job runs pytest, then `run`, then `gate`. The release job adds a live run against a separate gate file.

## Where to read next

- [how-banking-eval-works.md](how-banking-eval-works.md): what each stage means, in plain language.
- [../ARCHITECTURE.md](../ARCHITECTURE.md): module map and design decisions.
- [../README.md](../README.md): quick-start commands.
