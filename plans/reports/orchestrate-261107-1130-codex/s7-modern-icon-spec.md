# Delivery spec for the hst_modern colourful icon batches (from S7, 2026-11-07)
1. LAYOUT. One master per glyph, named exactly as the classic master (the families.json "glyph" field, not the request names):
   - icon-themes-src/hst-modern/glyphs/stage-1/<glyph>.svg (Home and quick access: 78 glyphs plus 9 Extensions-tab glyphs; showsolutions stays the HASON TECH mark and is not drawn)
   - icon-themes-src/hst-modern/glyphs/stage-2/<glyph>.svg (362 glyphs)
   - icon-themes-src/hst-modern/glyphs/integration/<glyph>.svg (the 4 command_glyphs in metadata/integration-map.json; chevron and notebookbar-menu stay classic)
   - optional hand-tuned 16 px versions in stage-1-16/<glyph>.svg (viewBox 0 0 16 16, whole-pixel pens, 1 px lines centred on .5)
   - metadata/palette.json, plus metadata/batch-<N>.json = {"batch": N, "glyphs": [...]}
   The build generates aliases, links.txt, request names and sizes. Never write those, and never write PNGs.
2. SVG FORMAT (the build rejects anything else):
   - `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">`; the first line after the XML declaration is `<!-- SPDX-License-Identifier: CC-BY-4.0; Copyright 2026 HASON TECH -->`, then `<title>HST <glyph></title><desc>concept</desc>`.
   - The same 24-unit grid and the same silhouette coordinates as the classic master: copy its geometry, then add colour.
   - Allowed elements: path, rect, circle, ellipse, g. Transforms on g only.
   - Presentation attributes inline only: fill, stroke, stroke-width, stroke-linecap="round", stroke-linejoin="round", fill-opacity, stroke-opacity, opacity.
   - Forbidden: gradients, filters, masks, clipPath, pattern, text, use/defs, style/class/CSS, images, butt or square caps, miter or bevel joins.
   - Outline pen 1.65 units, which snaps to 1/2/3 px at 16/24/32 px. Heavier accents keep their ratio.
   - Colour areas are closed fills (stroke="none"), one element per colour region, drawn BEFORE the outline that sits on top, and at least 2 units wide.
3. INK. The outline ink is currentColor (#294159 in light, #DBE7F1 in dark).
4. COLOUR TOKENS. palette.json = {"<token>": {"light": "#RRGGBB", "dark": "#RRGGBB"}}. The SVGs use the LIGHT hex only. Any hex not in palette.json fails the build. Contrast must be at least 3:1: dark values against #1C2B3B, light values against #FFFFFF.
5. COVERAGE. The product theme is packaged only when every glyph exists. --partial builds are for review sheets only.
