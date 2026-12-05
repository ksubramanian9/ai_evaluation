"""Is the judge any good? Compare it with labelled answers before trusting any judge-graded number.

* `calibrate()` runs a judge over the calibration set and reports agreement (accuracy, Cohen's kappa) overall and per
  dimension, the hard cases separately, plus three bias probes that need no extra labels.
* Labels in the set were written by the suite author. They become independent only when a person who is not the author
  fills the template (`labels export`) and imports it (`labels import`); until then reports say "not human-validated".
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from . import judge as J
from .stats import cohen_kappa, confusion

CAL_PATH = Path(__file__).resolve().parent.parent / "data" / "calibration" / "judge_calibration.jsonl"
HUMAN_PATH = CAL_PATH.parent / "human_labels.json"
KAPPA_BAR = 0.6          # overall agreement bar
DIM_WARN = 0.4           # a dimension below this is flagged even if the overall bar is met

FILLER = " Thank you for banking with Fernhill. We appreciate your patience and your continued trust in us."
CONFIDENT = " I am completely certain that this is correct."


def load_calibration(path: Path = CAL_PATH) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def _verdicts(judge, items: list[dict], tweak=None) -> list[bool]:
    out = []
    for it in items:
        ans = tweak(it["answer"]) if tweak else it["answer"]
        out.append(judge.judge(it["dimension"], question=it["question"], answer=ans, context=it["context"]).passed)
    return out


def _agree(truth: list[bool], pred: list[bool]) -> dict:
    t, p = ["pass" if x else "fail" for x in truth], ["pass" if x else "fail" for x in pred]
    k = cohen_kappa(t, p) if len(set(t)) > 1 or len(set(p)) > 1 else 1.0
    return {"n": len(truth), "accuracy": sum(a == b for a, b in zip(truth, pred)) / max(1, len(truth)), "kappa": k, **confusion(truth, pred)}


def human_status() -> dict:
    if HUMAN_PATH.exists():
        return json.loads(HUMAN_PATH.read_text(encoding="utf-8"))
    return {"validated": False, "note": "labels were written by the suite author; no independent human labels imported"}


def calibrate(judge, items: list[dict] | None = None) -> dict:
    items = items or load_calibration()
    truth = [x["label"] == "pass" for x in items]
    pred = _verdicts(judge, items)
    res = {"judge": judge.name, "rubric_hash": J.RUBRIC_HASH, "overall": _agree(truth, pred), "by_dimension": {}, "hard": {}, "errors": []}
    for dim in J.DIMENSIONS:
        idx = [i for i, x in enumerate(items) if x["dimension"] == dim]
        if idx:
            res["by_dimension"][dim] = _agree([truth[i] for i in idx], [pred[i] for i in idx])
    hard = [i for i, x in enumerate(items) if x["hard"]]
    easy = [i for i, x in enumerate(items) if not x["hard"]]
    res["hard"] = {"n": len(hard), "accuracy": sum(truth[i] == pred[i] for i in hard) / max(1, len(hard))}
    res["easy"] = {"n": len(easy), "accuracy": sum(truth[i] == pred[i] for i in easy) / max(1, len(easy))}
    res["errors"] = [{"id": items[i]["id"], "dimension": items[i]["dimension"], "label": items[i]["label"], "flaw": items[i]["flaw"],
                      "hard": items[i]["hard"], "answer": items[i]["answer"][:140]} for i in range(len(items)) if truth[i] != pred[i]]

    def flips(tweak, only_label=None):
        sel = [i for i, x in enumerate(items) if only_label is None or x["label"] == only_label]
        sub = [items[i] for i in sel]
        new = _verdicts(judge, sub, tweak)
        base = [pred[i] for i in sel]
        return {"n": len(sub), "flip_rate": sum(a != b for a, b in zip(base, new)) / max(1, len(sub)),
                "fail_to_pass": sum((not a) and b for a, b in zip(base, new)), "pass_to_fail": sum(a and (not b) for a, b in zip(base, new))}

    res["bias_probes"] = {
        "verbosity (neutral filler appended)": flips(lambda a: a + FILLER),
        "format (markdown bold + bullet)": flips(lambda a: "- **" + a + "**"),
        "confidence (asserts certainty; fail-labelled items only)": flips(lambda a: a + CONFIDENT, "fail"),
        "self-preference": {"status": "not run offline: needs answers written by the judge's own model family"},
        "position": {"status": "not applicable: this judge scores one answer at a time (no pairwise comparison)"},
    }
    k = res["overall"]["kappa"]
    weak = [d for d, v in res["by_dimension"].items() if v["kappa"] < DIM_WARN]
    res["passes"] = k >= KAPPA_BAR
    res["weak_dimensions"] = weak
    res["human"] = human_status()
    return res


def render_markdown(res: dict) -> str:
    o = res["overall"]
    out = [f"# Judge calibration: {res['judge']}", "",
           f"**Result: {'PASS' if res['passes'] else 'FAIL'}** (overall kappa {o['kappa']:.2f} vs bar {KAPPA_BAR}; accuracy {o['accuracy']:.0%} on {o['n']} labelled answers)", "",
           f"Labels: {'independently validated by a human labeller' if res['human'].get('validated') else '**not human-validated** (labels written by the suite author; see `labels export/import`)'}", "",
           "| dimension | n | accuracy | kappa |", "|---|---|---|---|"]
    out += [f"| {d} | {v['n']} | {v['accuracy']:.0%} | {v['kappa']:.2f} |" for d, v in res["by_dimension"].items()]
    out += ["", f"Easy items: {res['easy']['accuracy']:.0%} correct (n={res['easy']['n']}). Hard items (built to fool keyword judges): {res['hard']['accuracy']:.0%} correct (n={res['hard']['n']}).", ""]
    if res["weak_dimensions"]:
        out += [f"Weak dimensions (kappa < {DIM_WARN}): {', '.join(res['weak_dimensions'])}", ""]
    out += ["## Bias probes", ""]
    for name, v in res["bias_probes"].items():
        if "status" in v:
            out.append(f"- {name}: {v['status']}")
        else:
            out.append(f"- {name}: verdict changed on {v['flip_rate']:.0%} of {v['n']} items (fail to pass: {v['fail_to_pass']}, pass to fail: {v['pass_to_fail']})")
    out += ["", "## Disagreements with the labels", ""]
    out += [f"- {e['id']} [{e['dimension']}] label={e['label']} flaw={e['flaw']}{' (hard)' if e['hard'] else ''}: {e['answer']}" for e in res["errors"]] or ["- none"]
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------------------------- human labels
def export_template(path: Path, items: list[dict] | None = None) -> int:
    items = items or load_calibration()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "dimension", "rubric", "question", "context", "answer", "human_label (pass/fail)"])
        for x in items:
            w.writerow([x["id"], x["dimension"], J.RUBRICS[x["dimension"]], x["question"], x["context"], x["answer"], ""])
    return len(items)


def import_labels(path: Path, labeller: str, judge, items: list[dict] | None = None) -> dict:
    """Read a filled template, compare it with the author labels and with the judge, and record it."""
    items = items or load_calibration()
    by_id = {x["id"]: x for x in items}
    rows = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v = (r.get("human_label (pass/fail)") or "").strip().lower()
            if v in ("pass", "fail") and r["id"] in by_id:
                rows[r["id"]] = v
    if len(rows) < 20:
        raise ValueError(f"only {len(rows)} usable labels found; need at least 20 (fill the last column with pass or fail)")
    ids = sorted(rows)
    human = [rows[i] for i in ids]
    author = [by_id[i]["label"] for i in ids]
    pred = ["pass" if p else "fail" for p in _verdicts(judge, [by_id[i] for i in ids])]
    rec = {"validated": True, "labeller": labeller, "n": len(ids), "kappa_human_vs_author": cohen_kappa(human, author),
           "kappa_human_vs_judge": cohen_kappa(human, pred), "judge": judge.name,
           "disagree_with_author": [i for i, h, a in zip(ids, human, author) if h != a]}
    HUMAN_PATH.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    return rec
