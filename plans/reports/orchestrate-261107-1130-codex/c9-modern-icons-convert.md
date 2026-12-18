Delivered all 35 batch-1 masters in [hst-modern/glyphs/stage-1](/tmp/codex-c9/hst-modern/glyphs/stage-1), named from the classic `families.json` mappings, with [palette.json](/tmp/codex-c9/hst-modern/metadata/palette.json) and [batch-1.json](/tmp/codex-c9/hst-modern/metadata/batch-1.json). The [review sheet](/tmp/codex-c9/review-sheet.png) retains c8’s 1680 × 1684 layout, command order, Vietnamese labels, backgrounds, and native 24/16 px samples, rendered from the converted masters.

Validation command:

```sh
python3 -B /tmp/codex-c9/tools/check-batch.py
```

Result: **PASS** for 35 masters, 10 palette tokens, 105 conversions through `/home/wt-s7-icons/scripts/brand/hst_icon_snap.py:snap_svg`, and 420 in-memory renders covering 16/24/32 px, light/dark, and 1×/2×. Checks confirm classic outline geometry, c8 fill geometry and colour-token assignments, allowed SVG structure, fill-before-outline order, palette membership, contrast, canvas bounds, and unchanged recorded source hashes. Minimum token/background contrast is 3.014:1. Detailed results are in [validation.json](/tmp/codex-c9/validation.json).

The installed `build-hst-icon-theme.py --help` exposes `--out`, `--tree`, and `--check`; its source hardcodes the classic theme and has no modern/partial input option. Its snapper was exercised directly through the checker above. Full modern-theme packaging was not validated; this delivery contains only batch 1. No aliases, request-name exports, icon PNGs, or source-tree modifications were made. The requested review sheet is the only PNG.

No glyph failed geometric conversion. Exact visual identity with c8 is incompatible with the supplied requirements: outlines now use `currentColor` and classic 1.65-unit pens; bold restores 2.4; selected-colour bars become closed 2.5-unit capsules retaining their `data-state` markers; superscript restores its classic position. Six low-contrast palette values changed: light gold/paper/metal/tint and dark paper/tint. Dark ink is now exactly `#DBE7F1`.

The following 20 glyphs cannot retain their c8 colour treatment under the currentColor-outline rule because c8 supplied no fill regions: `undo`, `redo`, `cut`, `grow`, `shrink`, `bold`, `italic`, `underline`, `strikeout`, `subscript`, `superscript`, `defaultbullet`, `defaultnumbering`, `incrementindent`, `decrementindent`, `alignleft`, `alignhorizontalcenter`, `alignright`, `alignblock`, and `spacepara15`. They are delivered as monochrome outlines; no new regions or motifs were invented. The other 15 retain their existing fills or selected-colour samples. `StylesPreview` remains the gallery-only review row and has no master.
