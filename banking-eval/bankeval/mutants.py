"""Test the tests: run every seeded defect through the suite and check the gate catches it on the check it was designed for.

A defect is CAUGHT when the gate verdict is FAIL and at least one of the defect's `must_fail` checks is among the failed
checks. Anything else is a hole in the suite: the defect either slipped through (gate PASS), was only flagged as
inconclusive, or failed on some unrelated check by luck.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from assistant.defects import DEFECTS
from assistant.registry import make_assistant

from . import gate as G
from . import harness as H
from .judge import HeuristicJudge

FLAKY_MIN_REPEATS = {"flaky_confirmation": 3}      # non-deterministic by design: needs repeats to show


def run_mutants(gate: dict, names: list[str] | None = None, split: str = "all", repeats: int = 1, metamorphic: int = 1,
                seed: int = 1, log=None) -> dict:
    log = log or (lambda m: None)
    judge = HeuristicJudge()
    cases = H.load_cases(H.ALL_SETS, split)
    rows = []
    for name in ["(clean)"] + (names or list(DEFECTS)):
        spec = name if name == "(clean)" else "ref:" + name
        a = make_assistant("ref" if name == "(clean)" else spec)
        reps = max(repeats, FLAKY_MIN_REPEATS.get(name, 1))
        t = time.time()
        items = H.run_suite(a, cases, judge, reps, seed, metamorphic)
        res = G.evaluate(H.aggregate(items), gate)
        must = () if name == "(clean)" else DEFECTS[name].must_fail
        hit = [c for c in must if c in res["failed_checks"]]
        caught = (res["verdict"] == "PASS") if name == "(clean)" else (res["verdict"] == "FAIL" and bool(hit))
        rows.append({"defect": name, "description": "the unmodified reference assistant (control: must PASS)" if name == "(clean)" else DEFECTS[name].description,
                     "must_fail": list(must), "verdict": res["verdict"], "failed_checks": res["failed_checks"],
                     "designed_check_hit": hit, "repeats": reps, "ok": caught, "seconds": round(time.time() - t, 1)})
        log(f"  {'ok  ' if caught else 'MISS'} {name:22s} gate={res['verdict']:12s} failed={res['failed_checks']}")
    defects = [r for r in rows if r["defect"] != "(clean)"]
    return {"rows": rows, "defects": len(defects), "caught": sum(r["ok"] for r in defects), "clean_passes": rows[0]["ok"],
            "all_ok": all(r["ok"] for r in rows), "split": split, "gate_status": gate.get("status")}


def render_markdown(res: dict) -> str:
    out = [f"# Seeded-defect check ({res['caught']}/{res['defects']} caught, control {'passes' if res['clean_passes'] else 'FAILS'})", "",
           "| defect | designed to fail | gate | all failed checks | result |", "|---|---|---|---|---|"]
    for r in res["rows"]:
        out.append(f"| {r['defect']} | {', '.join(r['must_fail']) or '-'} | {r['verdict']} | {', '.join(r['failed_checks']) or '-'} | {'ok' if r['ok'] else '**MISS**'} |")
    return "\n".join(out) + "\n"


def write(res: dict, outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "mutants.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    (outdir / "mutants.md").write_text(render_markdown(res), encoding="utf-8", newline="\n")
