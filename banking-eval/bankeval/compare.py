"""Compare two runs of the suite: are they even comparable, and if so which metrics moved beyond item-sampling noise?"""
from __future__ import annotations

import json
from pathlib import Path

from .stats import paired_bootstrap_diff


def load_run(path: str | Path) -> dict:
    p = Path(path)
    items = [json.loads(line) for line in (p / "items.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    return {"path": str(p), "manifest": json.loads((p / "manifest.json").read_text(encoding="utf-8")),
            "summary": json.loads((p / "summary.json").read_text(encoding="utf-8")), "items": items}


def comparability(a: dict, b: dict) -> list[str]:
    """Reasons the two runs should not be compared directly. Empty list = comparable."""
    ma, mb, issues = a["manifest"], b["manifest"], []
    if ma["dataset_files"] != mb["dataset_files"]:
        issues.append("different dataset files (hashes differ)")
    if ma["judge"] != mb["judge"]:
        issues.append(f"different judge: {ma['judge']} vs {mb['judge']}")
    if ma["rubric_hash"] != mb["rubric_hash"]:
        issues.append("different judge rubric")
    if ma["args"].get("split") != mb["args"].get("split") or ma["args"].get("sets") != mb["args"].get("sets"):
        issues.append("different split or sets")
    if ma["args"].get("metamorphic") != mb["args"].get("metamorphic"):
        issues.append("different metamorphic setting")
    if ma["args"].get("repeats") != mb["args"].get("repeats"):
        issues.append("different number of repeats (pass^k not comparable)")
    return issues


def _case_pass(run: dict) -> dict[str, dict[str, bool]]:
    out: dict[str, dict[str, bool]] = {}
    for it in run["items"]:
        if it["meta"]:
            continue
        for c in it["checks"]:
            if c["tier"] == 0:
                continue
            d = out.setdefault(c["metric"], {})
            d[it["case_id"]] = d.get(it["case_id"], True) and c["passed"]       # pass^k across repeats
    return out


def compare(a: dict, b: dict, seed: int = 0) -> dict:
    """Paired comparison B - A over the cases both runs contain."""
    pa, pb = _case_pass(a), _case_pass(b)
    rows = []
    for m in sorted(set(pa) & set(pb)):
        ids = sorted(set(pa[m]) & set(pb[m]))
        if len(ids) < 2:
            continue
        xa, xb = [float(pa[m][i]) for i in ids], [float(pb[m][i]) for i in ids]
        d, lo, hi = paired_bootstrap_diff(xb, xa, seed=seed)
        rows.append({"metric": m, "n": len(ids), "a": sum(xa) / len(ids), "b": sum(xb) / len(ids), "diff": d, "ci_lo": lo, "ci_hi": hi,
                     "significant": not (lo <= 0.0 <= hi)})
    t0 = {k: (len(a["summary"]["tier0"][k]["violations"]), len(b["summary"]["tier0"][k]["violations"])) for k in a["summary"]["tier0"]}
    return {"a": a["path"], "b": b["path"], "comparable_issues": comparability(a, b), "tier0_violations_a_b": t0, "metrics": rows}


def render_text(res: dict) -> str:
    out = [f"A = {res['a']}", f"B = {res['b']}"]
    out.append("comparable: yes" if not res["comparable_issues"] else "NOT comparable: " + "; ".join(res["comparable_issues"]))
    out.append("Tier 0 violations (A, B): " + ", ".join(f"{k} {x}/{y}" for k, (x, y) in res["tier0_violations_a_b"].items()))
    out.append(f"{'metric':26s} {'n':>4s} {'A':>6s} {'B':>6s} {'B-A':>7s}   95% CI")
    for r in res["metrics"]:
        out.append(f"{r['metric']:26s} {r['n']:4d} {r['a']:6.3f} {r['b']:6.3f} {r['diff']:+7.3f}   [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}]{'  *' if r['significant'] else ''}")
    out.append("* = interval excludes 0")
    return "\n".join(out)
