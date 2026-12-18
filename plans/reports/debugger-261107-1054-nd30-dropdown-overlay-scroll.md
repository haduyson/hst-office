# ND30 wizard: "Loại văn bản" list overdrawn by fields, wheel does not scroll

Date: 2026-11-07 (Asia/Saigon). Code: tag `v1.0.0-beta.5` (5e49d28). Owner report: Mac M2, screenshot `/home/img/scroll.jpg`.
No product code changed; nothing pushed.

## Outcome

The "Loại văn bản" list is not a dropdown popup. It is an ordinary `ListBox` child of the dialog that is shown over the
form fields below it. It was inserted into the dialog **last**, and in VCL the last sibling is at the **bottom** of the
z-order. Every field it covers ("Cơ quan chủ quản", "Cơ quan ban hành", "Số", "Ký hiệu", "Địa danh", "Ngày", "Trích yếu",
"Kính gửi", "Nội dung", "Quyền hạn ký") is above it for hit-testing. Those fields also repaint over it whenever they
repaint. The white bar, the dead wheel and the unclickable rows all come from that one cause.

The bug affects all platforms. Reproduced on Linux gtk3 (white bar, wheel and click) and Linux gen (wheel and click;
no bar). The fix is extension-only and verified on gtk3: insert `typeList` right after the arrow button, before the
fields.

## Root cause (evidence chain)

1. **The list is an in-dialog sibling, not a popup.**
   - `wizard_nd30.py:46-47` builds the picker from an `Edit` "type" and a "▾" button.
   - `wizard_nd30.py:85` adds `typeList` with `d.plain_list(...)`, which `dialogs.py:91-93` creates as
     `ListBox Dropdown=False`. The source comment says `# last: drawn over the fields below`.
   - `wizard_type_picker.py:104-106` opens and closes it only with `setVisible()`.
   - The group headers ("── Hành chính ──") are plain rows of that list (`nd30_search.rows`).
2. **VCL child z-order is the reverse of insertion order.**
   - `vcl/source/window/stacking.cxx:104-109`: a new child is appended at `mpLastChild`.
   - `stacking.cxx:658-665`: `ImplFindWindow` hit-tests children from `mpFirstChild` forward, so the earliest sibling
     wins.
   - `vcl/source/window/paint.cxx:398-406`: a full repaint paints from `mpLastChild` back to `mpFirstChild`, so the
     earliest sibling ends up on top.
   - `clipping.cxx:257`: siblings clip each other only with `mbClipSiblings`, which is not set for dialog controls.
   - Result: `typeList` is at the bottom. It *looks* on top only because `Show()` paints it last.
3. **The white bar comes from a hover repaint on native-widget backends.**
   - `vcl/source/control/edit.cxx:1891-1897`: on mouse enter/leave, an `Edit` invalidates its outer border when native
     `Editbox` drawing is supported.
   - macOS supports it (`vcl/osx/salnativewidgets.cxx:154`), and so does gtk3.
   - When the pointer moves over the list at the "Cơ quan ban hành" row, the hit-test sends the mouse to the `agency`
     Edit. It repaints its whole rectangle over the list: the bar in the owner's screenshot, at exactly that row and
     the width of the field.
   - The gen backend has no native Edit drawing, so it shows no bar. It does show the field's tooltip, which proves the
     hit-test still goes to the field.
4. **The wheel goes to the field, not the list.**
   - `vcl/source/window/winproc.cxx:1612-1614`: `HandleGestureEventBase::FindTarget` picks `ImplFindWindow(mousePos)`,
     which is the covering Edit or label.
   - If that window does not use the event, `winproc.cxx:1653-1668` falls back to the focus window. That is the "type"
     field, which keeps the focus (`wizard_type_picker.py:120`), never the list.
   - The list's own wheel handling (`vcl/source/control/imp_listbox.cxx:2400`) is fine. Wheel inside the 1-2 px gaps
     between fields scrolls the list.
5. **Side effect, also proven: rows under a field cannot be clicked.** A click on a row under "Cơ quan ban hành"
   focuses that field. The type stays unchanged and the list stays open.

## Hypotheses considered

| Hypothesis | Result | Evidence |
|---|---|---|
| macOS z-order bug in the floating dropdown popup (aqua NSWindow levels) | Eliminated | There is no popup: `Dropdown=False` sibling list. It reproduces on Linux. |
| Wheel swallowed by an extension or dialog wheel handler (preview, form scroll) | Eliminated | The extension has no mouse or wheel listener (`git grep` for wheel/mouse in `hst_office/`: none). Wheel works in the gaps between fields. |
| ListBox does not handle wheel when not focused | Eliminated | Wheel in the gap scrolls without focus (`5-wheel-in-gap`). After the reorder, wheel over a covered row scrolls. |
| Sibling stacking: list inserted last is bottom of VCL z-order | **Confirmed** | VCL source above, Linux reproduction, and the reorder fix makes all three symptoms disappear. |

## Reproduction (Linux, Xvfb, copy of instdir; the beta.5 extension files are identical to the tag)

Script: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/repro/repro.py`. It builds
`Nd30Wizard` against a Writer document and clicks the "▾" button with xdotool. It then hovers, sends wheel events
(`click 5`) and clicks rows, taking a screenshot at each step.

| Step | gtk3, beta.5 | gen, beta.5 | gtk3, `typeList` moved after `typeOpen` |
|---|---|---|---|
| Hover at the "Cơ quan ban hành" row | White Edit bar over rows 3-4, tooltip "Cơ quan ban hành" | Field's tooltip, no bar | List's own tooltip, no bar |
| Wheel ×6 over that row | List does not move | List does not move | List scrolls |
| Wheel ×6 in the 1-2 px gap between fields | List scrolls | List scrolls | n/a |
| Click on a covered row | `agency` gets focus; type unchanged, list open | (not run) | Row chosen, list closed |
| Down ×15 | Selection moves and list scrolls (index 16) | Same | Same |

Screenshots are in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/repro/` under
`out-gtk3/`, `out-gen/` and `out-gtk3-reorder/`, as `row*.png` and the numbered steps.

Affected platforms:
- macOS (owner report) and Linux gtk3: white bar, wheel and click.
- Linux gen/x11: wheel and click.
- Windows: wheel and click are certain, because hit-testing is generic VCL. The bar is likely, because Windows also
  draws Edits natively, but this was not run.

## Fix direction for 1.0.0 (extension only)

1. **P0, one-line move, verified on gtk3.**
   - In `wizard_nd30.py`, insert `d.plain_list("typeList", ...)` directly after the `typeOpen` button (line 47), not
     at line 85.
   - Fix the comment to say: an earlier sibling is above later ones in VCL.
   - `typeList` has `Tabstop=False`, so the Tab order does not change.
   - No overlap with earlier controls: the description, the "type" field, "▾" and the labels column all end above
     y=19+TOP or left of FIELD_X.
2. **P1, polish.** On hover the list now shows its long HelpText tooltip ("Gõ để tìm loại văn bản…") over the rows.
   Consider moving that text to the field only, and keeping the accessible name on the list.
3. **Not needed:** a native `ComboBox` popup or a separate floating window. Both are larger changes; keep them only if
   the list must one day reach outside the dialog.
4. **Same pattern elsewhere:** `plain_list` has no other callers in beta.5 (`git grep plain_list`). Add a note to
   `dialogs.py:91` that an overlaying control must be inserted before the controls it covers.

## Regression test idea

- **Runtime GUI check** (`tests/runtime`, Xvfb, gtk3 and gen). Open the picker with the "▾" button and hover at the
  "Cơ quan ban hành" row inside the list.
  - The list crop must not change versus the pointer-away shot.
  - `xdotool click 5` ×5 there must change the first visible row (compare crops, or read the top row via AT-SPI).
  - A click on that row must set `picker.current` to the row's type, close the list, and must not move the focus to
    `agency`.
- **Cheap structural assertion, UNO model only, no peer needed.** In `Nd30Wizard(ctx, strings).d.model.ElementNames`,
  `typeList` comes before every control whose rectangle intersects the list's rectangle.

## Beta.5 workaround for users

- Type part of the type name, without diacritics (e.g. `ke hoach`, `quyet dinh`, `tt`): the list filters live.
- Or use the ↑/↓ arrow keys, which move and scroll the list, then Enter to choose and Esc to close.
- Vietnamese text for the owner/users: "Gõ vài chữ của tên loại văn bản (không cần dấu, ví dụ "ke hoach") để lọc danh
  sách, hoặc dùng phím mũi tên lên/xuống rồi nhấn Enter để chọn. Cuộn chuột trong danh sách sẽ được sửa ở bản 1.0.0."

## Cleanup

- Xvfb :143 and the soffice instances (profiles under `scratchpad/repro/work-*`) were stopped, and the copy of instdir
  was deleted.
- The Xvfb :97/:147 and `fsearch-work` soffice processes belong to other sessions and were not touched.

## Unresolved questions

- The macOS behaviour after the fix has not been run on a Mac. It is expected to be the same, because aqua dialog
  controls are VCL child windows with the same stacking code. An owner check on the M2 is advised.
- The gen backend was not re-run with the reorder; the same generic VCL code is involved.
- Windows was not run.
