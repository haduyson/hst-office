# Picture and table style galleries (G20, 1.0.2)

Branch `feat/picture-table-styles` (worktree `/home/wt-pic-table-styles`, from `origin/rc/1.0.2-batch5`).
Status: done (pushed at 6b337c62; Linux and Windows verified, see the report).

## Outcome

The contextual tabs "Định dạng ảnh" (Writer, Sheets, Slides) and "Thiết kế bảng" (Writer, Sheets, Slides) each
get a one-row gallery of 8 HST styles. One click applies a style. The galleries look like the other ribbon
galleries: one row, at least 3 tiles, ◂ ▸ to page, ▾ for more.

## Constraints and decisions

- Styles map to native properties so documents round-trip to .docx/.xlsx/.pptx. Pictures in Writer use the
  frame borders and ShadowFormat; in Sheets and Slides they use the shape line and Shadow*. Tables use
  Writer table styles (autoformat), Slides table designs and Sheets custom table styles.
- Live preview on hover is not done: applying and undoing on hover would wipe the redo stack and mark the
  document modified (the coordinator accepted this).
- Rounded corners and reflection are not offered, because LibreOffice pictures have no native property for them.
- The ribbon layout and scaling belong to feat/ribbon-adaptive. This branch adds only the gallery tool items,
  as the first column of the grids gdImageFillBorder, gdTableStyle, gdTableDesignMain and gdTableLayout, and
  the window answers "hst-gallery-state" 0/1/2 with 6/4/3 tiles.

## Design

| Piece | Where |
|---|---|
| Style data (8 + 8, HST palette) | `svx HstStyleGalleryData` |
| Apply through UNO, one undo context | protocol handler `vnd.hst.styles:Picture|Table?Style=<id>` (`svx HstStyleDispatcher`) |
| Gallery window + toolbox controller | `.uno:HstPictureStyles`, `.uno:HstTableStyles` (`svx HstStyleGalleryWindow/Control`), tiles drawn in code on the field colour |
| Sheets custom table styles | `sc HstTableStyles`, registered in every document beside the OOXML styles |
| Ribbon placement | `hst-picture-table-style-galleries-ui.patch`, after every `hst-ribbon-adaptive-*` patch |

## Phases

1. Core patch: svx, sc, officecfg. Done.
2. Vietnamese strings patch. Done.
3. .ui placement patch: done after the coordinator's go and the ribbon agent's check.
4. Tests. Unit: `tests/unit/test_picture_table_style_galleries.py`. Runtime:
   `tests/runtime/check-style-galleries.py` applies every style in each app, checks the properties and that
   each apply is one undo action, then checks the docx/xlsx/pptx round trip. Done.
5. Linux build, runtime test and screenshots. Windows screenshots on HST4/HST5, using own-session tasks only.

## Acceptance criteria

- Each style sets its documented properties, and each apply is one undo action.
- After saving and reopening .docx, .xlsx and .pptx, the borders, shadows, table fills and the Sheets table
  style are still there.
- The galleries show one row of at least 3 tiles, ◂ ▸ ▾, and are readable in dark mode.
- fresh-apply ends with 0, gla11y and the ribbon layout check pass, and the unit suite passes.
