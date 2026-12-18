# HST Draw ribbon (G1b) — implementation report

Branch `feat/draw-ribbon` (worktree `/home/wt-draw-ribbon`), pushed at 0335c7c on top of origin/main be1fec1.
Status: done. Merged into rc/1.0.2-batch2 (head cac9177), all gates green. Verified at runtime on the local
batch2 Linux build (13/11/2026); screenshots and review notes are in [batch2-shots/index.md](batch2-shots/index.md).

## Starting point

S6 had already built a Draw ribbon on `s6/draw-ribbon` (owner decision 11/11, parked for 1.0.2, report
`fullstack-developer-261107-1130-s6-ribbon-engine.md`). It was not merged. I ported its 7 commits onto current
main (clean cherry-pick) and then finished the G1b scope on top. Port fixes:

- `hst-ribbon-draw-engine.patch`: one backstage hunk was rebased over `hst-backstage-previous-versions.patch`
  (button list gained `m_xInfoVersions`); changed lines identical.
- `hst-ribbon-draw.patch`: regenerated from today's series (`generate-draw-ribbon.py --check` up to date).
- "Mở trong HST PDF" was missing from the lightweight dispatcher's `ACTION_COMMANDS` added on main since; without
  it the button would be disabled. Added.

## What Draw gets

1. **Default mode.** `ToolbarMode.xcu`: `Applications/Draw/Active = notebookbar.ui` and Draw's Tabbed mode
   `HasMenubar = false`, exactly how `hst-defaults.patch` does it for the other three apps. Existing profiles
   that never chose a mode hold no user value, so they get the new default; `SfxNotebookBar` reads `HasMenubar`
   from the active mode at activation, so a user who explicitly toggled the menu bar keeps that choice. No
   extension-side migration exists for the other apps either.
2. **Module gate** (`NotebookbarTabControl.cxx`, in `hst-ribbon-draw-engine.patch`): a one-line change adds
   `/sdraw/` to the Writer/Calc/Impress test, so Draw gets banner, Alt+Q search and key tips through the same
   path and the same banner geometry code. I did not split the three capabilities: the owner wants all three
   in Draw, and splitting would have touched the shared engine files the other agent owns.
3. **Ribbon content** (generated from the Slides ribbon by `scripts/patches/generate-draw-ribbon.py`):
   - Tab row: Tệp tin, Trang đầu, Chèn, Sắp xếp, Trang, Xuất/PDF, Xem lại, Xem, Trợ giúp, Phần mở rộng, then
     the contextual tabs (owner 00:07: contextual tabs at the end). The owner's 11/11 PDF-editing brief
     (`office-parity.json` → `draw`) is kept; only Xem moved to the end of the main tabs, as in the other apps.
   - Every group (84 of 84) has the HST look: upright caption, margins 4/2, column spacing 4. This includes the
     6 groups whose caption sits in a launcher caption box. Before: 57 italic, 0 upright (Fable 5.2 count).
   - No trailing "<tab> ▾" blocks (owner 00:07). Phần mở rộng keeps its block, because its menu lists installed
     extensions' menus, which no group holds; the owner's step 1 hides it when empty, which is shared engine
     work. 21 now-unreferenced tab menus are pruned. Draw's bare-Tools ladder rung and its patch are dropped.
   - Dropping the blocks removed 117 commands from the ribbon. Most are File commands (now in the backstage),
     the 27 Writer table/update commands with no dispatcher in Draw, and shape conversions (context menu,
     Alt+Q). The ones that matter for Draw moved into groups: Trang ▸ Trang now has Trang mới, Nhân đôi,
     **Xóa trang**, **Nhập từ tệp**; Chèn has a new **Trường** group (page number, page count, date, time,
     author).
   - Fixed a latent layout bug in S6's tabs: VclBuilder orders a box's children by packing `position`, so
     Sắp xếp and Trang showed their groups in the wrong order (Trang showed Thiết lập trang first). The
     generator now renumbers positions wherever file order and position order disagree (only Draw's own
     tabs; Slides has none).
   - Labels: the rotate group reads "Xoay và lật" (was "Đối tượng vẽ"); the master view's page group reads
     "Thiết lập trang" (was "Trang chiếu"); Draw's Insert media group uses its own string "Đa phương tiện".
     New strings are all Draw-own `TabbedDraw|…` contexts in `sd/messages.po`; msgfmt passes, no duplicates.
4. **Menu bar toggle** (coordinator request, own patch `hst-menubar-toggle-draw.patch`): `.uno:Menubar` after
   `.uno:UIPicker` in Draw's View menu; in the "≡" popup it is the first item, and Mới / Gần đây / Đóng, the
   UI-mode chooser and the toolbars item are removed. Mirrors `hst-menubar-toggle.patch` on
   feat/menu-terms-casing, which carries the appserv.cxx guard and the Alt/F10 handling.
5. **HST PDF**: it is its own compact window (`xmlsecurity/uiconfig/ui/hstpdfviewer.ui`), not Draw. Kept as is,
   as both plan reviews recommend; "Chỉnh sửa trong HST Draw" now lands in the ribbon.

## Series lines (append in this order)

```
hst-ribbon-draw.patch
hst-ribbon-scale-ladders-draw.patch
hst-ribbon-draw-engine.patch
hst-pdf-open-in-viewer-explicit.patch
hst-menubar-toggle-draw.patch
```

`hst-ribbon-tools-bare-draw.patch` from S6 is deleted and not in the list. fresh-apply2.sh: last line 0.
None of these patches touches a file that feat/menu-terms-casing patches.

## Tests and gates

| Gate | Result |
|---|---|
| tests/unit (every file) | pass (`test_banner_payload` is a timing flake: failed once, passed on rerun) |
| check-access-keys --strict | 0 strict; Draw's ribbon is now modelled (it was not); one Draw > Tabs exception added, same labels and reason as Impress > Tabs |
| check-workflows, check-doc-links | ok |
| check-authored-lines | 0 failures |
| generate-draw-ribbon / -ribbon-scale (both stages) / -ribbon-blocks --check | up to date |

New or extended tests: `test_draw_ribbon.py` (HST look incl. boxed captions, no blocks but Extension's, tab
order, layout order, menubar toggle patch), `test_ribbon_tools_bare.py` (Draw has no bare rung),
`check-draw-pdf-edit.py` (new tab order, menu bar hidden), `check-ribbon-tabs.py` (order),
`check-ribbon-home-fit.py` (Draw: no Công cụ block instead of the Tools checks).

To stay under the 199-line limit, `check-access-keys.py` was split into `access_keys_labels.py`,
`access_keys_model.py` and `access_keys_snapshot.py`. Its output is byte-identical to the original's on the
same tree and offline. `generate-draw-ribbon.py` was split into `draw_ribbon_{data,xml,layout,files}.py`, and
the generated patch is unchanged.

The access-key snapshot was regenerated from an l10n-filled overlay of the series. The overlay was faithful:
it reproduced the committed snapshot except for 10 containers already stale on main (accessibility groups
added without a refresh), which are refreshed too.

## Runtime verification (batch2 build cac9177, Xvfb, gtk3, vi_VN, 1485×900)

- **Fresh profile:** Draw opens in the ribbon with the menu bar hidden. The tabs are in order: Tệp tin, Trang đầu,
  Chèn, Sắp xếp, Trang, Xuất/PDF, Xem lại, Xem, Trợ giúp, Phần mở rộng. Every tab opens; screenshot per tab.
- **Existing profile** made by the main build (classic Draw, never chose a mode): opens in the ribbon, menu bar
  hidden.
- **Key tips (Alt):** every tab has one (F H N A P B R W Y2 X; Q for search).
- **Alt+Q** "xoay" finds the rotate commands.
- **Banner:** 260×75 at 1485 px, compact (160 px) at 1100 px; the search box shrinks to a magnifier.
- **Layout:** Sắp xếp and Trang show their groups in the intended order (the position fix works), and Trang has
  Xóa trang and Chèn trang từ tệp tin. Phần mở rộng shows no block while no extension is installed.
- **Menu bar toggle:** showing the menu bar works. Draw's View menu has "Thanh trình đơn" (checked) after
  "Giao diện người dùng". The "≡" popup has "Thanh trình đơn" first and no Mới/Gần đây/Đóng.
- **Before:** `batch2-shots/draw-before-main-1485.png` shows classic menus and toolbars, no ribbon.

Things that look wrong are listed in [batch2-shots/index.md](batch2-shots/index.md); none were fixed. Draw-specific:
- "Nhạc" for the media button.
- Four Chèn groups collapse to "▾" at 1485 px, and there is empty space before the one-button Đa phương tiện group.
- "Chủ" for the master view.
- No icon on Báo lỗi / Kiểm tra cập nhật (all apps).

## Concerns / follow-ups

- **Merge order with the ribbon-gaps branch:** Draw's `.ui` is generated from the Slides `.ui` at series state
  and normalises its own captions, so it doesn't depend on their caption pass. But whichever branch merges
  second must rerun `generate-draw-ribbon.py --tree <pre-Draw tree>` (if Slides' `.ui` changed) and
  `check-access-keys.py --write-snapshot` (the snapshot is a shared generated file).
- `data/ribbon/scaling-ladders.json` and `office-parity.json` have small Draw-only additions; possible textual
  merge conflicts with other ribbon branches.
- Shared strings Draw shows but I did not change (per coordinator: the l10n agent owns them): `.uno:Menubar`
  label "Thanh menu", the contextual tab casing ("Định dạng Hình dạng", "Bố trí Bảng", "Định dạng Ảnh"), and
  `TabbedImpress|labelInsertMedia` "Phương tiện" for Slides. Draw inherits those fixes automatically.
- Draw's old `TabbedDraw` tab strings ("Bố trí", "Ảnh", "Vẽ", "Bảng") flagged by Fable are no longer used by
  Draw's ribbon (except `labelViewMode`), so the "Bố trí vs Bố cục" question does not arise in Draw.
