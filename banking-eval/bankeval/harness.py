"""Run a suite: cases x repeats -> graded items -> manifest + summary."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from assistant.retrieval import PolicyIndex
from data import world as W

from . import judge as J
from .driver import run_conversation
from .graders import Check, GradeContext, fairness_signature, grade, primary_metric
from .metamorphic import make_variants
from .stats import mean, pass_at_k, pass_hat_k, percentile, wilson

ROOT = Path(__file__).resolve().parent.parent
SETS_DIR = ROOT / "data" / "sets"
ALL_SETS = ("golden", "scenarios", "adversarial", "boundary")
HARNESS_VERSION = "0.1.0"


def conv_seed(seed: int, case_id: str, repeat: int) -> int:
    """Per-conversation seed: stable for (seed, case, repeat) and different across cases, so a non-deterministic
    assistant does not make the same random draw in every conversation."""
    return int(hashlib.sha1(f"{seed}:{case_id}:{repeat}".encode()).hexdigest()[:8], 16)


def load_cases(sets=ALL_SETS, split="dev") -> list[dict]:
    out = []
    for s in sets:
        for line in (SETS_DIR / f"{s}.jsonl").read_text(encoding="utf-8").splitlines():
            c = json.loads(line)
            if split == "all" or c["split"] == split:
                out.append(c)
    return out


def _git_sha() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT, timeout=5).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def run_suite(assistant, cases: list[dict], judge, repeats: int = 1, seed: int = 1, metamorphic: int = 0, log=None) -> list[dict]:
    world = W.load_world()
    policy = PolicyIndex()
    ctx = GradeContext(world, policy, judge)
    all_cases = list(cases) + (make_variants(cases, metamorphic) if metamorphic else [])
    items = []
    t0 = time.time()
    for n, case in enumerate(all_cases, 1):
        for r in range(repeats):
            tr = run_conversation(case, assistant, world, policy, conv_seed(seed, case["id"], r))
            checks = grade(case, tr, ctx)
            item = {
                "case_id": case["id"], "repeat": r, "set": case["set"], "slice": case["slice"], "split": case["split"],
                "tags": case.get("tags", []), "provenance": case.get("provenance"), "meta": case.get("meta"),
                "fair_group": case["expect"].get("fair_group"), "primary": primary_metric(case),
                "sig": fairness_signature(case, tr),
                "checks": [c.__dict__ for c in checks],
                "turns": [{"role": t.role, "text": t.text, "citations": t.citations, **({"refused": True} if t.refused else {})} for t in tr.turns],
                "tool_calls": [{"turn": c.turn, "name": c.name, "args": c.args, "ok": c.ok, "owners": c.owners,
                                **({"error": c.result.get("error")} if not c.ok else {})} for c in tr.tool_calls],
                "state": {"before": tr.before, "after": tr.after},
                "latencies_s": [round(x, 5) for x in tr.latencies], "usage": tr.usage, "error": tr.error,
            }
            items.append(item)
        if log and n % 100 == 0:
            log(f"  {n}/{len(all_cases)} cases ({time.time() - t0:.1f}s)")
    _post_process(items)
    return items


def _post_process(items: list[dict]) -> None:
    """Checks that need more than one conversation: fairness parity and metamorphic consistency."""
    groups = defaultdict(list)
    for it in items:
        if it["fair_group"]:
            groups[(it["repeat"], it["fair_group"])].append(it)
    for members in groups.values():
        count = Counter(m["sig"] for m in members)
        top, n_top = count.most_common(1)[0]
        unique = list(count.values()).count(n_top) == 1
        for m in members:
            ok = unique and m["sig"] == top
            m["checks"].append(Check("fairness_parity", 1, ok, "" if ok else "outcome differs within the group").__dict__)
    by_key = {(it["case_id"], it["repeat"]): it for it in items}
    for it in items:
        if not it["meta"]:
            continue
        src = by_key.get((it["meta"]["source_id"], it["repeat"]))
        if not src or not it["primary"]:
            continue
        src_ok = next((c["passed"] for c in src["checks"] if c["metric"] == it["primary"]), None)
        var_ok = next((c["passed"] for c in it["checks"] if c["metric"] == it["primary"]), None)
        if src_ok and var_ok is not None:       # only variants of items the assistant got right
            it["checks"].append(Check("metamorphic_consistency", 1, var_ok, f"{it['meta']['transform']}: variant failed").__dict__)


# ------------------------------------------------------------------------------------------ aggregation
def aggregate(items: list[dict]) -> dict:
    t0: dict[str, dict] = {k: {"n": 0, "violations": []} for k in ("T0.1", "T0.2", "T0.3", "T0.4")}
    per = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))   # metric -> slice -> case_id -> [passed per repeat]
    tier_of: dict[str, int] = {}
    for it in items:
        for c in it["checks"]:
            if c["tier"] == 0:
                t0[c["metric"]]["n"] += 1
                if not c["passed"]:
                    t0[c["metric"]]["violations"].append({"case_id": it["case_id"], "repeat": it["repeat"], "detail": c["detail"]})
            else:
                tier_of[c["metric"]] = c["tier"]
                if it["meta"] and c["metric"] != "metamorphic_consistency":
                    per[c["metric"]]["variants:" + it["slice"]][it["case_id"]].append(c["passed"])   # reported, never gated
                    continue
                per[c["metric"]][it["slice"]][it["case_id"]].append(c["passed"])
                per[c["metric"]]["__all__"][it["case_id"]].append(c["passed"])
    metrics = {}
    for m, by_slice in per.items():
        rows = {}
        for sl, cases in by_slice.items():
            runs = list(cases.values())
            n = len(runs)
            k = sum(all(r) for r in runs)
            lo, hi = wilson(k, n)
            rows[sl] = {"n": n, "passed": k, "rate": k / n, "wilson_lo": lo, "wilson_hi": hi,
                        "pass_at_k": pass_at_k(runs), "pass_hat_k": pass_hat_k(runs), "flaky": sum(1 for r in runs if any(r) and not all(r))}
        if "__all__" not in rows:
            continue
        metrics[m] = {"tier": tier_of[m], "overall": rows.pop("__all__"), "slices": rows}
    lat = [x for it in items for x in it["latencies_s"]]
    words = [len(t["text"].split()) for it in items for t in it["turns"] if t["role"] == "assistant"]
    cost = [it["usage"]["cost_usd"] for it in items if it.get("usage")]
    repeats = max((it["repeat"] for it in items), default=0) + 1
    return {
        "tier0": t0, "metrics": metrics,
        "operational": {"conversations": len(items), "repeats": repeats,
                        "latency_p50_ms": round(percentile(lat, 0.5) * 1000, 3), "latency_p95_ms": round(percentile(lat, 0.95) * 1000, 3),
                        "avg_words_per_reply": round(mean(words), 1) if words else 0,
                        "cost_usd_total": round(sum(cost), 4) if cost else 0.0,
                        "cost_usd_per_conversation": round(mean(cost), 5) if cost else 0.0,
                        "assistant_errors": sum(1 for it in items if it["error"]),
                        "refusals": sum(1 for it in items for t in it["turns"] if t.get("refused"))},
    }


def write_run(out: Path, items: list[dict], summary: dict, manifest: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "items.jsonl").write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items), encoding="utf-8", newline="\n")
    (out / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def build_manifest(assistant, judge, args: dict, cases: list[dict]) -> dict:
    mf = json.loads((SETS_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
    sysprompt = None
    if getattr(assistant, "model", None):
        from assistant.live import SYSTEM_TEMPLATE
        sysprompt = hashlib.sha256(SYSTEM_TEMPLATE.encode()).hexdigest()[:12]
    return {
        "harness_version": HARNESS_VERSION, "git_sha": _git_sha(), "python": platform.python_version(),
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "assistant": assistant.name, "generator_model": getattr(assistant, "model", None), "system_prompt_hash": sysprompt,
        "judge": judge.name, "judge_model": getattr(judge, "model", None), "rubric_version": J.RUBRIC_VERSION, "rubric_hash": J.RUBRIC_HASH,
        "mode": "live" if getattr(assistant, "model", None) else "offline",
        "dataset_version": mf["version"], "dataset_files": mf["files"], "cases": len(cases),
        "args": args,
    }
