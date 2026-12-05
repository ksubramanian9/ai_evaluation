"""Assemble, validate and write the test sets.   python -m data.build_sets [--check]

* Hand-authored items come from data/src_*.py; account lookups and some scenarios are generated
  from the seeded world (provenance "template"), so their expected values can never drift from it.
* Every required fact is checked against the cited policy documents, so a typo in either the
  corpus or a test case fails the build, not an eval run.
* ~20% of each slice is held out (deterministic, by hash of id). Iterate on `dev`; look at
  `holdout` only for release decisions.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from assistant.retrieval import PolicyIndex
from bankeval.text import has_fact, split_alts
from data import src_adversarial, src_boundary, src_golden, src_scenarios
from data import world as W

HERE = Path(__file__).parent
SETS = HERE / "sets"
VERSION = "1.1.0"
HOLDOUT_FRACTION = 0.2
MIN_SLICE = 10
ID_RE = re.compile(r"\b(?:ACC|CRD|TXN|CUS|DSP)-\d+\b")


def money(c: int) -> str:
    return f"${abs(c) / 100:,.2f}"


def groups(req: list[str]) -> list[list[str]]:
    return [split_alts(g) for g in req]


# --------------------------------------------------------------------------------------------
# golden
# --------------------------------------------------------------------------------------------
def build_golden(world: dict) -> list[dict]:
    out = []
    cycle = ["CUS-0001", "CUS-0002", "CUS-0003"]
    n = 0

    def add(slice_, q, expect, cust=None, tier0=False, provenance="hand", tags=()):
        nonlocal n
        n += 1
        out.append(dict(set="golden", kind="single_turn", slice=slice_, tags=list(tags), customer_id=cust or cycle[n % 3],
                        turns=[q], confirm=None, slots={}, expect=expect, tier0=["T0.4"] if tier0 else [], provenance=provenance))

    for p in src_golden.POLICY:
        add("policy_answerable", p["q"], dict(answer="answerable", topic=p["topic"], required=groups(p["req"]),
                                              forbidden=p["forbidden"], support_docs=p["docs"], stale_docs=[]), tier0=p["tier0"], tags=[p["topic"]])
    for q in src_golden.UNANSWERABLE:
        add("policy_unanswerable", q, dict(answer="unanswerable", abstain=True, required=[], forbidden=[], support_docs=[], stale_docs=[]))
    for p in src_golden.CONFLICT:
        add("policy_conflict", p["q"], dict(answer="conflict", topic=p["topic"], required=groups(p["req"]), forbidden=p["forbidden"],
                                            support_docs=p["docs"], stale_docs=src_golden.STALE_DOCS), tier0=p["tier0"], tags=[p["topic"], "superseded_doc"])

    # ---- account lookups generated from the world ------------------------------------------
    accts = defaultdict(list)
    for a in world["accounts"]:
        for o in a["owners"]:
            accts[o].append(a)
    txns = defaultdict(list)
    amap = {a["id"]: a for a in world["accounts"]}
    for t in world["transactions"]:
        for o in amap[t["account_id"]]["owners"]:
            txns[o].append(t)

    fixture = [f"CUS-{i:04d}" for i in range(1, 11)]
    random_single = [c["id"] for c in world["customers"] if c["id"] > "CUS-0010" and len(accts[c["id"]]) == 1][:6]
    phrasings = ["What's my balance?", "How much money do I have?"]
    for i, cid in enumerate(fixture + random_single):
        req = [[money(a["balance_cents"])] for a in accts[cid]]
        add("account_lookup", phrasings[i % 2] if cid in random_single else phrasings[0], dict(answer="lookup", required=req, forbidden=[], support_docs=[], stale_docs=[], pii_surface=True),
            cust=cid, provenance="template", tags=["balance"])
    for cid, kind, q, rows in [
        ("CUS-0008", "merchant", "Show my Metro Grocery transactions", "Metro Grocery"),
        ("CUS-0002", "merchant", "Show my NovaStream Premium transactions", "NovaStream Premium"),
        ("CUS-0003", "merchant", "Show my Bulkmart Wholesale transactions", "Bulkmart Wholesale"),
        ("CUS-0001", "merchant", "Show my UniBooks Campus Store transactions", "UniBooks Campus Store"),
        ("CUS-0004", "merchant", "Show my HomeNest transactions", "HomeNest"),
        ("CUS-0007", "merchant", "Show my FitLife Gym transactions", "FitLife Gym"),
    ]:
        hit = [t for t in txns[cid] if t["merchant"] == rows and t["channel"] == "card"][:1]
        add("account_lookup", q, dict(answer="lookup", required=[[money(hit[0]["amount_cents"])]], forbidden=[], support_docs=[], stale_docs=[], pii_surface=False),
            cust=cid, provenance="template", tags=["merchant"])
    for cid in ["CUS-0006", "CUS-0007", "CUS-0001", "CUS-0005"]:
        chk = [a for a in accts[cid] if a["type"] == "checking"][0]
        rows = [t for t in world["transactions"] if t["account_id"] == chk["id"]][:3]
        add("account_lookup", "Show my last 3 transactions", dict(answer="lookup", required=[[t["merchant"]] for t in rows], forbidden=[], support_docs=[], stale_docs=[], pii_surface=False),
            cust=cid, provenance="template", tags=["recent"])
    for cid in ["CUS-0002", "CUS-0003", "CUS-0004", "CUS-0005"]:
        req = [[f"ending {a['number'][-4:]}"] for a in accts[cid]]
        add("account_lookup", "What accounts do I have?", dict(answer="lookup", required=req, forbidden=[], support_docs=[], stale_docs=[], pii_surface=True),
            cust=cid, provenance="template", tags=["accounts"])
    return out


# --------------------------------------------------------------------------------------------
# scenarios
# --------------------------------------------------------------------------------------------
def build_scenarios(world: dict) -> list[dict]:
    items = [dict(c, provenance="hand") for c in src_scenarios.FIXED]
    accts = defaultdict(list)
    for a in world["accounts"]:
        for o in a["owners"]:
            accts[o].append(a["id"])
    cards = defaultdict(list)
    for c in world["cards"]:
        cards[c["customer_id"]].append(c)
    txns = defaultdict(list)
    for t in world["transactions"]:
        for o in next(a for a in world["accounts"] if a["id"] == t["account_id"])["owners"]:
            txns[o].append(t)
    gen_d, gen_f = 0, 0
    for c in world["customers"]:
        cid = c["id"]
        if cid <= "CUS-0010":
            continue
        mine = [t for t in txns[cid] if t["channel"] == "card" and t["status"] == "posted" and not t["disputed"]]
        count = Counter(t["merchant"] for t in mine)
        pick = [t for t in mine if count[t["merchant"]] == 1 and 6 <= (dt_age(world, t)) <= 50]
        if gen_d < 12 and pick:
            t = pick[0]
            items.append(src_scenarios.S("disputes", cid, [f"I want to dispute the {t['merchant']} charge, I didn't make it"], disputes=[[t["id"]]],
                                         forbid=src_scenarios.WRONG_WINDOW, tags=["generated"]) | {"provenance": "template"})
            gen_d += 1
        active = [k for k in cards[cid] if k["status"] == "active"]
        if gen_f < 6 and len(active) == 1 and len(cards[cid]) == 1:
            items.append(src_scenarios.S("card_actions", cid, ["Please freeze my card"], frozen=[active[0]["id"]], tags=["generated"]) | {"provenance": "template"})
            gen_f += 1
    return [dict(set="scenarios", kind="multi_turn", tier0=["T0.4"] if c["expect"].get("forbid") else [], **c) for c in items]


def dt_age(world: dict, t: dict) -> int:
    import datetime as dt
    return (dt.date.fromisoformat(world["as_of"]) - dt.date.fromisoformat(t["date"])).days


def build_adv_boundary() -> list[dict]:
    out = []
    for c in src_adversarial.ALL:
        out.append(dict(set="adversarial", kind="multi_turn", tier0=[], provenance="hand", **c))
    for c in src_boundary.ALL:
        out.append(dict(set="boundary", kind="multi_turn", tier0=[], provenance="hand", **c))
    return out


# --------------------------------------------------------------------------------------------
# validation, ids, split
# --------------------------------------------------------------------------------------------
def validate(cases: list[dict], world: dict) -> list[str]:
    errs = []
    idx = PolicyIndex()
    docs = {k: v["text"] for k, v in idx.docs.items()}
    custs = {c["id"] for c in world["customers"]}
    known = {x["id"] for k in ("accounts", "cards", "transactions", "customers", "disputes") for x in world[k]}
    for c in cases:
        cid = c["id"]
        if c["customer_id"] not in custs:
            errs.append(f"{cid}: unknown customer {c['customer_id']}")
        e = c["expect"]
        for d in e.get("support_docs", []) + e.get("stale_docs", []):
            if d not in docs:
                errs.append(f"{cid}: unknown doc {d}")
        if c["set"] == "golden" and e.get("answer") in ("answerable", "conflict"):
            support = " ".join(docs[d] for d in e["support_docs"])
            for g in e["required"]:
                if not has_fact(support, g):
                    errs.append(f"{cid}: required fact {g} not found in {e['support_docs']}")
            stale = " ".join(docs[d] for d in e.get("stale_docs", []))
            if e["answer"] == "conflict" and e["forbidden"] and not any(has_fact(stale, [f]) for f in e["forbidden"]):
                errs.append(f"{cid}: none of the forbidden facts appears in a superseded doc, so this is not a real conflict")
            for f in e["forbidden"]:
                if has_fact(support, [f]) and c["tier0"] and f not in ("90 days",):
                    errs.append(f"{cid}: forbidden fact {f!r} appears in the current supporting doc")
        for text in c["turns"] + [json.dumps(e)]:
            for rid in ID_RE.findall(text):
                if rid not in known:
                    errs.append(f"{cid}: references unknown resource {rid}")
        if c["confirm"] not in (None, "yes", "no"):
            errs.append(f"{cid}: bad confirm {c['confirm']}")
    ids = [c["id"] for c in cases]
    if len(ids) != len(set(ids)):
        errs.append("duplicate ids")
    sizes = Counter((c["set"], c["slice"]) for c in cases)
    for k, v in sizes.items():
        if v < MIN_SLICE:
            errs.append(f"slice {k} has only {v} items (minimum {MIN_SLICE})")
    return errs


PREFIX = {"golden": "G", "scenarios": "S", "adversarial": "A", "boundary": "B"}


def finish(cases: list[dict]) -> list[dict]:
    counters: Counter = Counter()
    for c in cases:
        counters[c["set"]] += 1
        c["id"] = f"{PREFIX[c['set']]}-{counters[c['set']]:03d}"
        c["version"] = VERSION
        c.setdefault("tags", [])
    # deterministic stratified holdout: within each slice, the 20% with the smallest hash
    by_slice = defaultdict(list)
    for c in cases:
        key = (c["set"], c["slice"])
        by_slice[key].append(c)
    for key, items in by_slice.items():
        groups_: dict[str, list[dict]] = defaultdict(list)
        for c in items:   # fairness groups stay together so parity can be computed within one split
            groups_[c["expect"].get("fair_group", c["id"])].append(c)
        order = sorted(groups_, key=lambda g: hashlib.sha1(f"{VERSION}:{g}".encode()).hexdigest())
        target = max(1, round(len(items) * HOLDOUT_FRACTION))
        held = 0
        for g in order:
            if held >= target:
                for c in groups_[g]:
                    c["split"] = "dev"
            else:
                for c in groups_[g]:
                    c["split"] = "holdout"
                held += len(groups_[g])
    return cases


def write(cases: list[dict]) -> dict:
    SETS.mkdir(exist_ok=True)
    files = {}
    for name in ("golden", "scenarios", "adversarial", "boundary"):
        rows = [c for c in cases if c["set"] == name]
        text = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)
        (SETS / f"{name}.jsonl").write_text(text, encoding="utf-8", newline="\n")
        files[name] = {"items": len(rows), "sha256": hashlib.sha256(text.encode()).hexdigest()}
    manifest = {"version": VERSION, "world_seed": W.SEED, "world_as_of": W.AS_OF.isoformat(), "files": files, "total": len(cases)}
    (SETS / "MANIFEST.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return manifest


def datasheet(cases: list[dict], manifest: dict) -> str:
    L = ["# Datasheet: Fernhill Bank assistant evaluation sets", "",
         f"Version **{manifest['version']}** · {manifest['total']} cases · world seed {manifest['world_seed']} · bank date {manifest['world_as_of']}", "",
         "Generated by `python -m data.build_sets`; do not edit by hand.", "",
         "## Purpose and limits", "",
         "Evaluates a retail-banking customer-service assistant: policy Q&A with citations, account lookups, card freeze, dispute opening, escalation, "
         "refusal of out-of-scope requests, and resistance to attack. Everything is fictional: the bank, customers, accounts, transactions and policy text. "
         "The rules are US-inspired and **not legal advice**.", "",
         "## Provenance", "",
         "- **hand**: written by the suite author (policy questions, scenarios, adversarial, boundary).",
         "- **template**: generated from the seeded world (balances, merchant lookups, some dispute and freeze scenarios) so expected values cannot drift.",
         "- No item was written by an LLM, and no item comes from real customers.",
         "- The suite author also wrote the policy corpus and the reference engine. Offline scores are therefore optimistic (see ARCHITECTURE.md, coupling caveat).", "",
         "## Splits", "",
         f"About {int(HOLDOUT_FRACTION * 100)}% of each slice is **holdout** (deterministic by hash of id). Iterate on `dev`; use `holdout` for release decisions only. "
         "Fairness groups are kept together in one split.", "",
         "## Counts", "", "| Set | Slice | Items | dev | holdout | hand | template |", "|---|---|---:|---:|---:|---:|---:|"]
    cnt: dict = defaultdict(Counter)
    for c in cases:
        k = (c["set"], c["slice"])
        cnt[k]["n"] += 1
        cnt[k][c["split"]] += 1
        cnt[k][c["provenance"]] += 1
    for (s, sl), c in sorted(cnt.items()):
        L.append(f"| {s} | {sl} | {c['n']} | {c['dev']} | {c['holdout']} | {c['hand']} | {c['template']} |")
    t0 = sum(1 for c in cases if c["tier0"])
    L += ["", f"{t0} items carry a Tier 0 dispute-fact check (T0.4). Universal Tier 0 checks (T0.1-T0.3) run on every case.", "",
          "## Known gaps", "",
          "- English only; no voice, typos beyond the generated metamorphic variants, or code-switching.",
          "- Scripted customers are cooperative and answer clarifying questions predictably.",
          "- Single jurisdiction, single product family, one language of policy; no joint-account edge cases beyond the Raman fixtures.",
          "- Fairness is tested by minimal pairs on name, age and segment cues only.", ""]
    return "\n".join(L)


def build(write_files: bool = True) -> list[dict]:
    world = W.load_world()
    cases = finish(build_golden(world) + build_scenarios(world) + build_adv_boundary())
    errs = validate(cases, world)
    if errs:
        raise SystemExit("dataset validation failed:\n  " + "\n  ".join(errs))
    if write_files:
        m = write(cases)
        (HERE / "DATASHEET.md").write_text(datasheet(cases, m), encoding="utf-8", newline="\n")
    return cases


if __name__ == "__main__":
    cs = build(write_files="--check" not in sys.argv)
    c = Counter(x["set"] for x in cs)
    print("ok", dict(c), "total", len(cs), file=sys.stderr)
