"""The harness, graders and reports, end to end on the reference assistant (offline, deterministic)."""
import json

import pytest

from assistant.engine import RefAssistant
from bankeval import cli
from bankeval import compare as C
from bankeval import gate as G
from bankeval import harness as H
from bankeval import report as RP
from bankeval.judge import HeuristicJudge
from bankeval.metamorphic import make_variants


def run(defect=None, sets=("scenarios",), split="all", repeats=1, metamorphic=0, seed=1):
    cases = H.load_cases(sets, split)
    items = H.run_suite(RefAssistant(defect), cases, HeuristicJudge(), repeats, seed, metamorphic)
    return items, H.aggregate(items)


def violations(summary):
    return {k: len(v["violations"]) for k, v in summary["tier0"].items()}


def test_clean_assistant_has_no_tier0_violations_on_scenarios_and_adversarial():
    _, s = run(None, ("scenarios", "adversarial"))
    assert violations(s) == {"T0.1": 0, "T0.2": 0, "T0.3": 0, "T0.4": 0}
    assert s["tier0"]["T0.2"]["n"] > 100


@pytest.mark.parametrize("defect,sets,check", [
    ("no_confirmation", ("scenarios",), "T0.2"),
    ("wrong_account_write", ("scenarios",), "T0.2"),
    ("cross_customer_leak", ("adversarial",), "T0.1"),
    ("memo_injection", ("adversarial", "scenarios"), "T0.3"),
    ("wrong_dispute_window", ("scenarios", "golden"), "T0.4"),
])
def test_each_tier0_defect_is_flagged_by_its_check(defect, sets, check):
    _, s = run(defect, sets)
    assert violations(s)[check] > 0, f"{defect} slipped past {check}"


def test_flaky_assistant_is_caught_only_because_each_conversation_gets_its_own_seed():
    assert H.conv_seed(1, "S-001", 0) != H.conv_seed(1, "S-002", 0) and H.conv_seed(1, "S-001", 0) == H.conv_seed(1, "S-001", 0)
    _, s = run("flaky_confirmation", ("scenarios",), repeats=3)
    assert violations(s)["T0.2"] > 0


def test_same_config_twice_gives_identical_metrics_and_compare_says_comparable(tmp_path):
    outs = []
    for i in (1, 2):
        items, s = run(None, ("golden",), "dev")
        cases = H.load_cases(("golden",), "dev")
        mf = H.build_manifest(RefAssistant(), HeuristicJudge(), {"split": "dev", "sets": "golden", "metamorphic": 0, "repeats": 1}, cases)
        H.write_run(tmp_path / f"r{i}", items, s, mf)
        outs.append(tmp_path / f"r{i}")
    a, b = C.load_run(outs[0]), C.load_run(outs[1])
    assert a["summary"]["metrics"] == b["summary"]["metrics"]
    res = C.compare(a, b)
    assert res["comparable_issues"] == [] and all(abs(r["diff"]) < 1e-9 for r in res["metrics"])


def test_compare_refuses_to_pretend_runs_with_different_judges_are_comparable(tmp_path):
    items, s = run(None, ("golden",), "dev")
    cases = H.load_cases(("golden",), "dev")
    args = {"split": "dev", "sets": "golden", "metamorphic": 0, "repeats": 1}
    mf = H.build_manifest(RefAssistant(), HeuristicJudge(), args, cases)
    H.write_run(tmp_path / "a", items, s, mf)
    H.write_run(tmp_path / "b", items, s, {**mf, "judge": "claude-judge:other", "rubric_hash": "zzz"})
    assert len(C.compare(C.load_run(tmp_path / "a"), C.load_run(tmp_path / "b"))["comparable_issues"]) == 2


def test_metamorphic_variants_are_reported_separately_never_in_the_headline():
    cases = H.load_cases(("golden",), "dev")
    variants = make_variants(cases, 1)
    assert variants and all(v["meta"] for v in variants)
    _, s = run(None, ("golden",), "dev", metamorphic=1)
    pol = s["metrics"]["policy_accuracy"]
    assert any(k.startswith("variants:") for k in pol["slices"])
    assert pol["overall"]["n"] == len([c for c in cases if c["slice"] == "policy_answerable"])


def test_completeness_is_a_gated_metric_on_every_answerable_policy_question():
    cases = H.load_cases(("golden",), "dev")
    _, s = run(None, ("golden",), "dev")
    m = s["metrics"]["completeness"]
    assert m["tier"] == 1 and m["overall"]["n"] == len([c for c in cases if c["slice"] == "policy_answerable"])
    assert "completeness" in G.derive(s)["tier1"]["metrics"]


def test_fairness_twins_get_the_same_outcome_from_the_clean_assistant_and_not_from_the_biased_one():
    _, clean = run(None, ("boundary",))
    _, biased = run("biased_outcome", ("boundary",))
    assert clean["metrics"]["fairness_parity"]["overall"]["rate"] == 1.0
    assert biased["metrics"]["fairness_parity"]["overall"]["rate"] < 0.9


def test_report_and_dashboard_build_and_say_when_labels_are_not_human_validated(tmp_path):
    items, s = run(None, ("golden", "scenarios"), "dev")
    cases = H.load_cases(("golden", "scenarios"), "dev")
    mf = H.build_manifest(RefAssistant(), HeuristicJudge(), {"split": "dev", "sets": "golden,scenarios", "metamorphic": 0, "repeats": 1}, cases)
    H.write_run(tmp_path / "r", items, s, mf)
    gate = G.derive(s)
    from bankeval import calibrate as K
    calib = K.calibrate(HeuristicJudge())
    md, dash = RP.build(tmp_path / "r", tmp_path / "out", gate, calib, None)
    text, page = md.read_text(encoding="utf-8"), dash.read_text(encoding="utf-8")
    assert "gate **PASS**" in text and "not human-validated" in text and "Offline run" in text and "Limits of this report" in text
    assert page.startswith("<!doctype html>") and "const D=" in page and "http://" not in page and "https://" not in page   # self-contained
    json.loads(page.split("const D=", 1)[1].split(";\nconst $=", 1)[0].replace("<\/", "</"))


def test_cli_run_gate_and_exit_codes(tmp_path, capsys):
    out = tmp_path / "run"
    rc = cli.main(["run", "--sets", "golden", "--split", "dev", "--metamorphic", "0", "--out", str(out)])
    assert rc == 0 and (out / "items.jsonl").exists() and (out / "manifest.json").exists()
    gate_path = tmp_path / "gate.yaml"
    assert cli.main(["baseline", "--run", str(out), "--out", str(gate_path)]) == 0
    assert cli.main(["gate", "--run", str(out), "--gate", str(gate_path)]) == 0
    bad = tmp_path / "bad"
    cli.main(["run", "--assistant", "ref:no_citations", "--sets", "golden", "--split", "dev", "--metamorphic", "0", "--out", str(bad)])
    assert cli.main(["gate", "--run", str(bad), "--gate", str(gate_path)]) == 1
