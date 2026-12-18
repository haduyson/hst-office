# Phase 05 (T2): ribbon content parity (commands, new tabs, launchers, labels, Paste, icons)

**Streams:** S5 (ribbon content) and S7 (icons). **Depends on:** nothing for the start. The `.ui` content freeze on
D3 18:00 feeds phase 06. **Agent wall-clock:** S5 22–31 h, S7 6–10 h plus 3 owner sign-offs.
**Builds:** 8–10 local builds (`.ui`, `.po` and small C++), plus CI cycles C2 and C3.

The execution detail stays in the ribbon parity plan. This file lists only what is different for the one-week schedule.

| Item | Execution detail | Agent h | Local builds | Change for this week |
|---|---|---:|---:|---|
| Baseline and scorecard | [phase 00](../261106-0251-ribbon-office-parity/phase-00-baseline-and-scorecard-harness.md) | 3–4 | 0 | Measure on the existing 5e49d28 build in the shared tree; no new tree (disk) |
| Parity spec JSON | [phase 01](../261106-0251-ribbon-office-parity/phase-01-parity-spec-data.md) | 2–3 | 0 | Re-run the inventory against beta.5 first (the inventory predates beta.5) |
| Writer commands, Trợ giúp tab, Đầu trang & Chân trang contextual tab | [phase 07](../261106-0251-ribbon-office-parity/phase-07-writer-command-parity.md) | 6–8 | 3 | The patch is appended once by S0; fixes after commit are new small patches |
| Sheets commands, Trợ giúp, pivot contextual tabs | [phase 08](../261106-0251-ribbon-office-parity/phase-08-sheets-command-parity.md) | 4–6 | 2 | Includes the Sheets Kiểu group at 1366 px (backlog) |
| Slides commands, Trợ giúp, Phát lại contextual tab | [phase 09](../261106-0251-ribbon-office-parity/phase-09-slides-command-parity.md) (without the galleries) | 3–5 | 2 | The effect galleries are T3 (phase 06 here) |
| Launchers ↘ | [phase 05](../261106-0251-ribbon-office-parity/phase-05-dialog-launchers-and-group-keytips.md) | 3–4 | 1 | **Decoupled from the engine:** the launcher is a toolbutton in the existing group `GtkGrid` caption row; no Clipboard launcher (owner) |
| Format Painter and Clear Formatting labels | new | 1 | with Writer | Labels shown at full width; see the fit rule below |
| Large Paste 32 px in all three apps | [phase 06](../261106-0251-ribbon-office-parity/phase-06-large-paste-and-styles-gallery.md) (Paste part) | 1 | with each app | `icon-size 5` in the content patches, not through the generator |
| Icons for new commands, launcher glyph | [phase 10](../261106-0251-ribbon-office-parity/phase-10-icons-for-new-commands.md) | 6–10 | 0 (icon zips) | Aliases first, then 3 batches by app, each signed off by the owner on a contact sheet |

## Decisions made for the week
1. **Series stays append-only and committed patches stay byte-identical.** The ribbon plan put the content patches *before*
   the generated scale patch. With append-only, each content patch is appended once, when it is complete. A later fix
   to a committed content patch is a new small patch appended after it.
2. **Launchers do not wait for the collapse engine.** They sit in the caption row of today's group grid. The phase 06
   generator must keep them when it wraps groups. A unit fixture with a launcher pins that.
3. **The Format Painter and Clear Formatting fit rule.** The owner wants labels "when there is room". Without the engine, the
   labels show at every width. If `check-ribbon-home-fit.py` then fails at 1366 px (Kiểu must stay visible, decision 16),
   the label is dropped below a width threshold by the T3 ladder (state M). If T3 is cut, the threshold falls back to a
   single "drop labels first" step in the existing fold (S6 owns that file, about 2 h and 1 local build).
4. **KeyTips for launchers need no C++.** A launcher is a ToolBox item, so `HstRibbonKeyTips.cxx` already walks it. Only
   the letters change (`HstKeyTipTable.hxx`, owned by S5). Group-caption KeyTips for collapsed groups are T3.

## Files owned by S5 (S7 in brackets)
- New appended patches `hst-ribbon-parity-writer.patch`, `-calc.patch`, `-impress.patch`: the three `notebookbar.ui` files,
  `translations/source/vi/{sw,sc,sd}/messages.po`, `*Commands.xcu` labels, `include/vcl/EnumContext.hxx`,
  `vcl/source/window/EnumContext.cxx`, the Writer header/footer context report in `sw/source/uibase/shells/*`, and the
  Sheets `FormatCellDialog` tab argument in `sc/source/ui/view/cellsh1.cxx` if it is needed.
- `sfx2/source/notebookbar/SfxNotebookBar.cxx` hunk for the new context. S6 does not touch this file.
- `sfx2/source/notebookbar/HstKeyTipTable.hxx`, `data/ribbon/office-parity.json`, `data/ribbon/launchers.json`,
  `l10n/vi-overrides.jsonl`, `l10n/access-keys-snapshot.json`, `scripts/ribbon/check-office-parity.py`,
  `tests/runtime/ribbon_scorecard.py`, `tests/runtime/ribbon-scorecard-widths.json`, and the matching unit tests.
- Tests: `check-ribbon-tabs.py`, `check-ribbon-contextual.py`, `check-ribbon-home-fit.py`, `check-ribbon-keytips.py`.
- [S7] `icon-themes-src/hst/**`, `icon-themes-src/hst/metadata/**`, `scripts/brand/build-hst-icon-theme.py`,
  `scripts/brand/audit-hst-icon-coverage.py`, `tests/brand/test-hst-icon-theme.py`. This includes the "blurry icons" item if
  it is appended to the backlog.
- **S7 also carries the T1 blurry-icon fix** (`plans/reports/debugger-261107-1044-blurry-icons.md`, backlog in the ribbon plan):
  - **P0** (2.5–3 h, 1–2 local builds, the macOS build of C1): a new appended patch makes the macOS guard at
    `vcl/source/image/ImplImage.cxx:67-77` treat `hst`/`hst_dark` as SVG themes. The fallback becomes
    `colibre_svg`/`colibre_dark_svg` instead of the PNG Colibre (`ImplImageTree.cxx:211-218` nearest-doubles PNGs). The
    `UserInstallation/cache` icon rasters are purged on a version change. Pick the purge location in a file no other
    stream owns ([UNVERIFIED] exact place).
  - **P1** (9–11 h): `build-hst-icon-theme.py:55-59` emits size-specific, pixel-snapped glyphs: hand-tuned 16 px for the
    78 Home/QAT families and auto-snap for 24/32 px. Add a runtime sharpness check that reads VCL's own icon cache.
  - **Order:** P1's snapping lands in the build script **before** the T2 glyph batches, so new icons are drawn snapped
    once and never redone.
  - **Verification:** the fringe-pixel share measured as in the report. Owner checks on Retina (R1) and reviews the 16 px
    sheet on D2.
- Within S5, the three apps go in series on the shared files (keytip table, snapshot): Writer, then Sheets, then Slides,
  one commit per app.

## Verification
- `check-office-parity.py`: every feasible `missing` row is `present`, and every `elsewhere` row is present on its Office
  tab. D1 ≥ 0.90.
- `check-ribbon-tabs.py`: every new `btnHst*` dispatches, and tab order and names are right.
- `check-ribbon-contextual.py`: the header/footer, pivot and media tabs appear and disappear correctly; height 164/164/203.
- `scripts/l10n/check-access-keys.py --strict` = 0, and no KeyTip prefix clash.
- `audit-hst-icon-coverage.py`: 0 Colibre fallbacks for new commands, light and dark, at scale 1 and 2.
- Scorecard D1, D2, D4 and D6 (the Paste part) measured on D3 and on RC1.
- Owner: 3 icon contact sheets (D2 17:00, D3 17:00, D4 17:00, about 15 min each) and one screenshot tour of the new tabs
  (D3 19:00).
- No Microsoft or LibreOffice name in any new label. Product-neutral words only, for example "Bảng tổng hợp" rather than a
  vendor's feature name.

## Risks
| Risk | L × I | Mitigation |
|---|---|---|
| Icon design throughput and owner rejections | H × M | Aliases first; any glyph the owner rejects ships as an alias, and the coverage audit still shows 0 fallbacks |
| Crowded tabs make 1366 px fail without the ladder | M × M | Fit rule above; the scorecard records the result, nothing is cut silently |
| Local build-tree contention with S1 and S6 | H × M | `.ui`-only changes rebuild in minutes (`make UIConfig_*`); S0 runs the slot calendar (plan.md) |
| Header & Footer context needs vcl+sfx2+sw changes | M × M | Commands stay available in Chèn even if the tab does not appear; runtime test |

## Rollback
Append a reverse patch per app. Icons are additive; removing a master falls back to an alias.
