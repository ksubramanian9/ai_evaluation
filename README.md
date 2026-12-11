# AI Evaluation and Testing: Meta-Learning Map

A personal curriculum, taxonomy, and decision guide for evaluating and testing AI systems. Core scope is LLM/GenAI applications (prompts, RAG, agents). Classical ML evaluation is a foundations branch. Vision, speech, and multimodal are extension nodes only.

Evaluation (statistical quality measurement) and testing (pass/fail engineering checks) are treated as one lifecycle: design, measure, gate, monitor, feed back.

## Layout

| Path | Purpose |
|---|---|
| `map/01…07-*/` | One Markdown file per node, seven branches |
| `map/*/_candidates.md` | Topics that might become nodes; not part of the map yet |
| `map/00-overview.md` | Generated Mermaid diagrams and tables |
| `landscape/` | Volatile items (tools, benchmarks, model names), each with `as-of:` date |
| `capstone/` | End-to-end project: RAG app, then tool-using agent |
| `progress.md` | Generated status table |
| `study-plan.md` | Generated week-by-week study plan (exercise hours + reading allowance by depth; skips mastered nodes) |
| `tools/build_site.py` | Builds the browsable website into `site/` (gitignored); assets in `tools/site/` |
| `tools/build_views.py` | Validates nodes, regenerates overview and progress, flags stale landscape entries |
| `deck/` | Teaching deck sources: one Markdown file per slide, SVG diagrams, theme (see [Deck](#deck)) |
| `tools/build_deck.py` | Builds the deck into `deck/build/` (gitignored) as `deck.html` and `deck.pptx`; `--deck` builds another deck folder |
| `evals-book-deck/` | Second deck, same format: chapter-by-chapter notes on Shankar and Husain's *Evals for AI Engineers* (see [Book deck](#book-deck)) |
| `quiz/` | Self-test quiz: static page plus one JSON question file per branch (see [Quiz](#quiz)) |
| `tools/validate_quiz.py` | Validates the question bank against the map |
| `tools/publish_pages.py` | Publishes `site/` and `quiz/` to a `gh-pages` branch for GitHub Pages (see [GitHub Pages](#github-pages)) |
| `tools/pages/` | Landing-page template used by `publish_pages.py` |
| `research/` | Sourced notes the nodes were written from |
| `docs/ai-evals-from-software-testing.md` | Primer for readers who know software testing: what carries over to AI evals, what changes, where the analogy breaks. Shown on the site as `primer.html` |
| `docs/practitioner-sources.md` | Curated list of practitioner sources cited by nodes |
| `docs/audits/` | Content audits of the map |
| `CONTEXT.md` | Domain glossary and project context |

## Node frontmatter

```yaml
id: slug            # matches filename
title: "..."
branch: 01-foundations
depth: L1           # target depth for you: L1 explain, L2 apply, L3 design and critique (not difficulty)
status: not-started # not-started | learning | practiced | mastered
bridge: stats       # stats = ML/statistics gap, testing = test-engineering gap, none
prerequisites: [other-node-id]
tags: [nondeterminism] # cross-cutting, from the vocabulary below
```

Tags come from a controlled vocabulary (0-3 per node; leave a node untagged when no tag fits, as with `multimodal-evals`): `nondeterminism`, `statistics`, `human-labels`, `llm-judge`, `rag`, `agents`, `safety`, `security`, `fairness`, `privacy`, `cost`. The validator rejects anything else.

Nodes are filled from sourced research (`research/`); fill remaining gaps as you study a node and update its `status`. Every node body uses the same layout:

```
# Title
One-line description
_Provenance banner_
**Shared concept:** / **Owns:** line (optional; names the owner node)
## Learning objectives    (2-4 abilities matched to depth, then a **Done bar.** for practiced and mastered)
## Why it matters          (bullets, each claim with an inline link)
## Common failure modes    (bullets)
## Practice exercise (N h) (prose or numbered steps, realistic estimate)
## Mastery check           (numbered questions)
## Sources                 (clickable links; prefix "practitioner:" for practitioner sources)
```

`build_views.py` fails on a mismatched id, bad depth/bridge/tag, or a missing required heading.

## Landscape format

One entry per line in `landscape/<branch>.md`:

```
- <item> (type: tool|benchmark|model|standard|regulation|docs) as-of: YYYY-MM-DD | <url>
```

Use `URL not recorded` when no URL is known. Entries missing a type or URL produce `WARN:` lines (non-fatal); entries older than `--stale-days` produce `STALE:` lines.

## Deck

A 48-slide teaching deck for engineers and PMs new to AI evaluation, organised by lifecycle stage. Its text is written for that audience rather than copied from nodes ([ADR 0002](docs/adr/0002-deck-slides-handwritten-not-generated-from-nodes.md)).

```
deck/
  deck.yaml                  title, subtitle, presenter, date
  theme.yaml                 font, colours; one pastel tint + deep shade per section
  sections/<n>-<stage>/      one Markdown file per slide, ordered by filename
  diagrams/*.svg             diagrams; colours are {{tokens}} from theme.yaml, never hex
  fonts/  vendor/reveal/     Inter (OFL) and reveal.js, inlined into the HTML
```

A slide file has frontmatter (`layout`, `title`, optional `diagram`, `nodes`, `highlight`, `claims: false`), a body (optional lead line, `- ` bullets, `### ` columns for two-column, `> ` quote with a `-- ` attribution), then `## Notes` (speaker notes) and `## Sources` (`- [label](url)`, prefix `practitioner:` where needed). Layouts are fixed: `title`, `section`, `bullets` (≤5), `diagram`, `diagram-bullets` (≤4), `two-column` (≤4 each), `quote`, `closing`. The full format is in the docstring of `tools/build_deck.py`.

The build fails on an unknown layout, too many bullets, a missing diagram, an unknown node id, or a hard-coded colour in an SVG. It warns on slides without sources and on text likely to overflow. The `.pptx` embeds each diagram as native SVG with a PNG fallback ([ADR 0001](docs/adr/0001-svg-diagrams-native-in-pptx-with-png-fallback.md)). PowerPoint can't embed fonts, so install `deck/fonts/*.ttf` on any machine that presents the `.pptx`; the HTML deck embeds them.

Present the HTML deck in a browser: `S` opens speaker notes, `F` goes full screen, and adding `?print-pdf` to the URL then printing gives a PDF.

## Book deck

`evals-book-deck/` is a second deck in the same format, following the four parts of Shreya Shankar and Hamel Husain's *Evals for AI Engineers* (O'Reilly). Each part is a section (`1-foundations`, `2-analyze`, `3-measure`, `4-improve`), and `ami-loop.svg` (analyze, measure, improve) replaces the lifecycle diagram on section slides. Fonts and reveal.js come from `deck/`.

Two optional frontmatter fields track reading progress:

- `chapter: 5` puts the chapter in the slide's kicker (titles are listed under `chapters` in `evals-book-deck/deck.yaml`).
- `status: draft` adds "Draft" to the kicker. Every build prints how many draft slides each chapter still has.

The skeleton slides are drafts written before reading, from the authors' papers and FAQ. Each one ends its notes with a "Reading prompt" saying what to check in that chapter. Once you've read the chapter, confirm or rewrite the slide, cite the chapter page (`https://www.oreilly.com/library/view/evals-for-ai/9798341660717/chNN.html`), and change its status to `final`.

```
python tools/build_deck.py --deck evals-book-deck          # build evals-book-deck/build/deck.html and deck.pptx
python tools/build_deck.py --deck evals-book-deck --check  # validate only
```

## Quiz

`quiz/index.html` is a self-test with about three questions per node, tagged L1/L2/L3, in three formats (single, scenario, multi). It has a light/dark toggle that shares the site's theme setting, shows an explanation and a "Learn more" link after every answer, and remembers which questions you missed in this browser. Question files and the schema are documented in [quiz/README.md](quiz/README.md).

The page loads its questions with `fetch()`, so serve the repository root over http (the "Learn more" links point at `../site/`, so build the site first):

```
python tools/build_site.py
python -m http.server 8000      # then open http://localhost:8000/quiz/
python tools/validate_quiz.py   # check the question bank
```

## GitHub Pages

`tools/publish_pages.py` builds a `gh-pages` branch whose root holds `site/`, `quiz/`, a landing page and `.nojekyll`, side by side so the links between the site and the quiz resolve. It snapshots the committed state of `main` (rebuild the site with `tools/build_site.py` and commit first if the map or quiz changed), adds one commit to the branch or does nothing when nothing changed, and never touches your working tree. Push with `git push origin gh-pages` or `--push`, then in the repository's Settings, Pages, choose "Deploy from a branch", `gh-pages`, `/ (root)`. The site is then at `<pages-url>/`, the quiz at `<pages-url>/quiz/`.

`pages.yml` also deploys `site/` alone on every push to `main`; with a branch source selected it is redundant and its deploy step may fail, so disable it.

## Rules

- Durable concepts go in nodes. Volatile items go in `landscape/` with `as-of: YYYY-MM-DD`.
- Every factual claim links to a source: primary sources first, plus a short list of trusted practitioner sources (see [docs/practitioner-sources.md](docs/practitioner-sources.md)); practitioner sources are tagged as such and never stand alone as evidence.
- Keep each branch to about 10–15 nodes; overflow goes in `_candidates.md`.

## Commands

```
pip install -r requirements.txt
python tools/build_site.py               # build site/, open site/index.html (works from file://)
python tools/build_views.py              # regenerate views, validate, list stale landscape entries
python tools/build_views.py --stale-days 60
python tools/build_views.py --hours-per-week 8   # regenerate study-plan.md at a different weekly budget (default 6)
python tools/build_deck.py               # build deck/build/deck.html and deck.pptx
python tools/build_deck.py --check       # validate the deck sources only
python tools/validate_quiz.py            # validate the quiz question bank
python tools/publish_pages.py            # snapshot main's site/ and quiz/ onto gh-pages (add --push, --dry-run)
```

CI (`.github/workflows/validate.yml`) runs all three builds on every push and pull request and attaches the built deck as a workflow artifact; `pages.yml` publishes the site from `main`, with the deck at `<site>/deck/deck.html`.
