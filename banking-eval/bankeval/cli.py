"""bankeval command line.   python -m bankeval <command> --help"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from . import harness as H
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
    return p


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    if a.cmd == "run":
        cmd_run(a)
        return 0
    return 2
