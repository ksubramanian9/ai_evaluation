# Diagrams go into the PowerPoint deck as native SVG with a PNG fallback

The deck is built as both a PowerPoint file and HTML slides from one set of SVG diagrams. python-pptx cannot insert SVG directly, so the build renders a PNG of each diagram, inserts that as the picture, and attaches the original SVG through PowerPoint's own SVG extension (`asvg:svgBlip`). This is the structure PowerPoint itself writes when a user inserts an SVG. Microsoft 365 shows the sharp, ungroupable vector version, and older viewers and Google Slides show the PNG.

We rejected PNG-only, which is simpler but blurry when projected or zoomed and cannot be edited. We also rejected drawing diagrams as native PowerPoint shapes, which would have meant a second diagram source and would have lost SVG as the single source of truth. The cost is a small amount of raw OOXML in the build script, and a dependency on `resvg_py` for rasterising (chosen because it needs no native Cairo install on Windows).

## Consequences

- Diagrams must render the same in three engines (browsers, resvg, PowerPoint's SVG renderer). They therefore stick to plain SVG: no CSS classes, no filters, no `foreignObject`, and colours as literal values substituted from theme tokens at build time.
- If the fallback ever looks wrong, the PNG is what non-365 viewers see, so check both.
