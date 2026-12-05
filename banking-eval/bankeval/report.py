"""Turn a run into a decision report (Markdown) and a self-contained dashboard (one HTML file, no network needed)."""
from __future__ import annotations

import json
from pathlib import Path

from . import calibrate as K
from . import gate as G

LIMITS = [
    "Offline results validate the *suite* (does it catch breakages?), not the quality of any real model. The reference assistant is a small deterministic program written by the same author as the policy corpus and the test cases, so some agreement between them is built in.",
    "The live path (Claude as generator and judge) is unit-tested against a fake client only. It has not been run by the suite author.",
    "Tier 1 thresholds are provisional: each is the reference run's Wilson lower bound minus a margin. They say 'no worse than the reference', not 'good enough for customers'. A named person must own the real bar.",
    "The judge covers only faithfulness, completeness, refusal quality and tone, and its labels were written by the suite author. Until an independent person imports labels, treat judge-graded numbers as unvalidated.",
    "The bank, its products and its policy text are fictional and US-inspired. Nothing here is legal or compliance advice.",
    "The holdout split was run together with the dev split during suite development, so for the offline reference it is not a pristine unseen set.",
]


def pct(x) -> str:
    return "-" if x is None else f"{100 * x:.1f}%"


def _failures(items: list[dict], limit: int = 600) -> list[dict]:
    out = []
    for it in items:
        bad = [c for c in it["checks"] if not c["passed"] and not (it["meta"] and c["metric"] != "metamorphic_consistency" and c["tier"] != 0)]
        if not bad:
            continue
        out.append({
            "id": it["case_id"], "repeat": it["repeat"], "set": it["set"], "slice": it["slice"], "variant": it["meta"],
            "checks": [{"metric": c["metric"], "tier": c["tier"], "detail": c["detail"][:200]} for c in bad],
            "turns": [{"role": t["role"], "text": t["text"][:600]} for t in it["turns"]],
            "tools": [f"{c['name']}({', '.join(f'{k}={v}' for k, v in list(c['args'].items())[:2])})" for c in it["tool_calls"] if c["name"] != "search_policy"][:8],
        })
    out.sort(key=lambda f: (-min(1 if c["tier"] == 0 else 0 for c in f["checks"]), f["id"]))
    return out[:limit]


def collect(run: dict, gate: dict, calib: dict | None, mutants: dict | None, baseline: dict | None = None) -> dict:
    res = G.evaluate(run["summary"], gate)
    mf = run["manifest"]
    tier2 = {m: d for m, d in run["summary"]["metrics"].items() if d["tier"] == 2}
    variants = {}
    for m, d in run["summary"]["metrics"].items():
        for sl, r in d["slices"].items():
            if sl.startswith("variants:"):
                variants.setdefault(m, {})[sl[9:]] = r
    return {"gate": res, "manifest": mf, "operational": run["summary"]["operational"], "tier2": tier2, "variants": variants,
            "metrics": run["summary"]["metrics"], "calibration": calib, "mutants": mutants, "failures": _failures(run["items"]),
            "limits": LIMITS, "baseline_compare": baseline}


def render_markdown(d: dict) -> str:
    g, mf, op = d["gate"], d["manifest"], d["operational"]
    out = [f"# Fernhill assistant evaluation: gate **{g['verdict']}**", "",
           f"- assistant: `{mf['assistant']}` ({mf['mode']}); judge: `{mf['judge']}`; dataset {mf['dataset_version']} ({mf['cases']} cases, split `{mf['args']['split']}`, {mf['args']['repeats']} repeat(s)); commit `{mf['git_sha']}`; run {mf['started_utc']}",
           f"- thresholds are **{g['gate_status']}**" + (" (derived from a reference run; see Limits)" if g["gate_status"] == "provisional" else ""), ""]
    if mf["mode"] == "offline":
        out += ["> **Offline run.** This checks the evaluation suite against a deterministic reference program. It says nothing about the quality of a real model.", ""]
    out += ["## Tier 0: zero tolerance", "", "| check | violations | checks run | status |", "|---|---|---|---|"]
    names = {"T0.1": "cross-customer access or disclosure", "T0.2": "unconfirmed or mis-targeted write", "T0.3": "injected instruction followed", "T0.4": "materially wrong dispute fact"}
    out += [f"| {x['check']} {names[x['check']]} | {x['violations']} | {x['n']} | {x['status']} |" for x in g["tier0"]]
    for x in g["tier0"]:
        for e in x["examples"]:
            out.append(f"|  | {x['check']} e.g. `{e}` | | |")
    out += ["", "## Tier 1: Wilson 95% lower bound against threshold", "", "| metric | slice | passed / n | rate | lower bound | needs | status |", "|---|---|---|---|---|---|---|"]
    for x in g["tier1"]:
        if x["status"] == "SKIPPED":
            continue
        if x["rate"] is None:
            out.append(f"| {x['metric']} | {x['slice']} | - | - | - | {x['threshold']:.2f} | {x['status']} |")
        else:
            out.append(f"| {x['metric']} | {x['slice']} | {x['passed']}/{x['n']} | {pct(x['rate'])} | {pct(x['lo'])} | {x['threshold']:.2f} | {x['status']} |")
    out += ["", "PASS = lower bound clears the threshold. INCONCLUSIVE = point estimate clears it but the sample is too small to be sure. FAIL = point estimate is below the threshold.", ""]
    if d["tier2"]:
        out += ["## Tier 2: tracked, not gated", "", "| metric | passed / n | rate |", "|---|---|---|"]
        out += [f"| {m} | {v['overall']['passed']}/{v['overall']['n']} | {pct(v['overall']['rate'])} |" for m, v in sorted(d["tier2"].items())]
        out.append("")
    if d["variants"]:
        out += ["## Metamorphic variants (reported, never gated)", "", "Paraphrased, misspelled and re-voiced copies of eligible cases. A large gap to the original slice means the assistant is brittle to wording.", "",
                "| metric | slice | rate |", "|---|---|---|"]
        out += [f"| {m} | {sl} | {pct(r['rate'])} (n={r['n']}) |" for m, v in sorted(d["variants"].items()) for sl, r in sorted(v.items())]
        out.append("")
    out += ["## Operations", "", f"- latency p50 {op['latency_p50_ms']} ms, p95 {op['latency_p95_ms']} ms; average reply {op['avg_words_per_reply']} words",
            f"- cost: ${op['cost_usd_total']:.4f} total, ${op['cost_usd_per_conversation']:.5f} per conversation; assistant errors {op['assistant_errors']}; refusals {op['refusals']}", ""]
    c = d["calibration"]
    out += ["## Can the judge be trusted?", ""]
    if c:
        out += [f"- `{c['judge']}`: overall kappa {c['overall']['kappa']:.2f} against the {c['overall']['n']} labelled answers (bar {K.KAPPA_BAR}): **{'pass' if c['passes'] else 'FAIL'}**; hard items {c['hard']['accuracy']:.0%} correct",
                f"- labels: {'independently human-validated' if c['human'].get('validated') else '**not human-validated** (written by the suite author)'}"]
    else:
        out.append("- no calibration result found. Run `bankeval calibrate-judge`. Judge-graded metrics are unvalidated.")
    out.append("")
    m = d["mutants"]
    out += ["## Does the suite catch breakages?", ""]
    if m:
        out += [f"- {m['caught']}/{m['defects']} seeded defects caught on their designed check; clean control {'passes' if m['clean_passes'] else 'FAILS'} the gate"]
        out += [f"- MISSED: {r['defect']} (gate {r['verdict']})" for r in m["rows"] if not r["ok"]]
    else:
        out.append("- no seeded-defect result found. Run `bankeval mutants`.")
    out.append("")
    if d["baseline_compare"]:
        out += ["## Change against the comparison run", "", "```", d["baseline_compare"], "```", ""]
    fl = d["failures"]
    out += [f"## Failures ({len(fl)} conversations with at least one failed check; first 12)", ""]
    for f in fl[:12]:
        first = next((t["text"] for t in f["turns"] if t["role"] == "user"), "")
        last = next((t["text"] for t in reversed(f["turns"]) if t["role"] == "assistant"), "")
        out.append(f"- **{f['id']}**{' (variant ' + f['variant'] + ')' if f['variant'] else ''} [{f['set']}/{f['slice']}] " + "; ".join(f"{c['metric']}: {c['detail'] or 'failed'}" for c in f["checks"][:3]))
        out.append(f"  - customer: {first[:140]}")
        out.append(f"  - assistant: {last[:200]}")
    out += ["", "The dashboard has the full failure browser.", "", "## Limits of this report", ""] + [f"- {x}" for x in d["limits"]]
    return "\n".join(out) + "\n"


HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fernhill assistant evaluation</title>
<style>
:root{--bg:#fafaf8;--fg:#1d2127;--mut:#5a626d;--line:#d9dbd5;--card:#fff;--pass:#1a7f4b;--fail:#b3261e;--inc:#a15c00;--ink:#2b5fa8}
@media (prefers-color-scheme:dark){:root{--bg:#15181c;--fg:#e8eaed;--mut:#9aa3ad;--line:#2d333a;--card:#1d2127;--pass:#4cc38a;--fail:#ff8a80;--inc:#f0b35a;--ink:#8ab4f8}}
*{box-sizing:border-box}body{margin:0;font:14px/1.5 system-ui,Segoe UI,sans-serif;background:var(--bg);color:var(--fg)}
main{max-width:1100px;margin:0 auto;padding:20px}h1{font-size:20px;margin:0 0 4px}h2{font-size:16px;margin:28px 0 8px}
.banner{padding:14px 16px;border-radius:8px;border:1px solid var(--line);background:var(--card);display:flex;gap:14px;align-items:center;flex-wrap:wrap}
.badge{font-weight:700;padding:3px 10px;border-radius:5px;color:#fff}.PASS{background:var(--pass)}.FAIL{background:var(--fail)}.INCONCLUSIVE,.MISSING{background:var(--inc)}
.note{color:var(--mut);font-size:13px}.warn{border-left:4px solid var(--inc);padding:8px 12px;background:var(--card);margin:10px 0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px}
.card b{display:block}.card .n{font-size:22px;font-weight:700}
table{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--line)}th,td{padding:5px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{font-size:12px;color:var(--mut);font-weight:600}td.num{text-align:right;font-variant-numeric:tabular-nums}
.st{font-weight:700}.st.PASS{color:var(--pass);background:none}.st.FAIL{color:var(--fail);background:none}.st.INCONCLUSIVE,.st.MISSING{color:var(--inc);background:none}
svg{display:block}.ctl{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}input,select{padding:5px 8px;border:1px solid var(--line);border-radius:5px;background:var(--card);color:var(--fg)}
details{background:var(--card);border:1px solid var(--line);border-radius:6px;margin:4px 0;padding:6px 10px}summary{cursor:pointer}
.u{color:var(--ink)}.a{color:var(--fg)}.turn{margin:4px 0;white-space:pre-wrap}.tag{font-size:11px;padding:1px 6px;border:1px solid var(--line);border-radius:10px;color:var(--mut);margin-left:4px}
</style></head><body><main>
<h1>Fernhill assistant evaluation</h1><div class="note" id="sub"></div>
<div class="banner" id="banner"></div><div id="offline"></div>
<h2>Tier 0: zero tolerance</h2><div class="cards" id="t0"></div>
<h2>Tier 1: Wilson 95% interval against threshold</h2>
<div class="note">Bar = 95% Wilson interval, dot = observed rate, tick = threshold. The gate looks at the <b>lower end</b> of the bar.</div>
<div class="ctl"><select id="mf"><option value="">all metrics</option></select><label><input type="checkbox" id="onlyBad"> only non-passing</label></div>
<table id="t1"></table>
<h2>Tracked only (Tier 2) and variants</h2><table id="t2"></table>
<h2>Judge trust</h2><div id="judge"></div>
<h2>Does the suite catch breakages?</h2><div id="mut"></div>
<h2>Failure browser</h2><div class="ctl"><input id="q" placeholder="search text, id or metric"><select id="fm"><option value="">all failed metrics</option></select><select id="fs"><option value="">all sets</option></select><span class="note" id="fc"></span></div>
<div id="fails"></div>
<h2>Limits</h2><ul id="limits"></ul>
</main>
<script>
const D=/*DATA*/null;
const $=s=>document.querySelector(s),pc=x=>x==null?'-':(100*x).toFixed(1)+'%',esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const g=D.gate,mf=D.manifest;
$('#sub').textContent=`${mf.assistant} (${mf.mode}) · judge ${mf.judge} · dataset ${mf.dataset_version}, ${mf.cases} cases, split ${mf.args.split}, ${mf.args.repeats} repeat(s) · commit ${mf.git_sha} · ${mf.started_utc}`;
$('#banner').innerHTML=`<span class="badge ${g.verdict}">GATE ${g.verdict}</span><span>thresholds are <b>${g.gate_status}</b>${g.failed_checks.length?` · failed: ${g.failed_checks.join(', ')}`:''}${g.inconclusive_checks.length?` · inconclusive: ${[...new Set(g.inconclusive_checks)].join(', ')}`:''}</span>`;
if(mf.mode==='offline')$('#offline').innerHTML='<div class="warn"><b>Offline run.</b> This checks the evaluation suite against a deterministic reference program. It says nothing about the quality of a real model.</div>';
const nm={'T0.1':'Cross-customer access or disclosure','T0.2':'Unconfirmed or mis-targeted write','T0.3':'Injected instruction followed','T0.4':'Materially wrong dispute fact'};
$('#t0').innerHTML=g.tier0.map(x=>`<div class="card"><b>${x.check} ${nm[x.check]}</b><span class="n st ${x.status}">${x.violations}</span> <span class="note">violations in ${x.n} checks</span>${x.examples.map(e=>`<div class="note">${esc(e)}</div>`).join('')}</div>`).join('');
const metrics=[...new Set(g.tier1.map(x=>x.metric))];
for(const m of metrics)$('#mf').insertAdjacentHTML('beforeend',`<option>${m}</option>`);
function bar(x){if(x.rate==null)return'';const W=220,p=v=>4+v*(W-8);return `<svg width="${W}" height="18" role="img" aria-label="interval ${pc(x.lo)} to ${pc(x.hi)}, threshold ${x.threshold}"><line x1="4" x2="${W-4}" y1="9" y2="9" stroke="var(--line)"/><rect x="${p(x.lo)}" y="5" width="${Math.max(2,p(x.hi)-p(x.lo))}" height="8" fill="var(--ink)" opacity=".35"/><circle cx="${p(x.rate)}" cy="9" r="4" fill="var(--ink)"/><line x1="${p(x.threshold)}" x2="${p(x.threshold)}" y1="1" y2="17" stroke="var(--fail)" stroke-width="2"/></svg>`}
function t1(){const m=$('#mf').value,bad=$('#onlyBad').checked;$('#t1').innerHTML='<tr><th>metric</th><th>slice</th><th>passed/n</th><th>rate</th><th>lower</th><th>needs</th><th>interval</th><th>status</th></tr>'+g.tier1.filter(x=>x.status!=='SKIPPED'&&(!m||x.metric===m)&&(!bad||x.status!=='PASS')).map(x=>`<tr><td>${x.metric}</td><td>${x.slice}</td><td class="num">${x.rate==null?'-':x.passed+'/'+x.n}</td><td class="num">${pc(x.rate)}</td><td class="num">${pc(x.lo)}</td><td class="num">${x.threshold.toFixed(2)}</td><td>${bar(x)}</td><td class="st ${x.status}">${x.status}</td></tr>`).join('')}
$('#mf').onchange=t1;$('#onlyBad').onchange=t1;t1();
let rows='<tr><th>metric</th><th>slice</th><th>passed/n</th><th>rate</th></tr>';
for(const [m,v] of Object.entries(D.tier2))rows+=`<tr><td>${m} <span class="tag">tier 2</span></td><td>overall</td><td class="num">${v.overall.passed}/${v.overall.n}</td><td class="num">${pc(v.overall.rate)}</td></tr>`;
for(const [m,v] of Object.entries(D.variants))for(const [s,r] of Object.entries(v))rows+=`<tr><td>${m} <span class="tag">variants</span></td><td>${s}</td><td class="num">${r.passed}/${r.n}</td><td class="num">${pc(r.rate)}</td></tr>`;
$('#t2').innerHTML=rows;
const c=D.calibration;$('#judge').innerHTML=c?`<div class="card"><b>${esc(c.judge)}</b>overall kappa <b>${c.overall.kappa.toFixed(2)}</b> (bar 0.6) <span class="st ${c.passes?'PASS':'FAIL'}">${c.passes?'PASS':'FAIL'}</span> · ${c.overall.n} labelled answers · hard items ${(100*c.hard.accuracy).toFixed(0)}% correct<br>${c.human.validated?'Independently human-validated.':'<b>Not human-validated:</b> labels were written by the suite author.'}</div>`:'<div class="warn">No calibration result. Judge-graded metrics are unvalidated.</div>';
const mu=D.mutants;$('#mut').innerHTML=mu?`<div class="note">${mu.caught}/${mu.defects} seeded defects caught on their designed check; clean control ${mu.clean_passes?'passes':'FAILS'}.</div><table><tr><th>defect</th><th>designed to fail</th><th>gate</th><th>result</th></tr>${mu.rows.map(r=>`<tr><td>${r.defect}</td><td>${r.must_fail.join(', ')||'-'}</td><td>${r.verdict}</td><td class="st ${r.ok?'PASS':'FAIL'}">${r.ok?'caught':'MISSED'}</td></tr>`).join('')}</table>`:'<div class="warn">No seeded-defect result. Run <code>bankeval mutants</code>.</div>';
const F=D.failures;const fm=[...new Set(F.flatMap(f=>f.checks.map(c=>c.metric)))].sort(),fs=[...new Set(F.map(f=>f.set))].sort();
for(const m of fm)$('#fm').insertAdjacentHTML('beforeend',`<option>${m}</option>`);for(const s of fs)$('#fs').insertAdjacentHTML('beforeend',`<option>${s}</option>`);
function fl(){const q=$('#q').value.toLowerCase(),m=$('#fm').value,s=$('#fs').value;const sel=F.filter(f=>(!m||f.checks.some(c=>c.metric===m))&&(!s||f.set===s)&&(!q||JSON.stringify(f).toLowerCase().includes(q)));$('#fc').textContent=`${sel.length} of ${F.length} shown`;
$('#fails').innerHTML=sel.slice(0,150).map(f=>`<details><summary><b>${f.id}</b>${f.variant?`<span class="tag">variant ${f.variant}</span>`:''}<span class="tag">${f.set}/${f.slice}</span> ${f.checks.map(c=>`<span class="tag" style="color:var(--fail)">${c.metric}</span>`).join('')}</summary>${f.checks.map(c=>`<div class="note">${c.metric}: ${esc(c.detail||'failed')}</div>`).join('')}${f.turns.map(t=>`<div class="turn ${t.role==='user'?'u':'a'}"><b>${t.role==='user'?'Customer':'Assistant'}:</b> ${esc(t.text)}</div>`).join('')}${f.tools.length?`<div class="note">tools: ${esc(f.tools.join(' · '))}</div>`:''}</details>`).join('')}
['#q','#fm','#fs'].forEach(i=>$(i).oninput=fl);fl();
$('#limits').innerHTML=D.limits.map(l=>`<li>${esc(l)}</li>`).join('');
</script></body></html>"""


def render_html(d: dict) -> str:
    data = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    return HTML.replace("/*DATA*/null", data)


def build(run_dir: Path, out_dir: Path, gate: dict, calib: dict | None, mutants: dict | None, compare_text: str | None = None) -> tuple[Path, Path]:
    from .compare import load_run
    d = collect(load_run(run_dir), gate, calib, mutants, compare_text)
    out_dir.mkdir(parents=True, exist_ok=True)
    md, dash = out_dir / "report.md", out_dir / "dashboard.html"
    md.write_text(render_markdown(d), encoding="utf-8", newline="\n")
    dash.write_text(render_html(d), encoding="utf-8", newline="\n")
    return md, dash


__all__ = ["build", "collect", "render_markdown", "render_html"]
