#!/usr/bin/env python3
"""Validate the quiz question bank in quiz/questions/*.json against the map.

Usage (from repo root):  python tools/validate_quiz.py [--min-per-node 3] [--strict]

Errors fail the run (exit 1). Warnings (format mix, answer-position bias, short
explanations) are printed but only fail the run with --strict.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "map"
QDIR = ROOT / "quiz" / "questions"

LEVELS = {"L1", "L2", "L3"}
TYPES = {"single", "scenario", "multi"}


def map_nodes() -> dict[str, str]:
    """node id -> branch folder name, from the Markdown frontmatter."""
    out = {}
    for f in sorted(MAP.glob("0*/*.md")):
        if f.name.startswith("_"):
            continue
        t = f.read_text(encoding="utf-8")
        m = re.search(r"^id:\s*(.+?)\s*$", t, re.M)
        if m:
            out[m.group(1).strip()] = f.parent.name
    return out


def map_titles() -> dict[str, str]:
    """node id -> title, from the Markdown frontmatter."""
    out = {}
    for f in sorted(MAP.glob("0*/*.md")):
        if f.name.startswith("_"):
            continue
        t = f.read_text(encoding="utf-8")
        i = re.search(r"^id:\s*(.+?)\s*$", t, re.M)
        ti = re.search(r'^title:\s*"?(.*?)"?\s*$', t, re.M)
        if i and ti:
            out[i.group(1).strip()] = ti.group(1).strip()
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-per-node", type=int, default=3)
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--branch", help="only check this branch file (e.g. 01-foundations)")
    args = ap.parse_args()

    nodes = map_nodes()
    errors: list[str] = []
    warns: list[str] = []
    files = sorted(f for f in QDIR.glob("*.json") if f.name != "manifest.json")
    manifest_ids: list[str] = []
    try:
        manifest_ids = [b["id"] for b in json.loads((QDIR / "manifest.json").read_text(encoding="utf-8"))["branches"]]
    except Exception as e:  # noqa: BLE001
        errors.append(f"manifest.json: unreadable or malformed: {e}")
    if not args.branch:
        try:
            mnodes = json.loads((QDIR / "manifest.json").read_text(encoding="utf-8")).get("nodes", {})
        except Exception:  # noqa: BLE001
            mnodes = {}
        for nid, title in map_titles().items():
            if mnodes.get(nid) != title:
                errors.append(f"manifest.json 'nodes' entry for '{nid}' is missing or stale (expected '{title}')")
        for mid in manifest_ids:
            if not (QDIR / f"{mid}.json").exists():
                errors.append(f"manifest.json lists '{mid}' but {mid}.json does not exist")
        for f in files:
            if f.stem not in manifest_ids:
                errors.append(f"{f.name} is not listed in manifest.json (the page would never load it)")
        for br in sorted(set(nodes.values())):
            if br not in manifest_ids:
                errors.append(f"map branch '{br}' is missing from manifest.json")
    if args.branch:
        files = [f for f in files if f.stem == args.branch]
    if not files:
        print("no question files found in", QDIR)
        return 1

    seen_ids: set[str] = set()
    per_node: Counter = Counter()
    all_types: Counter = Counter()
    all_levels: Counter = Counter()
    total = 0

    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            errors.append(f"{f.name}: invalid JSON: {e}")
            continue
        branch = f.stem
        if data.get("branch") != branch:
            errors.append(f"{f.name}: 'branch' must equal file stem '{branch}'")
        if not data.get("title"):
            errors.append(f"{f.name}: missing 'title'")
        qs = data.get("questions")
        if not isinstance(qs, list) or not qs:
            errors.append(f"{f.name}: 'questions' must be a non-empty list")
            continue

        pos: Counter = Counter()
        types: Counter = Counter()
        longest = 0
        single_n = 0
        for i, q in enumerate(qs):
            where = f"{f.name}[{i}] ({q.get('id', '?')})"
            for k in ("id", "node", "level", "type", "question", "options", "answer", "explanation"):
                if k not in q:
                    errors.append(f"{where}: missing '{k}'")
            if any(k not in q for k in ("id", "node", "level", "type", "question", "options", "answer", "explanation")):
                continue
            if q["id"] in seen_ids:
                errors.append(f"{where}: duplicate id")
            seen_ids.add(q["id"])
            if q["node"] not in nodes:
                errors.append(f"{where}: unknown node '{q['node']}'")
            elif nodes[q["node"]] != branch:
                errors.append(f"{where}: node '{q['node']}' belongs to {nodes[q['node']]}, not {branch}")
            if not re.fullmatch(re.escape(q["node"]) + r"-\d+", q["id"]):
                errors.append(f"{where}: id must be '<node>-<n>'")
            if q["level"] not in LEVELS:
                errors.append(f"{where}: bad level '{q['level']}'")
            if q["type"] not in TYPES:
                errors.append(f"{where}: bad type '{q['type']}'")
                continue
            opts, ans = q["options"], q["answer"]
            if not isinstance(opts, list) or not all(isinstance(o, str) and o.strip() for o in opts):
                errors.append(f"{where}: options must be non-empty strings")
                continue
            if len(set(o.strip().lower() for o in opts)) != len(opts):
                errors.append(f"{where}: duplicate options")
            if q["type"] == "multi":
                if not 4 <= len(opts) <= 6:
                    errors.append(f"{where}: multi needs 4-6 options")
            elif len(opts) != 4:
                errors.append(f"{where}: {q['type']} needs exactly 4 options")
            if not (isinstance(ans, list) and ans and all(isinstance(a, int) and 0 <= a < len(opts) for a in ans)
                    and len(set(ans)) == len(ans)):
                errors.append(f"{where}: answer must be a list of unique valid option indexes")
                continue
            if q["type"] == "multi":
                if not 2 <= len(ans) < len(opts):
                    errors.append(f"{where}: multi needs 2..{len(opts) - 1} correct answers")
            elif len(ans) != 1:
                errors.append(f"{where}: {q['type']} needs exactly one answer")
            if q["type"] == "scenario" and len(str(q.get("scenario", "")).strip()) < 40:
                errors.append(f"{where}: scenario type needs a 'scenario' text (>= 40 chars)")
            if q["type"] != "scenario" and q.get("scenario"):
                errors.append(f"{where}: 'scenario' only allowed on scenario type")
            if len(q["explanation"].strip()) < 60:
                warns.append(f"{where}: explanation is very short")
            if q["type"] == "multi" and "all that apply" not in q["question"].lower() and "select" not in q["question"].lower():
                warns.append(f"{where}: multi question should say 'Select all that apply'")
            # length bias: correct answer is the longest option
            if q["type"] != "multi":
                pos[ans[0]] += 1
                single_n += 1
                if len(opts[ans[0]]) == max(len(o) for o in opts):
                    longest += 1
            types[q["type"]] += 1
            per_node[q["node"]] += 1
            all_levels[q["level"]] += 1
            all_types[q["type"]] += 1
            total += 1

        n = sum(pos.values())
        if single_n >= 20 and longest / single_n > 0.35:
            warns.append(f"{f.name}: length bias: the correct option is the longest in {longest}/{single_n} single/scenario questions")
        if n >= 20:
            for p, c in sorted(pos.items()):
                if c / n > 0.40 or c / n < 0.10:
                    warns.append(f"{f.name}: answer-position bias: option {'ABCD'[p]} is correct {c}/{n} times")

    # coverage: every node in the checked branches
    for nid, br in nodes.items():
        if args.branch and br != args.branch:
            continue
        if not any(f.stem == br for f in files):
            continue
        if per_node[nid] < args.min_per_node:
            errors.append(f"node '{nid}' ({br}) has {per_node[nid]} questions; needs >= {args.min_per_node}")

    if total:
        for t, lo, hi in (("single", .55, .80), ("scenario", .15, .35), ("multi", .02, .10)):
            share = all_types[t] / total
            if not lo <= share <= hi:
                warns.append(f"format mix: {t} is {share:.0%} of questions (target {lo:.0%}-{hi:.0%})")
        for lv in sorted(LEVELS):
            if all_levels[lv] / total < 0.15:
                warns.append(f"level mix: {lv} is only {all_levels[lv] / total:.0%} of questions")

    print(f"{total} questions in {len(files)} file(s); "
          f"types {dict(all_types)}; levels {dict(sorted(all_levels.items()))}")
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"{len(errors)} error(s), {len(warns)} warning(s)")
    return 1 if errors or (args.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
