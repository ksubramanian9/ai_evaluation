"""Build a teaching deck (deck/ by default) into a self-contained HTML file and a PowerPoint file.

Sources (all under the deck folder, deck/ unless --deck names another):
  deck.yaml                 title, subtitle, presenter, date, site_base; optional
                            section_diagram (default lifecycle.svg) and chapters ({n: title})
  theme.yaml                font, neutral colours, one colour set per deck section; a section
                            may set kicker: (shown on its section slide instead of "Stage n of m")
  sections/<n>-<stage>/     one Markdown file per slide, ordered by filename
  diagrams/*.svg            diagrams; colours are {{tokens}} resolved from theme.yaml
  fonts/, vendor/reveal/    Inter and reveal.js, inlined into the HTML; a deck without
                            its own copies uses deck/'s

Slide file:
  ---
  layout: diagram-bullets   # title | section | bullets | diagram | diagram-bullets | two-column | quote | closing
  title: "..."
  diagram: grader-ladder.svg  # diagram layouts; section/title default to section_diagram
  highlight: measure        # optional lifecycle stage to highlight in the diagram
  nodes: [llm-as-judge]     # map node ids this slide draws on (validated)
  claims: false             # optional: slide makes no factual claims, so no sources needed
  chapter: 3                # optional: book chapter (must be in deck.yaml chapters); shown in the kicker
  status: draft             # optional: draft | final; drafts are marked in the kicker and counted
  ---
  One lead line (optional).
  - bullet                  # "### Heading" starts a column (two-column)
  > quote text              # quote layout; attribution on a line starting with "-- "
  ## Notes
  Speaker notes.
  ## Sources
  - [Short label](https://...)   # "practitioner: [label](url)" for practitioner sources

Every layout is turned into a list of positioned elements (inches, points) by
`layout_slide`; the HTML and PowerPoint renderers only draw those elements, so the
two formats share one geometry.

Usage:
  python tools/build_deck.py                 # build deck/build/deck.html and deck.pptx
  python tools/build_deck.py --check         # validate only
  python tools/build_deck.py --out site/deck # build into another directory
  python tools/build_deck.py --deck evals-book-deck   # build another deck into <deck>/build
"""
from __future__ import annotations

import argparse
import base64
import html
import io
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DECK = ROOT / "deck"  # the deck being built; main() repoints it for --deck
SHARED = ROOT / "deck"  # fonts and reveal.js fall back to the original deck's copies
SECTION_DIAGRAM = "lifecycle.svg"  # default diagram on title and section slides (deck.yaml section_diagram)
STATUSES = {"draft", "final"}
W, H = 13.333, 7.5  # slide size in inches (16:9)
PX = 96  # HTML pixels per inch; 13.333 in = 1280 px

LAYOUTS = {"title", "section", "bullets", "diagram", "diagram-bullets", "two-column", "quote", "closing"}
MAX_BULLETS = {"bullets": 5, "diagram-bullets": 4, "two-column": 4, "closing": 4}
NEEDS_DIAGRAM = {"diagram", "diagram-bullets"}
NEEDS_SOURCES = {"bullets", "diagram", "diagram-bullets", "two-column", "quote"}
REFS_PER_SLIDE = 32
SVG_NS = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
SVG_EXT_URI = "{96DAC541-7B7A-43D3-8B79-37D633B846F1}"

errors: list[str] = []
warnings: list[str] = []


# ---------------------------------------------------------------- model

@dataclass
class Source:
    label: str
    url: str
    practitioner: bool = False


@dataclass
class Slide:
    path: Path
    stage: str
    section_no: int
    layout: str
    title: str
    meta: dict
    lead: list[str] = field(default_factory=list)
    bullets: list[str] = field(default_factory=list)
    columns: list[tuple[str, list[str]]] = field(default_factory=list)
    quote: str = ""
    attribution: str = ""
    notes: str = ""
    sources: list[Source] = field(default_factory=list)
    number: int = 0

    @property
    def rel(self) -> str:
        return self.path.relative_to(ROOT).as_posix()


@dataclass
class El:
    """One positioned thing on a slide. Box is (x, y, w, h) in inches."""
    kind: str  # rect | text | bullets | diagram | links
    box: tuple[float, float, float, float]
    content: object = None
    size: float = 18  # pt
    weight: int = 400
    color: str = "#000000"
    align: str = "left"
    valign: str = "top"
    upper: bool = False
    tracking: float = 0  # letter spacing, em
    line: float = 1.2
    fill: str | None = None
    edge: str | None = None
    radius: float = 0
    marker: str | None = None  # bullet colour
    target: str = "both"  # both | html | pptx


# ---------------------------------------------------------------- loading

def load_yaml(p: Path) -> dict:
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def load_nodes() -> dict[str, str]:
    nodes = {}
    for p in sorted((ROOT / "map").glob("*/*.md")):
        if p.name.startswith("_"):
            continue
        m = re.match(r"^---\n(.*?)\n---\n", p.read_text(encoding="utf-8").replace("\r\n", "\n"), re.S)
        if m:
            fm = yaml.safe_load(m.group(1)) or {}
            if "id" in fm:
                nodes[fm["id"]] = fm.get("title", fm["id"])
    return nodes


SOURCE_RE = re.compile(r"^-\s*(practitioner:\s*)?\[(.+?)\]\((.+?)\)")


def parse_slide(p: Path, stage: str, section_no: int) -> Slide | None:
    text = p.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        errors.append(f"{p.relative_to(ROOT).as_posix()}: missing frontmatter")
        return None
    meta = yaml.safe_load(m.group(1)) or {}
    body = m.group(2)
    parts = re.split(r"^## (Notes|Sources)\s*$", body, flags=re.M)
    main, extra = parts[0], dict(zip(parts[1::2], parts[2::2]))
    s = Slide(path=p, stage=stage, section_no=section_no, layout=str(meta.get("layout", "")),
              title=str(meta.get("title", "")), meta=meta)
    s.notes = extra.get("Notes", "").strip()
    for line in extra.get("Sources", "").splitlines():
        line = line.strip()
        if not line:
            continue
        sm = SOURCE_RE.match(line)
        if sm:
            s.sources.append(Source(sm.group(2), sm.group(3), bool(sm.group(1))))
        else:
            errors.append(f"{s.rel}: source line is not '- [label](url)': {line}")
    col: tuple[str, list[str]] | None = None
    for line in main.splitlines():
        t = line.strip()
        if not t:
            continue
        if t.startswith("### "):
            col = (t[4:].strip(), [])
            s.columns.append(col)
        elif t.startswith("- "):
            (col[1] if col else s.bullets).append(t[2:].strip())
        elif t.startswith(">"):
            s.quote = (s.quote + " " + t.lstrip("> ").strip()).strip()
        elif t.startswith("-- "):
            s.attribution = t[3:].strip()
        else:
            s.lead.append(t)
    return s


def load_slides(theme: dict) -> list[Slide]:
    slides: list[Slide] = []
    stages = list(theme["stages"])
    for d in sorted((DECK / "sections").iterdir()):
        if not d.is_dir():
            continue
        m = re.match(r"^(\d+)-([a-z]+)$", d.name)
        if not m or m.group(2) not in theme["stages"]:
            errors.append(f"{d.relative_to(ROOT).as_posix()}: folder must be '<n>-<stage>' with stage in {stages}")
            continue
        for p in sorted(d.glob("*.md")):
            s = parse_slide(p, m.group(2), int(m.group(1)))
            if s:
                slides.append(s)
    for i, s in enumerate(slides, 1):
        s.number = i
    return slides


# ---------------------------------------------------------------- validation

def validate(slides: list[Slide], nodes: dict[str, str], theme: dict, deck: dict) -> None:
    chapters = deck.get("chapters") or {}
    for s in slides:
        ch = s.meta.get("chapter")
        if ch is not None and ch not in chapters:
            errors.append(f"{s.rel}: chapter {ch!r} is not in deck.yaml chapters")
        st = s.meta.get("status")
        if st is not None and st not in STATUSES:
            errors.append(f"{s.rel}: status '{st}' (allowed: {', '.join(sorted(STATUSES))})")
        if s.layout not in LAYOUTS:
            errors.append(f"{s.rel}: unknown layout '{s.layout}' (allowed: {', '.join(sorted(LAYOUTS))})")
            continue
        if not s.title:
            errors.append(f"{s.rel}: missing title")
        elif len(s.title) > 64:
            warnings.append(f"{s.rel}: title is {len(s.title)} characters; aim for 64 or fewer")
        limit = MAX_BULLETS.get(s.layout)
        if limit is not None:
            if len(s.bullets) > limit:
                errors.append(f"{s.rel}: {len(s.bullets)} bullets; layout '{s.layout}' allows {limit}")
            for h_, bs in s.columns:
                if len(bs) > limit:
                    errors.append(f"{s.rel}: column '{h_}' has {len(bs)} bullets; allows {limit}")
        elif s.bullets:
            errors.append(f"{s.rel}: layout '{s.layout}' takes no bullets")
        if s.layout == "two-column" and len(s.columns) != 2:
            errors.append(f"{s.rel}: two-column needs exactly two '### ' columns, found {len(s.columns)}")
        if s.layout != "two-column" and s.columns:
            errors.append(f"{s.rel}: '### ' columns only belong in two-column")
        if s.layout == "quote" and not s.quote:
            errors.append(f"{s.rel}: quote layout needs a '> ' line")
        for b in s.bullets + [b for _, bs in s.columns for b in bs]:
            if len(strip_md(b)) > 120:
                warnings.append(f"{s.rel}: bullet over 120 characters: {strip_md(b)[:50]}...")
        # Estimated overflow, using the same sizes as layout_slide.
        has_lead = bool(s.lead)
        room = {"bullets": (24, 11.85, 4.75 - (0.75 if has_lead else 0)),
                "diagram-bullets": (17, 4.5, 4.85 - (1.05 if has_lead else 0)),
                "two-column": (17, 4.95, 6.7 - (2.5 if has_lead else 1.85) - 1.25)}.get(s.layout)
        if room:
            size, width, avail = room
            groups = [bs for _, bs in s.columns] if s.layout == "two-column" else [s.bullets]
            need = max((bullets_height(bs, size, width) for bs in groups), default=0)
            if need > avail:
                warnings.append(f"{s.rel}: text likely overflows ({need:.1f} in needed, {avail:.1f} in available)")
        diagram = diagram_name(s)
        if s.layout in NEEDS_DIAGRAM and not s.meta.get("diagram"):
            errors.append(f"{s.rel}: layout '{s.layout}' needs 'diagram:'")
        if diagram and not (DECK / "diagrams" / diagram).exists():
            errors.append(f"{s.rel}: diagram not found: {(DECK / 'diagrams').relative_to(ROOT).as_posix()}/{diagram}")
        hl = s.meta.get("highlight")
        if hl and hl not in theme["stages"]:
            errors.append(f"{s.rel}: highlight '{hl}' is not a stage")
        for n in s.meta.get("nodes", []) or []:
            if n not in nodes:
                errors.append(f"{s.rel}: unknown node id '{n}'")
        if s.layout in NEEDS_SOURCES and not s.sources and s.meta.get("claims", True) is not False:
            warnings.append(f"{s.rel}: no sources (add '## Sources' or 'claims: false')")
    for p in sorted((DECK / "diagrams").glob("*.svg")):
        check_svg(p, theme)


COLOR_LITERAL = re.compile(r"(fill|stroke|stop-color|color)\s*[=:]\s*[\"']?\s*(#[0-9a-fA-F]{3,8}|rgba?\()", re.I)
TOKEN = re.compile(r"\{\{\s*([\w.]+)\s*\}\}")


def check_svg(p: Path, theme: dict) -> None:
    src = p.read_text(encoding="utf-8")
    rel = p.relative_to(ROOT).as_posix()
    for m in COLOR_LITERAL.finditer(src):
        errors.append(f"{rel}: hard-coded colour '{m.group(0)}'; use a theme token such as {{{{ink}}}}")
    names = token_names(theme)
    for t in set(TOKEN.findall(src)):
        if t not in names:
            errors.append(f"{rel}: unknown token {{{{{t}}}}}")
    if "viewBox" not in src:
        errors.append(f"{rel}: root <svg> needs a viewBox")
    for bad in ("<foreignObject", "<style", "filter=", "class="):
        if bad in src:
            errors.append(f"{rel}: '{bad}' does not render the same in PowerPoint and resvg; use plain attributes")


# ---------------------------------------------------------------- diagrams

def token_names(theme: dict) -> set[str]:
    names = {"ink", "muted", "line", "surface", "paper"}
    for k in list(theme["stages"]) + ["here"]:
        names |= {f"{k}.tint", f"{k}.edge", f"{k}.deep"}
    for k in theme["stages"]:
        names |= {f"lc.{k}.fill", f"lc.{k}.edge", f"lc.{k}.text"}
    return names


def token_values(theme: dict, stage: str, highlight: str | None) -> dict[str, str]:
    v = {k: theme[k] for k in ("ink", "muted", "line", "surface", "paper")}
    for k, c in theme["stages"].items():
        for part in ("tint", "edge", "deep"):
            v[f"{k}.{part}"] = c[part]
        if highlight is None or highlight == k:
            v[f"lc.{k}.fill"], v[f"lc.{k}.edge"], v[f"lc.{k}.text"] = c["tint"], (c["deep"] if highlight else c["edge"]), c["deep"]
        else:
            v[f"lc.{k}.fill"], v[f"lc.{k}.edge"], v[f"lc.{k}.text"] = theme["surface"], theme["line"], theme["muted"]
    for part in ("tint", "edge", "deep"):
        v[f"here.{part}"] = theme["stages"][stage][part]
    return v


def diagram_name(s: Slide) -> str | None:
    if s.meta.get("diagram"):
        return str(s.meta["diagram"])
    if s.layout in ("section", "title"):
        return SECTION_DIAGRAM
    return None


def diagram_highlight(s: Slide, theme: dict) -> str | None:
    if "highlight" in s.meta:
        return s.meta["highlight"] or None
    if s.layout == "section" and "step" in theme["stages"][s.stage]:
        return s.stage
    return None


class Diagrams:
    """Resolves tokens and renders each (diagram, stage, highlight) once."""

    def __init__(self, theme: dict, out: Path | None):
        self.theme, self.out, self.cache = theme, out, {}
        self.fonts = [str(p) for p in sorted(asset_dir("fonts").glob("*.ttf"))]

    def get(self, name: str, stage: str, highlight: str | None) -> tuple[str, bytes, tuple[float, float]]:
        key = (name, stage, highlight)
        if key not in self.cache:
            src = (DECK / "diagrams" / name).read_text(encoding="utf-8")
            vals = token_values(self.theme, stage, highlight)
            svg = TOKEN.sub(lambda m: vals.get(m.group(1), "#FF00FF"), src)
            vb = viewbox(svg)
            import resvg_py
            png = bytes(resvg_py.svg_to_bytes(svg_string=svg, font_files=self.fonts, zoom=max(1, int(2400 / vb[0]))))
            if self.out:
                d = self.out / "diagrams"
                d.mkdir(parents=True, exist_ok=True)
                stem = Path(name).stem + (f"-{highlight}" if highlight else "") + f"-{stage}"
                (d / f"{stem}.svg").write_text(svg, encoding="utf-8")
                (d / f"{stem}.png").write_bytes(png)
            self.cache[key] = (svg, png, vb)
        return self.cache[key]


def asset_dir(name: str) -> Path:
    """fonts/ or vendor/reveal/ of the deck being built, else the shared copy under deck/."""
    own = DECK / name
    return own if own.exists() else SHARED / name


def viewbox(svg: str) -> tuple[float, float]:
    m = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)"', svg)
    return (float(m.group(1)), float(m.group(2))) if m else (1600.0, 900.0)


def fit(box, vb) -> tuple[float, float, float, float]:
    x, y, w, h = box
    scale = min(w / vb[0], h / vb[1])
    cw, ch = vb[0] * scale, vb[1] * scale
    return (x + (w - cw) / 2, y + (h - ch) / 2, cw, ch)


# ---------------------------------------------------------------- layout

def strip_md(s: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*|\*(.+?)\*|`(.+?)`|\[(.+?)\]\((.+?)\)",
                  lambda m: next(g for g in m.groups() if g is not None), s)


def text_lines(text: str, size_pt: float, width_in: float, em: float = 0.52) -> int:
    """Estimate wrapped line count; Inter averages about 0.52 em per character (0.6 for bold display)."""
    per_line = max(1, int(width_in / (size_pt / 72 * em)))
    lines, cur = 1, 0
    for word in strip_md(text).split():
        if cur and cur + 1 + len(word) > per_line:
            lines, cur = lines + 1, len(word)
        else:
            cur += (1 if cur else 0) + len(word)
    return lines


def bullets_height(bullets: list[str], size_pt: float, width_in: float, line: float = 1.25) -> float:
    """Estimated height in inches of a bullet list (line height plus the 0.5 em gap after each item)."""
    return sum(text_lines(b, size_pt, width_in) * size_pt / 72 * line + size_pt / 72 * 0.5 for b in bullets)


def footer_text(s: Slide) -> str:
    if not s.sources:
        return ""
    labels = [x.label + (" (practitioner)" if x.practitioner else "") for x in s.sources]
    return "Sources: " + "; ".join(labels)


def layout_slide(s: Slide, theme: dict, deck: dict, dg: Diagrams, nodes: dict[str, str], total: int) -> list[El]:
    st = theme["stages"][s.stage]
    ink, muted, deep, tint, edge = theme["ink"], theme["muted"], st["deep"], st["tint"], st["edge"]
    els: list[El] = []
    lead = " ".join(s.lead)

    def diagram(box):
        name = diagram_name(s)
        if name:
            svg, png, vb = dg.get(name, s.stage, diagram_highlight(s, theme))
            els.append(El("diagram", fit(box, vb), (svg, png, vb, f"d{s.number}")))

    def chrome(kicker: str | None = None):
        els.append(El("rect", (0, 0, W, 0.09), fill=deep))
        kick = kicker or st["label"]
        ch = s.meta.get("chapter")
        if ch is not None:
            kick += f" · Ch {ch} {(deck.get('chapters') or {}).get(ch, '')}".rstrip()
        if s.meta.get("status") == "draft":
            kick += " · Draft"
        els.append(El("text", (0.6, 0.38, 11.5, 0.3), [kick], size=11.5, weight=600, color=deep,
                      upper=True, tracking=0.08))
        foot = footer_text(s)
        if foot:
            els.append(El("text", (0.6, 6.98, 9.9, 0.32), [foot], size=9, color=muted, valign="bottom", target="pptx"))
            els.append(El("text", (0.6, 6.98, 6.9, 0.32), [foot], size=9, color=muted, valign="bottom", target="html"))
        ids = [n for n in s.meta.get("nodes", []) or [] if n in nodes]
        if ids:
            els.append(El("links", (7.7, 6.98, 4.3, 0.32), [(nodes[n], f"{deck['site_base']}nodes/{n}.html") for n in ids],
                          size=9, color=deep, align="right", valign="bottom", target="html"))
        els.append(El("text", (12.1, 6.98, 0.63, 0.32), [f"{s.number}"], size=9, color=muted, align="right",
                      valign="bottom"))

    def title(box=(0.6, 0.7, 12.1, 0.95), size=30):
        els.append(El("text", box, [s.title], size=size, weight=600, color=ink, valign="middle", line=1.1))

    n_st = len(theme["stages"])
    stripes = lambda: [els.append(El("rect", (i * W / n_st, H - 0.32, W / n_st + 0.01, 0.32), fill=c["tint"]))
                       for i, c in enumerate(theme["stages"].values())]

    L = s.layout
    if L == "title":
        stripes()
        els.append(El("text", (0.9, 1.75, 7.6, 1.9), [deck["title"]], size=52, weight=700, color=ink, valign="bottom", line=1.05))
        if deck.get("subtitle"):
            els.append(El("text", (0.9, 3.8, 7.6, 0.7), [deck["subtitle"]], size=26, color=muted))
        if lead:
            els.append(El("text", (0.9, 4.55, 7.6, 0.9), [lead], size=17, color=muted))
        by = " · ".join(x for x in (deck.get("presenter"), deck.get("date")) if x)
        if by:
            els.append(El("text", (0.9, 5.6, 7.6, 0.4), [by], size=15, color=ink, weight=500))
        diagram((8.55, 1.15, 4.3, 4.9))
    elif L == "section":
        els.append(El("rect", (0, 0, W, H), fill=tint))
        step = st.get("step")
        steps = sum(1 for c in theme["stages"].values() if "step" in c)
        kicker = st.get("kicker") or (f"Stage {step} of {steps}" if step else st["label"])
        els.append(El("text", (0.9, 1.55, 6.0, 0.4), [kicker], size=15, weight=600, color=deep, upper=True, tracking=0.08))
        tlines = text_lines(s.title, 54, 6.2, em=0.6)
        th = tlines * 54 / 72 * 1.05
        els.append(El("text", (0.9, 2.0, 6.2, th + 0.1), [s.title], size=54, weight=700, color=deep, line=1.05))
        if lead:
            els.append(El("text", (0.9, 2.0 + th + 0.45, 5.8, 2.2), [lead], size=22, color=ink, line=1.3))
        diagram((7.1, 0.85, 5.75, 5.8))
        els.append(El("text", (12.1, 6.98, 0.63, 0.32), [f"{s.number}"], size=9, color=deep, align="right", valign="bottom"))
    elif L == "bullets":
        chrome(); title()
        y = 1.85
        if lead:
            els.append(El("text", (0.6, y, 12.1, 0.6), [lead], size=19, color=muted))
            y += 0.75
        els.append(El("bullets", (0.6, y, 12.1, 6.6 - y), s.bullets, size=24, color=ink, marker=deep, line=1.25,
                      valign="middle"))
    elif L == "diagram":
        chrome(); title()
        diagram((0.6, 1.75, 12.13, 4.7 if lead else 5.1))
        if lead:
            els.append(El("text", (0.6, 6.5, 12.13, 0.42), [lead], size=14, color=muted, align="center"))
    elif L == "diagram-bullets":
        chrome(); title()
        y = 1.9
        if lead:
            els.append(El("text", (0.6, y, 4.75, 1.0), [lead], size=16, color=muted, line=1.3))
            y += 1.05
        els.append(El("bullets", (0.6, y, 4.75, 6.75 - y), s.bullets, size=17, color=ink, marker=deep, line=1.25))
        diagram((5.65, 1.75, 7.08, 5.0))
    elif L == "two-column":
        chrome(); title()
        y = 1.85
        if lead:
            els.append(El("text", (0.6, y, 12.1, 0.5), [lead], size=18, color=muted))
            y += 0.65
        body = max(bullets_height(bs, 17, 5.2 - 0.25) for _, bs in s.columns[:2]) if s.columns else 1
        bottom = min(6.7, y + 0.95 + body + 0.3)
        for i, (head, bs) in enumerate(s.columns[:2]):
            x = 0.6 + i * 6.23
            els.append(El("rect", (x, y, 5.9, bottom - y), fill=tint if i == 0 else theme["surface"],
                          edge=edge if i == 0 else theme["line"], radius=0.14))
            els.append(El("text", (x + 0.35, y + 0.3, 5.2, 0.5), [head], size=20, weight=600, color=deep if i == 0 else ink))
            els.append(El("bullets", (x + 0.35, y + 0.95, 5.2, bottom - y - 1.05), bs, size=17, color=ink,
                          marker=deep if i == 0 else muted, line=1.25))
    elif L == "quote":
        chrome()
        # Estimate the quote's height (Inter averages ~0.52 em per character) so the
        # accent bar and the lines below hug the text in both renderers.
        qh = text_lines(s.quote, 32, 10.6) * 32 / 72 * 1.3 + 0.1
        block = qh + (0.55 if s.attribution else 0) + (0.65 if lead else 0)
        y = max(1.3, (1.2 + 6.7 - block) / 2)
        els.append(El("rect", (0.95, y + 0.05, 0.1, qh - 0.1), fill=deep))
        els.append(El("text", (1.45, y, 10.6, qh), [f"\u201c{s.quote}\u201d"], size=32, weight=500, color=ink, line=1.3))
        y += qh + 0.15
        if s.attribution:
            els.append(El("text", (1.45, y, 10.6, 0.4), [s.attribution], size=16, color=muted))
            y += 0.55
        if lead:
            els.append(El("text", (1.45, y, 10.6, 0.6), [lead], size=16, color=deep, weight=500))
    elif L == "closing":
        stripes()
        els.append(El("text", (0.9, 1.1, 11.5, 1.2), [s.title], size=44, weight=700, color=ink, valign="bottom", line=1.05))
        els.append(El("bullets", (0.9, 2.65, 11.5, 3.3), s.bullets, size=22, color=ink, marker=deep, line=1.3))
        if lead:
            els.append(El("text", (0.9, 6.05, 11.5, 0.5), [lead], size=16, color=muted))
        els.append(El("text", (12.1, 6.7, 0.63, 0.3), [f"{s.number}"], size=9, color=muted, align="right"))
    return els


def layout_references(refs: list[Source], theme: dict, start: int) -> list[tuple[str, list[El]]]:
    pages = []
    st = list(theme["stages"].values())[-1]
    chunks = [refs[i:i + REFS_PER_SLIDE] for i in range(0, len(refs), REFS_PER_SLIDE)] or [[]]
    for k, chunk in enumerate(chunks):
        els = [El("rect", (0, 0, W, 0.09), fill=st["deep"]),
               El("text", (0.6, 0.38, 9.5, 0.3), ["Sources"], size=11.5, weight=600, color=st["deep"], upper=True, tracking=0.08),
               El("text", (0.6, 0.7, 12.1, 0.95), ["References" + (f" ({k + 1}/{len(chunks)})" if len(chunks) > 1 else "")],
                  size=30, weight=600, color=theme["ink"], valign="middle")]
        half = (len(chunk) + 1) // 2
        for i, col in enumerate((chunk[:half], chunk[half:])):
            items = [f"[{r.label}]({r.url})" + (" (practitioner)" if r.practitioner else "") for r in col]
            els.append(El("text", (0.6 + i * 6.23, 1.8, 5.9, 5.0), items, size=12.5, color=theme["ink"], line=1.25))
        els.append(El("text", (12.1, 6.98, 0.63, 0.32), [f"{start + k}"], size=9, color=theme["muted"], align="right", valign="bottom"))
        pages.append(("References", els))
    return pages


def collect_refs(slides: list[Slide]) -> list[Source]:
    seen, refs = set(), []
    for s in slides:
        for src in s.sources:
            if src.url not in seen:
                seen.add(src.url)
                refs.append(src)
    return refs


# ---------------------------------------------------------------- inline markdown

INLINE = re.compile(r"\*\*(.+?)\*\*|\*(.+?)\*|`(.+?)`|\[(.+?)\]\((.+?)\)")


def segments(s: str) -> list[tuple[str, str, str | None]]:
    """Split inline Markdown into (text, style, url) runs; style is '', 'b', 'i' or 'code'."""
    out, pos = [], 0
    for m in INLINE.finditer(s):
        if m.start() > pos:
            out.append((s[pos:m.start()], "", None))
        if m.group(1):
            out.append((m.group(1), "b", None))
        elif m.group(2):
            out.append((m.group(2), "i", None))
        elif m.group(3):
            out.append((m.group(3), "code", None))
        else:
            out.append((m.group(4), "", m.group(5)))
        pos = m.end()
    if pos < len(s):
        out.append((s[pos:], "", None))
    return out


def inline_html(s: str) -> str:
    parts = []
    for text, style, url in segments(s):
        t = html.escape(text)
        if style == "b":
            t = f"<strong>{t}</strong>"
        elif style == "i":
            t = f"<em>{t}</em>"
        elif style == "code":
            t = f"<code>{t}</code>"
        if url:
            t = f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{t}</a>'
        parts.append(t)
    return "".join(parts)


# ---------------------------------------------------------------- HTML renderer

def prefix_ids(svg: str, uid: str) -> str:
    ids = set(re.findall(r'\bid="([^"]+)"', svg))
    for i in ids:
        svg = svg.replace(f'id="{i}"', f'id="{uid}-{i}"').replace(f"url(#{i})", f"url(#{uid}-{i})") \
                 .replace(f'href="#{i}"', f'href="#{uid}-{i}"')
    svg = re.sub(r"<\?xml[^>]*\?>", "", svg)
    svg = re.sub(r"(<svg\b[^>]*?)\s(width|height)=\"[^\"]*\"", r"\1", svg, count=2)
    return svg.replace("<svg", '<svg width="100%" height="100%"', 1)


def html_el(e: El, theme: dict) -> str:
    x, y, w, h = (round(v * PX, 1) for v in e.box)
    pos = f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;"
    if e.kind == "rect":
        border = f"border:1.5px solid {e.edge};" if e.edge else ""
        return f'<div class="el" style="{pos}background:{e.fill};{border}border-radius:{e.radius * PX}px"></div>'
    if e.kind == "diagram":
        svg, _, _, uid = e.content
        return f'<div class="el dg" style="{pos}">{prefix_ids(svg, uid)}</div>'
    font = (f"font-size:{e.size * 96 / 72:.1f}px;font-weight:{e.weight};color:{e.color};text-align:{e.align};"
            f"line-height:{e.line};justify-content:{ {'top': 'flex-start', 'middle': 'center', 'bottom': 'flex-end'}[e.valign] };")
    if e.upper:
        font += f"text-transform:uppercase;letter-spacing:{e.tracking}em;"
    if e.kind == "bullets":
        items = "".join(f"<li>{inline_html(b)}</li>" for b in e.content)
        return (f'<div class="el tx" style="{pos}{font}"><ul style="--marker:{e.marker}">{items}</ul></div>')
    if e.kind == "links":
        links = " · ".join(f'<a href="{html.escape(u)}">{html.escape(t)}</a>' for t, u in e.content)
        return f'<div class="el tx" style="{pos}{font}"><p>Go deeper: {links}</p></div>'
    paras = "".join(f"<p>{inline_html(p)}</p>" for p in e.content)
    return f'<div class="el tx" style="{pos}{font}">{paras}</div>'


def font_face(theme: dict) -> str:
    out = []
    for name, weight in (("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700)):
        p = asset_dir("fonts") / f"Inter-{name}.ttf"
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode()
            out.append(f"@font-face{{font-family:'{theme['font']}';font-weight:{weight};font-style:normal;"
                       f"src:url(data:font/ttf;base64,{b64}) format('truetype');}}")
    return "".join(out)


def render_html(pages: list[tuple[Slide | None, str, list[El]]], theme: dict, deck: dict) -> str:
    vendor = asset_dir("vendor") / "reveal"
    css = (vendor / "reset.min.css").read_text(encoding="utf-8") + (vendor / "reveal.min.css").read_text(encoding="utf-8")
    js = (vendor / "reveal.min.js").read_text(encoding="utf-8") + "\n" + (vendor / "plugin" / "notes.min.js").read_text(encoding="utf-8")
    js = js.replace("</script", "<\\/script")
    theme_css = f"""
html,body{{background:{theme['surface']}}}
.reveal{{font-family:'{theme['font']}',{theme['font_fallback']};color:{theme['ink']}}}
.reveal .slides{{text-align:left}}
.reveal .slides>section{{height:720px;padding:0!important;}}
.frame{{position:absolute;left:0;top:0;width:1280px;height:720px;background:{theme['paper']};overflow:hidden}}
.el{{position:absolute;box-sizing:border-box}}
.tx{{display:flex;flex-direction:column}}
.tx p{{margin:0}}
.tx strong{{font-weight:700}}
.tx em{{font-style:italic}}
.tx ul{{margin:0;padding-left:1.1em}}
.tx li{{margin:0 0 .5em 0}}
.tx li::marker{{color:var(--marker);font-size:1.05em}}
.tx a{{color:inherit;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:2px}}
.tx code{{font-family:Consolas,'SFMono-Regular',monospace;font-size:.92em;background:{theme['surface']};padding:0 .2em;border-radius:3px}}
.dg svg{{display:block}}
"""
    secs = []
    for s, notes, els in pages:
        stage = s.stage if s else list(theme["stages"])[-1]
        body = "".join(html_el(e, theme) for e in els if e.target in ("both", "html"))
        aside = f'<aside class="notes">{html.escape(notes)}</aside>' if notes else ""
        title = html.escape(s.title if s else "References")
        secs.append(f'<section data-stage="{stage}" data-title="{title}"><div class="frame">{body}</div>{aside}</section>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(deck['title'])}</title>
<style>{css}{font_face(theme)}{theme_css}</style></head>
<body><div class="reveal"><div class="slides">
{chr(10).join(secs)}
</div></div>
<script>{js}</script>
<script>Reveal.initialize({{width:1280,height:720,margin:0.02,center:false,hash:true,transition:'fade',
transitionSpeed:'fast',controls:false,progress:true,plugins:[RevealNotes]}});</script>
</body></html>
"""


# ---------------------------------------------------------------- PowerPoint renderer

def render_pptx(pages: list[tuple[Slide | None, str, list[El]]], theme: dict, deck: dict, out: Path) -> None:
    from lxml import etree
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    from pptx.opc.package import Part
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Inches, Pt

    font = theme["font"]
    face = {400: font, 500: f"{font} Medium", 600: f"{font} SemiBold", 700: font}
    rgb = lambda h: RGBColor.from_string(h.lstrip("#").upper())
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    prs.core_properties.title = deck["title"]
    prs.core_properties.author = deck.get("presenter") or ""
    blank = prs.slide_layouts[6]

    def style_run(run, e: El, style: str, url: str | None):
        f = run.font
        f.size = Pt(e.size)
        f.name = "Consolas" if style == "code" else face.get(e.weight, font)
        f.bold = e.weight >= 700 or style == "b"
        f.italic = style == "i"
        f.color.rgb = rgb(e.color)
        if url:
            run.hyperlink.address = url

    def fill_paragraph(p, e: El, text: str):
        p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[e.align]
        p.line_spacing = e.line
        for t, style, url in segments(text):
            r = p.add_run()
            r.text = t.upper() if e.upper else t
            style_run(r, e, style, url)
            if e.tracking:
                r.font._element.set("spc", str(int(e.tracking * e.size * 100)))

    def text_frame(slide, e: El):
        tb = slide.shapes.add_textbox(*(Inches(v) for v in e.box))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}[e.valign]
        return tf

    def add_svg(slide, e: El):
        svg, png, _, _ = e.content
        pic = slide.shapes.add_picture(io.BytesIO(png), *(Inches(v) for v in e.box))
        pkg = slide.part.package
        part = Part(pkg.next_image_partname("svg"), "image/svg+xml", pkg, svg.encode("utf-8"))
        rid = slide.part.relate_to(part, RT.IMAGE)
        blip = pic._element.find(".//" + qn("a:blip"))
        ext_lst = blip.find(qn("a:extLst"))
        if ext_lst is None:
            ext_lst = etree.SubElement(blip, qn("a:extLst"))
        ext = etree.SubElement(ext_lst, qn("a:ext"))
        ext.set("uri", SVG_EXT_URI)
        sb = etree.SubElement(ext, f"{{{SVG_NS}}}svgBlip", nsmap={"asvg": SVG_NS})
        sb.set(qn("r:embed"), rid)

    for s, notes, els in pages:
        slide = prs.slides.add_slide(blank)
        for e in els:
            if e.target not in ("both", "pptx"):
                continue
            if e.kind == "rect":
                shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if e.radius else MSO_SHAPE.RECTANGLE,
                                               *(Inches(v) for v in e.box))
                if e.radius:
                    shape.adjustments[0] = min(0.5, e.radius / min(e.box[2], e.box[3]))
                shape.fill.solid()
                shape.fill.fore_color.rgb = rgb(e.fill)
                if e.edge:
                    shape.line.color.rgb = rgb(e.edge)
                    shape.line.width = Pt(1.1)
                else:
                    shape.line.fill.background()
                shape.shadow.inherit = False
            elif e.kind == "diagram":
                add_svg(slide, e)
            elif e.kind == "text":
                tf = text_frame(slide, e)
                for i, t in enumerate(e.content):
                    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    fill_paragraph(p, e, t)
                    if len(e.content) > 1:
                        p.space_after = Pt(e.size * 0.45)
            elif e.kind == "bullets":
                tf = text_frame(slide, e)
                for i, t in enumerate(e.content):
                    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    fill_paragraph(p, e, t)
                    p.space_after = Pt(e.size * 0.5)
                    ppr = p._p.get_or_add_pPr()
                    ppr.set("marL", str(int(Pt(e.size * 1.1))))
                    ppr.set("indent", str(-int(Pt(e.size * 1.1))))
                    clr = etree.SubElement(ppr, qn("a:buClr"))
                    etree.SubElement(clr, qn("a:srgbClr")).set("val", (e.marker or e.color).lstrip("#").upper())
                    etree.SubElement(ppr, qn("a:buFont")).set("typeface", "Arial")
                    etree.SubElement(ppr, qn("a:buChar")).set("char", "\u2022")
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))


# ---------------------------------------------------------------- notes

def notes_for(s: Slide, nodes: dict[str, str], deck: dict, plain_links: bool) -> str:
    parts = [s.notes] if s.notes else []
    ids = [n for n in s.meta.get("nodes", []) or [] if n in nodes]
    if ids:
        parts.append("Go deeper: " + "; ".join(f"{nodes[n]} (map/…/{n}.md)" for n in ids))
    if s.sources and plain_links:
        parts.append("Sources:\n" + "\n".join(f"- {x.label}: {x.url}" for x in s.sources))
    return "\n\n".join(parts)


def inter_installed() -> bool:
    dirs = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
            Path(os.environ.get("LOCALAPPDATA", "~")) / "Microsoft/Windows/Fonts",
            Path.home() / "Library/Fonts", Path("/Library/Fonts"), Path.home() / ".local/share/fonts",
            Path.home() / ".fonts", Path("/usr/share/fonts"), Path("/usr/local/share/fonts")]
    for d in dirs:
        try:
            if d.exists() and any(d.rglob("Inter*.[ot]tf")):
                return True
        except OSError:
            continue
    return False


# ---------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--deck", default="deck", help="deck folder, relative to the repo root (default deck)")
    ap.add_argument("--out", help="output directory (default <deck>/build)")
    ap.add_argument("--check", action="store_true", help="validate only; write nothing")
    args = ap.parse_args()

    global DECK, SECTION_DIAGRAM
    DECK = (ROOT / args.deck).resolve()
    if not (DECK / "deck.yaml").exists():
        print(f"ERROR: {DECK} has no deck.yaml")
        return 1
    args.out = args.out or str(DECK / "build")
    theme, deck = load_yaml(DECK / "theme.yaml"), load_yaml(DECK / "deck.yaml")
    deck.setdefault("site_base", "../")
    SECTION_DIAGRAM = deck.get("section_diagram", SECTION_DIAGRAM)
    nodes = load_nodes()
    slides = load_slides(theme)
    validate(slides, nodes, theme, deck)
    drafts = [s for s in slides if s.meta.get("status") == "draft"]
    if drafts:
        by_ch: dict[str, int] = {}
        for s in drafts:
            k = f"ch {s.meta['chapter']}" if s.meta.get("chapter") is not None else "other"
            by_ch[k] = by_ch.get(k, 0) + 1
        print(f"DRAFT: {len(drafts)} of {len(slides)} slides ({', '.join(f'{k}: {v}' for k, v in by_ch.items())})")
    for w in warnings:
        print(f"WARN: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        print(f"{len(errors)} error(s); deck not built.")
        return 1
    if args.check:
        print(f"OK: {len(slides)} slides valid.")
        return 0

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    dg = Diagrams(theme, out)
    total = len(slides)
    html_pages, pptx_pages = [], []
    for s in slides:
        els = layout_slide(s, theme, deck, dg, nodes, total)
        html_pages.append((s, notes_for(s, nodes, deck, False), els))
        pptx_pages.append((s, notes_for(s, nodes, deck, True), els))
    for title, els in layout_references(collect_refs(slides), theme, total + 1):
        html_pages.append((None, "", els))
        pptx_pages.append((None, "", els))

    (out / "deck.html").write_text(render_html(html_pages, theme, deck), encoding="utf-8")
    render_pptx(pptx_pages, theme, deck, out / "deck.pptx")
    print(f"Built {len(html_pages)} slides ({total} authored + references) -> "
          f"{(out / 'deck.html').as_posix()}, {(out / 'deck.pptx').as_posix()}")
    if not inter_installed():
        print("NOTE: the Inter font is not installed on this machine. The HTML deck embeds it, but PowerPoint "
              "will substitute another font. Install deck/fonts/*.ttf on any machine that presents the .pptx.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
