# Phase 06: Large Paste button, and Styles galleries like Word's

**Effort:** 10–15 days. Optional hover live preview: +6–10 days, multi-week, high risk. · **Stream:** A · **Depends on:** 02, 03 (gallery states `G<n>`/`C`), 04 (paint)

## Context
- Paste is already a `GtkMenuToolButton` (`btnHomePaste` in `bxHomePaste`, Writer `notebookbar.ui`)
  with `icon-size 3` (24 px) and `both`. The 32 px path exists (`icon-size 5` → `Size32`,
  `SidebarToolBox.cxx:318-325`), and HST icons ship `cmd/32/*.svg` (INTEGRATION.md).
- `hst-style-gallery.patch` already makes Writer's `StylesPreviewWindow` show one row of 100×52
  previews with page buttons. The previews are rendered in each style's font and colours
  (`svx/source/tbxctrls/StylesPreviewWindow.cxx`, `StylePreviewCache`).
- Word's gallery has rendered thumbnails, column count shrinking with width, a "More" button that
  drops down a multi-row grid with Create Style, Clear Formatting and Apply Styles, and live preview
  in the document while hovering.
- Sheets has no gallery today (Excel: Cell Styles). Slides has none (PowerPoint: Shape Quick
  Styles). Both are command-parity items for phases 08 and 09; they reuse this control where possible.

## Files
- `.ui` hints for Paste, through `data/ribbon/scaling-ladders.json` and the generator: `icon-size 5`
  and `hst-keep-large` on `bxHomePaste` in all three apps. It stays large in `L/M/S`, as in Office.
- Edit `svx/source/tbxctrls/StylesPreviewWindow.cxx`, `svx/source/inc/StylesPreviewWindow.hxx` and
  `svx/uiconfig/ui/stylespreview.ui`. This is a new patch `hst-style-gallery-office.patch` after
  `hst-style-gallery.patch`; the same files, in sequence, not in parallel.
  - Implement `IRibbonScalable`: `G6/G4/G3` set the visible column count; `C` is handled by the
    group button with the caption "Kiểu".
  - Replace the page buttons with Word's ▲ ▼ and "More" (▾). "More" opens a popup grid of all
    shown styles plus the menu items Tạo Kiểu (`.uno:StyleNewByExample`), Xóa Định dạng
    (`.uno:ResetAttributes`) and Áp dụng Kiểu… (`.uno:DesignerDialog`). The Vietnamese labels are
    UNVERIFIED and are checked in phase 07.
  - Keyboard: arrows inside the gallery, Enter applies, and the gallery item gets accessible role
    and name.
- Optional, behind a gate, **hover live preview** (Writer):
  - Add `sw/source/uibase/uiview/view*.cxx` `SwView::PreviewParaStyle(const OUString&)` and
    `EndStylePreview()`. They apply the style in a single undo group with redlining suspended and
    the view locked, keep `IsModified`, and revert on leave or Esc. They are triggered from the
    gallery after a 300 ms hover.
  - The new interface in `svx` is a dispatch `.uno:StylePreview?Style:string=...&End:bool=...` in
    `sw/sdi`. Adding it regenerates the slot headers of `sw` only, not `sfx`.
- Edit `tests/runtime/check-style-gallery.py`. Extend it: column counts per width, "More" popup
  contents, keyboard apply, and, if hover live preview is built, that the document is unmodified
  and the undo stack is unchanged after a hover.

## Validation
- At 1485 px the Writer Home gallery shows at least 4 styles. At 1366 it shows a collapsed or
  narrowed state per the ladder. At 1024 it is the "Kiểu" button, which opens the full gallery.
- The Paste icon renders at 32 logical px (64 device px at scale 2), checked by the pixel probe in
  the scorecard.
- With hover preview: no autosave or modified flag after hover-only; works with track changes on;
  no crash when hovering while the document is read-only.

## Risks
- **High (hover preview only):** document-state corruption through undo or redlining, interaction
  with collaborative or locked documents, and performance on large documents. Mitigation: a gate
  decision after a 2-day spike; ship without hover preview if the spike fails (open question Q8).
- **Medium:** the gallery's thumbnail cache cost when column counts change. Mitigation: keep
  `StylePreviewCache` keyed by style; changing columns only reflows.

## Rollback
- Remove `hst-style-gallery-office.patch`. The beta.5 gallery returns. The Paste hint is one entry
  in the ladder data.
