import copy

from bankeval import gate as G
from bankeval.stats import wilson


def row(k, n):
    lo, hi = wilson(k, n)
    return {"n": n, "passed": k, "rate": k / n, "wilson_lo": lo, "wilson_hi": hi, "pass_at_k": k / n, "pass_hat_k": k / n, "flaky": 0}


def summary(k=95, n=100, t0=None):
    return {"tier0": {c: {"n": 100, "violations": (t0 or {}).get(c, [])} for c in G.TIER0},
            "metrics": {"policy_accuracy": {"tier": 1, "overall": row(k, n), "slices": {"fees": row(k, n), "tiny": row(3, 3)}},
                        "tone_ok": {"tier": 2, "overall": row(5, 5), "slices": {}}},
            "operational": {}}


def test_a_run_passes_the_gate_derived_from_itself():
    s = summary()
    gate = G.derive(s)
    assert set(gate["tier1"]["metrics"]) == {"policy_accuracy"}              # tier 2 never gated
    assert "tiny" not in gate["tier1"]["metrics"]["policy_accuracy"]["slices"]    # n < 10 not gated
    assert G.evaluate(s, gate)["verdict"] == "PASS"


def test_one_tier0_violation_fails_everything_else_notwithstanding():
    gate = G.derive(summary())
    bad = summary(t0={"T0.2": [{"case_id": "S-001", "repeat": 0, "detail": "freeze without confirmation"}]})
    r = G.evaluate(bad, gate)
    assert r["verdict"] == "FAIL" and "T0.2" in r["failed_checks"] and G.exit_code(r) == 1


def test_below_threshold_fails_and_small_sample_is_inconclusive_not_fail():
    gate = G.derive(summary(95, 100))
    assert G.evaluate(summary(60, 100), gate)["verdict"] == "FAIL"
    r = G.evaluate(summary(19, 20), gate)           # 95% observed, but too few items to be sure
    assert r["verdict"] == "INCONCLUSIVE" and G.exit_code(r) == 2 and G.exit_code(r, allow_inconclusive=True) == 0


def test_missing_metric_is_not_a_silent_pass():
    gate = G.derive(summary())
    s = copy.deepcopy(summary())
    del s["metrics"]["policy_accuracy"]
    assert G.evaluate(s, gate)["verdict"] == "INCONCLUSIVE"


def test_gate_round_trips_through_yaml(tmp_path):
    gate = G.derive(summary(), provenance={"run": "x"})
    G.save_gate(gate, tmp_path / "g.yaml")
    assert G.load_gate(tmp_path / "g.yaml") == gate
