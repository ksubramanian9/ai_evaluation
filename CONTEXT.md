# AI Evaluation Map: Context

Glossary for this repo. Terms only; no implementation detail.

**Map**: The curriculum as a whole: seven branches of nodes, with prerequisite links between them.

**Branch**: One of seven themed groups of nodes (foundations, eval design, measurement methods, system-specific evals, testing in engineering, production, operating practice). Numbered 01 to 07 in suggested study order.

**Node**: One durable concept to learn, with why it matters, failure modes, a practice exercise, a mastery check and sources. Every node has a depth, a status and a bridge.

**Depth**: The target depth for this learner, not the node's difficulty. L1 awareness: can explain it and recognise when it applies. L2 working: can apply it to a real system. L3 expert: can design, critique and adapt it, and make the trade-offs. A prerequisite may have a higher depth than the node that needs it; the prerequisite only sets study order.

**Status**: Where the learner is with a node: not-started, learning, practiced, mastered. The Markdown frontmatter is the only source of truth. A node moves to practiced when its practice exercise is done and its result written down, and to mastered when its done bar is met.

**Learning objectives**: What the learner can do once a node reaches its target depth, written as observable abilities.

**Done bar**: A node's concrete evidence for moving status to practiced and to mastered.

**Owner node**: The one node responsible for a concept that several nodes touch. Other nodes point to it instead of repeating it.

**Bridge**: The gap a node helps close for this learner: stats (ML/statistics), testing (test engineering), or none.

**Prerequisite**: A node that should be understood before another. Prerequisites form an acyclic graph and may cross branches.

**Candidate**: A topic that might become a node but is not part of the map yet.

**Landscape entry**: A volatile fact (tool, benchmark, model, standard) kept outside the nodes, each with an as-of date. Stale when its as-of date is older than the staleness threshold.

**Research notes**: Sourced findings per branch from which a node was written.

**Capstone**: The end-to-end project (RAG app, then tool-using agent) that exercises the map.

**Site**: The generated, read-only web presentation of all of the above.

**Lifecycle**: The single loop that evaluation and testing share: design, measure, gate, monitor, feed back. Each step is a lifecycle stage.

**Deck**: A teaching presentation of about 40 to 50 slides for engineers and PMs who are new to AI evaluation, organised by lifecycle stage. Its content is written for that audience, not copied from nodes, and it is delivered as both a PowerPoint file and HTML slides.

**Deck section**: One of seven parts of the deck: an opening section (why evaluating AI is different), one section per lifecycle stage, and a closing section (running evaluation as a practice). Not the same as a branch; a deck section may draw on several branches.

**Slide**: One screen of the deck. Every slide has exactly one layout, and may carry a diagram, speaker notes and sources.

**Layout**: One of eight fixed slide shapes: title, section, bullets, diagram, diagram-bullets, two-column, quote, closing. A slide that fits none of them is redesigned, not given a new layout.

**Diagram**: A vector figure drawn for the deck, coloured from the deck's theme.

**Stage colour**: The colour of one deck section, used consistently on that section's slides and in diagrams. Each has a pastel tint for fills and a deep shade of the same hue for text, outlines and accents, since pastel alone is too faint to read.

**Quiz**: A self-test web page, separate from the site and the deck, that asks questions from the question bank. Feedback and an explanation follow every answer. Progress is kept only in the learner's browser.

**Question bank**: All quiz questions, held as one JSON file per branch. Every node has at least three questions. It tests durable concepts only, never landscape entries.

**Question**: One quiz item, tied to exactly one node, with a level (L1, L2 or L3, the same scale as depth) and a format: single (one correct option), scenario (a short situation, then one correct option) or multi (select all that apply).
