Batch 1 artwork for **Hiện đại (nhiều màu)** is in [/tmp/codex-c8](/tmp/codex-c8). The 36 requested command rows resolve to **35 available classic glyphs**, delivered as **70 SVGs and 420 transparent PNGs**. Styles is the source exception described below.

- [Review sheet](/tmp/codex-c8/review-sheet.png): Vietnamese labels; classic, colourful light and colourful dark, each at native 24 px and 16 px. The layout uses quiet full outlines without coloured bars or one-sided borders.
- SVGs: [light](/tmp/codex-c8/svg/light) and [dark](/tmp/codex-c8/svg/dark), using the exact classic master filenames and `0 0 24 24` viewBoxes.
- [PNG exports](/tmp/codex-c8/png): `{light,dark}/{16,24,32}px/{1,2}x/<classic-name>.png`.
- [Palette](/tmp/codex-c8/palette.json): ten named tokens with light/dark values. Each SVG identifies its resolved token assignments.
- [Command mapping](/tmp/codex-c8/mapping.csv): source paths, command URLs, Vietnamese names and shape-fidelity notes.

The original HST contours are retained, including the eraser, angular square bucket, paintbrush, font plus/minus signs and feature-search menu lines. Flat colour fills stay inside existing contours. Strokes are uniformly 2 px. Superscript alone moves down 0.5 px because its original top curve clips after widening the stroke; its shape and relative arrangement are unchanged. No gradients or vendor artwork are used. HST geometry remains credited to HASON TECH under the included CC BY 4.0 licence.

[Validation passed](/tmp/codex-c8/verification/acceptance.json): all PNGs match their SVGs, light/dark geometry and alpha agree, palette and dimensions match, source files remain unchanged, and enlarged bounds checks find no clipping or exterior fills above the documented antialias threshold. The review sheet and enlarged 16/32 px samples were visually inspected. Rebuild with `/usr/bin/python3 /tmp/codex-c8/tools/build-modern-icons.py`; validate with `/usr/bin/python3 /tmp/codex-c8/tools/validate-artwork.py`. This delivery contains artwork only; no product integration was performed.

Unresolved: **Kiểu văn bản / `.uno:StylesPreview` has no classic glyph in the supplied sources.** The [inventory](/home/wt-s7-icons/docs/design/ribbon-look/icon-inventory.csv:312) identifies it as a controller, and the [proposal](/home/wt-s7-icons/docs/design/ribbon-look/PROPOSAL.md:84) excludes that gallery from standalone glyphs. Its mapping and review-sheet row explicitly show this exception. A matching approved classic glyph is needed before a standalone Styles icon can satisfy the same-shape rule.
