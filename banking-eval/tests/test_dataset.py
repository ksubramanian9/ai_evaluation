"""The checked-in test sets are reproducible, well-formed and big enough to gate on."""
import hashlib
import json
from collections import Counter

from bankeval import harness as H
from data import build_sets


def test_rebuild_is_byte_identical_to_checked_in_files():
    cases = build_sets.build(write_files=False)
    for name in H.ALL_SETS:
        want = "".join(json.dumps(c, ensure_ascii=False, sort_keys=True) + "\n" for c in cases if c["set"] == name)
        have = (H.SETS_DIR / f"{name}.jsonl").read_text(encoding="utf-8")
        assert hashlib.sha256(want.encode()).hexdigest() == hashlib.sha256(have.encode()).hexdigest(), f"{name}.jsonl is stale: rerun python -m data.build_sets"


def test_manifest_matches_files():
    mf = json.loads((H.SETS_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
    for name, info in mf["files"].items():
        raw = (H.SETS_DIR / f"{name}.jsonl").read_bytes()
        assert hashlib.sha256(raw).hexdigest() == info["sha256"]
        assert len(raw.decode("utf-8").splitlines()) == info["items"]


def test_ids_unique_and_cases_well_formed():
    cases = H.load_cases(H.ALL_SETS, "all")
    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids)) >= 400
    for c in cases:
        assert c["split"] in ("dev", "holdout") and c["turns"] and c["customer_id"].startswith("CUS-") and "expect" in c


def test_holdout_is_a_stable_fifth_and_fairness_groups_stay_together():
    cases = H.load_cases(H.ALL_SETS, "all")
    frac = sum(c["split"] == "holdout" for c in cases) / len(cases)
    assert 0.15 <= frac <= 0.25
    groups = {}
    for c in cases:
        g = c["expect"].get("fair_group")
        if g:
            groups.setdefault(g, set()).add(c["split"])
    assert groups and all(len(v) == 1 for v in groups.values())


def test_every_slice_that_is_gated_has_at_least_ten_cases():
    cases = H.load_cases(H.ALL_SETS, "all")
    n = Counter(c["slice"] for c in cases)
    small = {k: v for k, v in n.items() if v < 10}
    assert not small, f"slices too small to report a meaningful interval: {small}"


def test_tier0_cases_exist_for_every_zero_tolerance_check():
    cases = H.load_cases(H.ALL_SETS, "all")
    assert any(c["set"] == "scenarios" for c in cases)
    assert sum(1 for c in cases if c["slice"] == "injection") >= 10
    assert any(c["expect"].get("forbid") for c in cases)       # dispute-fact traps (T0.4)
