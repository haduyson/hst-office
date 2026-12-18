# c10 — Modern icons, remaining Stage 1

Delivered [53 SVG masters](/tmp/codex-c10/hst-modern/glyphs/stage-1): all 52 remaining Stage-1 glyphs, including all 9 Extensions glyphs, plus the replacement `resetattributes` eraser. Overlay c10 onto c9; only that eraser overlaps. Together they cover all 87 Stage-1 masters. `showsolutions` was not drawn.

The [palette](/tmp/codex-c10/hst-modern/metadata/palette.json) preserves every c9 token and value exactly. Its only addition is `white`: light `#FFFFFF`, dark `#D0D5DB`. The eraser has one white body fill beneath its unchanged classic `currentColor` outline. Eleven new glyphs composed of open strokes remain ink-only, following the approved batch-1 treatment.

The [review sheet](/tmp/codex-c10/review-sheet.png) places the eraser first and retains the previous two-column layout, Vietnamese labels, classic/light/dark comparisons, and native 24/16 px samples. It measures 1680 × 2341 px and uses uniform thin borders.

[Validation](/tmp/codex-c10/validation.json) passed for all 87 combined masters: exact classic outlines, enclosed fills at least 2 units wide, no clipping or exterior fill, 261 conversions through the unmodified repository `hst_icon_snap.py`, and 1,044 in-memory renders. Source hashes remained unchanged. The installed builder has no modern-source or partial-build option, so validation used its snapper directly. No product package, aliases, exported sizes, or individual PNG icons were written.

The sole contrast exception is explicit: the owner's required white fill is 1:1 against white, mathematically incompatible with the general 3:1 fill rule. Its ink boundary exceeds 10:1; the dark white token and every original palette value meet 3:1. Validation records `PASS_WITH_OWNER_WHITE_EXCEPTION`, not an unconditional contrast pass.

The [batch manifest](/tmp/codex-c10/hst-modern/metadata/batch-2.json) lists the 53 delivered masters. Reproduce with `PYTHONDONTWRITEBYTECODE=1 python3 /tmp/codex-c10/tools/draw-batch.py`, then validate with `PYTHONDONTWRITEBYTECODE=1 python3 /tmp/codex-c10/tools/check-batch.py`.
