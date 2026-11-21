# Deck slides are written by hand, not generated from nodes

The deck's slide text is written for its audience (engineers and PMs new to AI evaluation) in its own Markdown files under `deck/`. It is not extracted from the node files in `map/`. Nodes are study notes for one learner: dense, heavily hedged and full of exercises. Turning them into slides automatically produces walls of bullets, and the deck is organised by lifecycle stage rather than by branch, so node boundaries do not line up with slides.

We accepted that slides can drift from the nodes. To limit this, each slide lists the nodes it draws on (`nodes:` in its frontmatter, validated against real node ids), and each factual claim carries its own source, as nodes do. When a node's facts change, search `deck/sections` for its id.

We considered a mixed approach (generated map and overview slides, handwritten narrative) and kept it as a possible addition, not a default.
