# Quiz

A static self-test for the AI Evaluation Map. No build step: the page reads `questions/*.json` with `fetch()`, so it must be served over http from the **repository root** (the "Learn more" links go to `../site/nodes/<node>.html`, so run `python tools/build_site.py` first).

```
python tools/build_site.py
python -m http.server 8000
# open http://localhost:8000/quiz/
```

## Files

| Path | Purpose |
|---|---|
| `index.html` | The page: setup, quiz and results screens |
| `assets/quiz.css` | Styles; theme tokens and branch colours mirror `site/assets/style.css` |
| `assets/quiz.js` | All behaviour: loading, filtering, scoring, history, theme toggle |
| `assets/icons.svg` | SVG sprite: theme, check and arrow icons, one icon per branch |
| `assets/favicon.svg` | Tab icon |
| `questions/manifest.json` | Ordered list of branches (id, title, blurb) the page loads, plus a `nodes` map of node id to title used for the "Learn more" link text. The validator fails if `nodes` is stale after a node is added, renamed or retitled |
| `questions/<branch>.json` | The questions for one map branch |

## Question file schema

```json
{
  "branch": "05-testing-in-engineering",
  "title": "Testing in engineering",
  "questions": [
    {
      "id": "red-teaming-1",
      "node": "red-teaming",
      "level": "L2",
      "type": "single",
      "question": "...?",
      "options": ["...", "...", "...", "..."],
      "answer": [2],
      "explanation": "..."
    }
  ]
}
```

| Field | Rule |
|---|---|
| `id` | `<node>-<n>`, unique across the bank |
| `node` | A node id from `map/`; it must belong to the same branch as the file |
| `level` | `L1` awareness, `L2` working, `L3` expert (same scale as node depth) |
| `type` | `single`: 4 options, 1 answer. `scenario`: as single, plus a `scenario` text of 2-4 sentences. `multi`: 4-6 options, 2 or more answers, the question says "Select all that apply" |
| `answer` | Always a list of zero-based option indexes |
| `explanation` | Why the answer is right and why the tempting wrong answer is not; shown after every answer |

A multi question is correct only when exactly the right set is selected.

## Rules for adding questions

- Test durable concepts (what, when, why, trade-offs, failure modes), never volatile facts such as which tool, benchmark or model is current. Those live in `landscape/`.
- Do not test claims a node marks UNVERIFIED.
- Every node needs at least three questions, at more than one level.
- Questions must stand alone: no "according to the node".
- Spread the correct answer across positions and keep it from being the longest option.
- Run `python tools/validate_quiz.py`; errors fail the run, warnings (format mix, answer-position bias) should be fixed too.

## Learner state

Stored in the browser's `localStorage` only: `theme` (shared with the site) and `aieval-quiz-history-v1` (per question: last result, right and wrong counts). "Reset progress" on the setup screen clears the history.
