# Picture and table style galleries (G20): implementation report

Branch `feat/picture-table-styles` (worktree `/home/wt-pic-table-styles`), pushed, not merged. Plan:
`/home/office/plans/261114-1150-picture-table-styles/plan.md`.

## Outcome

Writer, Sheets and Slides each show two one-row galleries:

- "Định dạng ảnh" has the "Kiểu dáng ảnh" gallery, first in the "Tô và viền" group.
- "Thiết kế bảng" has the "Kiểu dáng bảng" gallery: in Writer's "Kiểu dáng bảng" group, in Sheets' "Bảng" group and in
  Slides' "Kiểu dáng bảng" group (`gdTableLayout`).

Each gallery holds 8 HST styles. One click applies a style as a single undo action. The galleries show at least 3 tiles
with ◂ ▸ ▾, and the scale ladder's `hst-gallery-state` 0/1/2 gives 6/4/3 tiles. Styles use native properties only, so
they survive .docx/.xlsx/.pptx.

| Picture styles | Writer (frame) | Sheets/Slides (shape) |
|---|---|---|
| Không kiểu dáng, Viền mảnh, Viền xanh, Viền trắng có bóng, Bóng mềm, Khung tối, Viền mảnh + bóng đổ, Viền xanh có bóng | 4 borders + ShadowFormat/ShadowTransparence (hard shadow) | LineStyle/LineColor (plain RGB)/LineWidth + Shadow, ShadowBlur, ShadowTransparence |

| Table styles | Writer | Slides | Sheets |
|---|---|---|---|
| Xanh HST, Lưới nhạt, Xanh lá, Cam, Xanh ngọc, Tím, Than chì, Tối giản | table style (autoformat) in TableStyles + TableTemplateName | table design ("table"/"cell" families), set like the Table Design pane (undo, conflicting direct cell attributes cleared) | custom ScTableStyle registered in every document, the table's TableStyleName |

Existing options are kept. In Sheets, "Hàng tiêu đề" and "Hàng xen kẽ" stay as they were. In Slides, UseFirstRowStyle
and UseBandingRowStyle stay as they were.

Two requested effects are not offered:

- Rounded corners and reflection: LibreOffice pictures have no native property for either.
- Live preview on hover: applying and then undoing on hover would wipe the redo stack and mark the document modified.
  The coordinator accepted this.

## Evidence

**Linux** (final build q261114-180415-3052 at 6b337c62):

- `tests/runtime/check-style-galleries.py`: 82/82 checks pass. Every style was applied in every app and its properties
  checked, each apply is one undo action, and the docx/xlsx/pptx outputs were saved, inspected as XML (a:ln with
  srgbClr 0072BB, outerShdw, tableStyle "HST Blue" with dxfs, tableStyleInfo) and reopened. A picture reopened from the
  .docx comes back as a picture shape and still takes a style with one undo action.
- `check-style-galleries-screen.py`: 18/18 checks pass in light mode and 18/18 in dark mode (gtk3, vi). The checks
  cover: the tab opens, the gallery shows one row of 6 tiles named in Vietnamese, and a real click on "Viền xanh" or
  "Xanh HST" applies the style. In the first dark run, the Slides picture tab missed its click once; the rerun passed.

**Windows** (HST4 own session, final build 8e591476):

- `check-windows-style-galleries.py`: 12/12 checks pass in Writer, Sheets and Slides in one office. The checks cover:
  the contextual tab opens and shows the gallery, and the style is applied. HST5 console gave the same result before it
  went offline.

Shots are in `/home/office/plans/reports/picture-table-styles-shots/`; all screens of the final Linux run are in
`/data/hst-agents/feat-picture-table-styles/screen-final/`. They show the Linux ribbon in light and dark mode,
a styled Writer table, the Windows galleries in Sheets and Slides and the Slides table styled HST blue, and the reference
suite's Picture Format ribbon (captured on HST4 earlier today) for orientation.

**Static checks:**

- fresh-apply ends with 0.
- gla11y: 0 fatal.
- Ribbon layout check: 0 broken rules.
- Unit suite: 2077 tests OK, plus 7 new ones in `tests/unit/test_picture_table_style_galleries.py`.

## Bugs found and fixed on the way

1. Windows crashed at document start. The VCL builder folds the GtkScrolledWindow into the icon view, so
   weld_scrolled_window returned null. The width now goes on the icon view itself.
2. Windows crashed when a document closed. The ladder sends `hst-gallery-state` while the toolbox disposes its items.
   The gallery now ignores it once disposed.
3. Picture styles left no undo action in Sheets and Slides, because UNO shape properties do not record undo. The code
   now records SdrUndoAttrObj first.
4. Slides tables do not report the TableShape service. The design is now set on the SdrTableObj, as the Table Design
   pane does.
5. The pptx export wrote the theme colour accent1. The line colour is now set as a plain RGB LineComplexColor.
6. In Writer, the text touched the cell borders, because the cell style carried 0 padding. The style now keeps
   Writer's 0.10 cm.

## Files

The changes go into these patches, appended to `patches/libreoffice/series` in order:

- `hst-picture-table-style-galleries.patch` (svxcore, sc, officecfg)
- `hst-picture-table-style-galleries-strings.patch` (vi po)
- `hst-picture-table-style-galleries-ui.patch` (six notebookbar grids plus `.suppr`; the ribbon agent checked this XML)

Other files: `scripts/patches/ribbon_layout_rules.py`, where the two gallery commands count as controls. New tests:

- `tests/unit/test_picture_table_style_galleries.py`
- `tests/runtime/check-style-galleries.py`, with `style_galleries_uno.py`
- `tests/runtime/check-style-galleries-screen.py`, with `style_galleries_screen_uno.py`
- `tests/runtime/check-windows-style-galleries.py`, with `windows_ribbon_tab_click.py`

## Notes for the integrator

- On a Windows capture (HST4, PrintWindow), the Writer table did not yet show its new fill, while UNO reported
  A1 = 0072BB. On Linux the same step shows the HST blue header. This looks like the capture ran before the repaint;
  it is worth one look on a console session.
- HST4 and HST5 became unreachable at the end. Old admin images under D:\hst-test\ptsg\ (install-19f0da24,
  install-52c99c6d, install-batch5 and their msi folders) still need removing; only install-8e591476 is needed.

- The UI patch must stay after every `hst-ribbon-adaptive-*` patch. Re-check fresh-apply on top of feat/ribbon-adaptive
  when merging; their current patches touch no .ui file.
- The `.suppr` hunks append at the end of the swriter/scalc/simpress lists. If another branch also appends there, the
  hunk context needs a rebase.
- On Windows, LibreOffice exposes no UI Automation tree in these sessions, so the Windows check opens the tab with a
  click on the label it finds in the window's pixels and applies the style through `vnd.hst.styles:`. Tile clicks are
  checked on Linux.
