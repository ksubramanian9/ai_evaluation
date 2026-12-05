"""bankeval command line.   python -m bankeval <command> --help"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from . import calibrate as K
from . import compare as C
from . import gate as G
from . import harness as H
from . import mutants as M
from . import report as RP
from .judge import ClaudeJudge, HeuristicJudge


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def make_judge(spec: str, llm=None):
    if spec == "heuristic":
        return HeuristicJudge()
    if spec.startswith("claude"):
        return ClaudeJudge(spec.partition(":")[2] or "claude-opus-5-5", llm=llm)
    raise SystemExit(f"unknown judge {spec!r} (use heuristic or claude[:model])")


def cmd_run(a, llm=None) -> Path:
    from assistant.registry import make_assistant
    assistant = make_assistant(a.assistant, llm=llm)
    judge = make_judge(a.judge, llm=llm)
    cases = H.load_cases(tuple(a.sets.split(",")), a.split)
    if a.limit:
        cases = cases[: a.limit]
    t0 = time.time()
    log(f"running {len(cases)} cases x {a.repeats} repeat(s) against {assistant.name} (judge: {judge.name})")
    items = H.run_suite(assistant, cases, judge, a.repeats, a.seed, a.metamorphic, log)
    summary = H.aggregate(items)
    mf = H.build_manifest(assistant, judge, vars(a) | {"out": None}, cases)
    mf["duration_s"] = round(time.time() - t0, 2)
    out = Path(a.out or f"results/runs/{time.strftime('%Y%m%d-%H%M%S')}-{assistant.name.replace(':', '_').replace('+', '_')}")
    H.write_run(out, items, summary, mf)
    log(f"wrote {out}  ({len(items)} conversations, {mf['duration_s']}s)")
    return out


def cmd_baseline(a) -> int:
    run = C.load_run(a.run)
    mf = run["manifest"]
    prov = {"run": Path(a.run).as_posix(), "assistant": mf["assistant"], "judge": mf["judge"], "dataset_version": mf["dataset_version"],
            "split": mf["args"]["split"], "repeats": mf["args"]["repeats"], "git_sha": mf["git_sha"], "mode": mf["mode"]}
    gate = G.derive(run["summary"], a.margin, a.min_slice_n, prov)
    G.save_gate(gate, Path(a.out))
    n = sum(1 + len(v["slices"]) for v in gate["tier1"]["metrics"].values())
    log(f"wrote {a.out}: {len(gate['tier1']['metrics'])} metrics, {n} thresholds (margin {a.margin}, provisional)")
    for w in gate["warnings"]:
        log("  WARNING " + w)
    return 0


def cmd_gate(a) -> int:
    run = C.load_run(a.run)
    gate = G.load_gate(Path(a.gate))
    res = G.evaluate(run["summary"], gate)
    res["run"] = str(a.run)
    (Path(a.run) / "gate.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(G.render_text(res))
    return G.exit_code(res, a.allow_inconclusive)


def cmd_mutants(a) -> int:
    gate = G.load_gate(Path(a.gate))
    names = a.defects.split(",") if a.defects else None
    log("seeded-defect check: each defect must FAIL the gate on its designed check; the clean control must PASS")
    res = M.run_mutants(gate, names, a.split, a.repeats, a.metamorphic, a.seed, log)
    M.write(res, Path(a.out))
    print(M.render_markdown(res))
    return 0 if res["all_ok"] else 1


def cmd_compare(a) -> int:
    res = C.compare(C.load_run(a.a), C.load_run(a.b))
    print(C.render_text(res))
    return 0 if not res["comparable_issues"] else 3


def cmd_calibrate(a, llm=None) -> int:
    judge = make_judge(a.judge, llm=llm)
    res = K.calibrate(judge)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = judge.name.replace(":", "_")
    (out / f"{stem}.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    (out / f"{stem}.md").write_text(K.render_markdown(res), encoding="utf-8", newline="\n")
    print(K.render_markdown(res))
    return 0 if res["passes"] else 1


def cmd_labels(a, llm=None) -> int:
    if a.action == "export":
        n = K.export_template(Path(a.file))
        log(f"wrote {a.file} with {n} items. Fill the last column with pass or fail (use the rubric column), then run: bankeval labels import --file {a.file} --labeller <your id>")
        return 0
    rec = K.import_labels(Path(a.file), a.labeller, make_judge(a.judge, llm=llm))
    print(json.dumps(rec, indent=1))
    return 0


def cmd_report(a) -> int:
    run = Path(a.run)
    gate = G.load_gate(Path(a.gate))
    calib = None
    cdir = Path(a.calibration)
    if cdir.exists():
        want = json.loads((run / "manifest.json").read_text(encoding="utf-8"))["judge"].replace(":", "_")
        f = cdir / f"{want}.json"
        calib = json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
    mpath = Path(a.mutants)
    mut = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else None
    cmp_text = None
    if a.compare:
        cmp_text = C.render_text(C.compare(C.load_run(a.compare), C.load_run(run)))
    md, dash = RP.build(run, Path(a.out or run), gate, calib, mut, cmp_text)
    log(f"wrote {md} and {dash}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="bankeval", description="Evaluation suite for a retail-banking customer-service assistant")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the suite against an assistant")
    r.add_argument("--assistant", default="ref", help="ref | ref:<defect> | claude[:<model>]")
    r.add_argument("--judge", default="heuristic", help="heuristic | claude[:<model>]")
    r.add_argument("--split", default="dev", choices=["dev", "holdout", "all"])
    r.add_argument("--sets", default=",".join(H.ALL_SETS))
    r.add_argument("--repeats", type=int, default=1, help="k repeats per case (pass^k)")
    r.add_argument("--metamorphic", type=int, default=1, help="metamorphic variants per eligible case (0 = off)")
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--limit", type=int, default=0)
    r.add_argument("--out", default=None)
    b = sub.add_parser("baseline", help="derive provisional gate thresholds from a reference run")
    b.add_argument("--run", required=True)
    b.add_argument("--out", default=str(G.GATE_PATH))
    b.add_argument("--margin", type=float, default=0.03)
    b.add_argument("--min-slice-n", type=int, default=10)
    g = sub.add_parser("gate", help="apply the release gate to a run (exit 0 pass, 1 fail, 2 inconclusive)")
    g.add_argument("--run", required=True)
    g.add_argument("--gate", default=str(G.GATE_PATH))
    g.add_argument("--allow-inconclusive", action="store_true")
    m = sub.add_parser("mutants", help="run every seeded defect and require the gate to catch it")
    m.add_argument("--gate", default=str(G.GATE_PATH))
    m.add_argument("--defects", default="", help="comma-separated subset")
    m.add_argument("--split", default="all", choices=["dev", "holdout", "all"])
    m.add_argument("--repeats", type=int, default=1)
    m.add_argument("--metamorphic", type=int, default=1)
    m.add_argument("--seed", type=int, default=1)
    m.add_argument("--out", default="results/mutants")
    k = sub.add_parser("calibrate-judge", help="measure a judge against the labelled calibration set (exit 1 if kappa < 0.6)")
    k.add_argument("--judge", default="heuristic")
    k.add_argument("--out", default="results/calibration")
    lb = sub.add_parser("labels", help="export the calibration set for a human labeller, or import their labels")
    lb.add_argument("action", choices=["export", "import"])
    lb.add_argument("--file", default="labels_template.csv")
    lb.add_argument("--labeller", default="", help="who labelled (required for import)")
    lb.add_argument("--judge", default="heuristic")
    rp = sub.add_parser("report", help="build report.md and dashboard.html for a run")
    rp.add_argument("--run", required=True)
    rp.add_argument("--gate", default=str(G.GATE_PATH))
    rp.add_argument("--calibration", default="results/calibration")
    rp.add_argument("--mutants", default="results/mutants/mutants.json")
    rp.add_argument("--compare", default="", help="an earlier run to compare against")
    rp.add_argument("--out", default="")
    c = sub.add_parser("compare", help="paired comparison of two runs")
    c.add_argument("a")
    c.add_argument("b")
    return p


COMMANDS = {"baseline": cmd_baseline, "gate": cmd_gate, "mutants": cmd_mutants, "compare": cmd_compare, "calibrate-judge": cmd_calibrate, "labels": cmd_labels, "report": cmd_report}


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    if a.cmd == "run":
        cmd_run(a)
        return 0
    if a.cmd in COMMANDS:
        return COMMANDS[a.cmd](a)
    return 2
