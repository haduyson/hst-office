# Icon audit: icons that mislead or are easy to confuse

Date: 2026-11-06, Asia/Saigon. Asked for by the owner at 15:05: "audit toàn bộ icon và kiểm tra lại xem có icon nào đang dễ gây nhầm lẫn nữa để đổi luôn".
Scope was cut at 15:20 (beta.5 is frozen): only HIGH items get new drawings now. MEDIUM and LOW are 1.0.0 work.

## What was checked and how

- Build: a copy of the shared instdir, taken under `flock build/locks/lo-make.lock` into the scratch dir. The theme in it (`images_hst*.zip` from 12:12) matches GitHub main `5c5b210`, except for my four edits.
- Python: this Linux build has no `instdir/program/python`. The run used the instdir copy's own `pyuno.so`/`uno.py` through `tests/runtime/hst_gui.setup_uno`, with system Python 3.12, which is the interpreter pyuno is built for. The distro pyuno was not used.
- Screen captures: own Xvfb displays `:86` and `:87`, a fresh profile for every run, vi_VN, gtk3, run as `hstbuild`. Covered: every ribbon tab of Writer, Sheets and Slides; the contextual tabs Bảng ×2, Ảnh, Hình and Biểu đồ ×2; the File panel; the ≡ menu; a right-click menu in the document; the sidebar tab bar; the status bar. Settings: light at 100%, plus the extra runs listed under Outputs.
- Contact sheets come straight from the zips. For every button the sheet shows 16/32 px light, 16/32 px dark, the command, the Vietnamese label and the source theme. Icons are resolved with the patch's lookup chain (HST, then Colibre, with Colibre Dark for dark mode). 1269 ribbon entries: 1194 resolve to HST, 58 fall back to Colibre, 17 have no icon. Most of the fallback and missing entries are list boxes or spin fields that never show an icon. The real gaps are the chart tabs and `RemoveCalcTable`.
- Context menus and the ≡ menu show no icons on gtk3, so they are icon-neutral.
- Exact-duplicate detection is in `contact-sheets/same-glyph-same-tab.json`. I judged near-duplicates by eye on the review grids.

## Findings

Categories: (a) wrong metaphor; (b) two commands share the same or a near-identical icon / one command shows different icons; (c) unreadable at 16 px or in dark mode; (d) style; (e) missing icon or an upstream icon that clashes.

| # | Command (label) | Where | Current icon | Cat. | Sev. | Proposed fix | Status |
|---|---|---|---|---|---|---|---|
| 1 | `.uno:CommandPopup` (Tìm tính năng); the same key is used by the sidebar deck "Tìm" (`FindDeck`) | Trang đầu › Công cụ (W/S/Sl); sidebar tab bar (all apps) | `cmd/*recsearch` (">_" shell prompt) | a | HIGH | Magnifier over three menu lines: "search the commands". It stays distinct from Tìm và thay thế (magnifier + arrow) on the same tab. I tried a light bulb and rejected it: the key is shared, so the sidebar Find deck would become a bulb too | DRAWN |
| 2 | `.uno:FontworkGalleryFloater` (Chữ nghệ thuật) | Chèn (W/S/Sl) | `cmd/*fontworkgalleryfloater` (bent A with a + badge) | a, b | HIGH | Remove the +, which reads as Tăng cỡ chữ (A+). The bent letter now sits on a wavy baseline | DRAWN |
| 3 | `.uno:InsertCaptionDialog` (Phụ đề / chèn chú thích) | Bố trí Bảng (large first button), Định dạng Ảnh, Định dạng Hình dạng, Đối tượng, Đa phương tiện (W) | `cmd/*insertcaptiondialog` (only a picture) | a, b | HIGH | Smaller picture with two caption lines under it, outside the frame. Before, it read as Chèn ảnh (same picture as `InsertGraphic`) | DRAWN |
| 4 | `.uno:FrameLineColor` (Màu viền) | Thiết kế Bảng (W/S/Sl), Định dạng Ảnh, Đối tượng (W) | `cmd/*framelinecolor` (A in a box) | a | HIGH | Frame plus a pen over the dynamic colour swatch, built like `xlinecolor`. The boxed A read as Màu phông / hộp văn bản | DRAWN |
| 5 | `org.hst.office.vi:ShowSolutions` (Giải pháp HASON TECH) | Phần mở rộng (W/S/Sl) | `cmd/*showsolutions` (triangle with two bars) | a | HIGH | It reads as a warning sign or a pyramid. Use the HASON TECH mark (the "A" mark of `res/mainapp_*` / the banner logos). Licensing: the mark is a trademark, not CC BY (see COPYING.txt in the zip), so it needs the same carve-out as `res/mainapp_*` | REPORTED to the Extensions-tab agent; not edited |
| 6 | `org.hst.office.vi:ConvertEncoding` (Chuyển mã sang Unicode) | Phần mở rộng (W) | `cmd/32/convertencoding` (A → Â with an arrow) | c | MEDIUM | The current shared build has no Ω on this button. At 16/32 px the small arrow above the first A reads as an umlaut ("ÄÂ"). Keep the arrow on the baseline, between the letters | REPORTED; not edited |
| 7 | Chart tabs: `DataRanges`, `DiagramData`, `DiagramType`, `InsertMenuTitles`, `InsertMenuLegend`, `InsertMenuAxes`, `InsertMenuGrids`, `FormatSelection`, `DiagramArea`, `DiagramWall`, `Legend` | Thiết kế Biểu đồ, Định dạng Biểu đồ (W/S/Sl) | Colibre colour PNGs | e | MEDIUM | Draw 11 HST glyphs. `InsertMenuDataLabels` and `InsertMenuTrendlines` have no icon (text-only buttons), which is fine for now. Tựa đề and Trục are near-identical Colibre bar charts | 1.0.0 |
| 8 | Sidebar decks: Gallery, Navigator, Styles, Manage changes, Page and the others under `sfx2/res/symphony/sidebar-*-large` | Sidebar tab bar (all apps) | Colibre colour icons next to HST navy ones | e | MEDIUM | HST versions of the 10 `sfx2/res/symphony/sidebar-*-large.png` deck icons | 1.0.0 |
| 9 | `.uno:SaveAs` (Lưu thành) | File panel ("Bảng Tệp tin") | Colibre purple floppy + pen | e | MEDIUM | HST `saveas` glyph (floppy + pen, navy) | 1.0.0 |
| 10 | `.uno:RemoveCalcTable` | Sheets › Thiết kế Bảng (24 px) | none: no icon in HST or Colibre | e | MEDIUM | Draw it: table + ×, consistent with `deletetable` | 1.0.0 |
| 11 | `.uno:InsertPageCountField` (Đếm trang) vs `.uno:InsertFieldCtrl` (Trường) | Tham khảo (W) | the same page-with-# silhouette | b | MEDIUM | Đếm trang: page with "1/n" or a stack of pages; keep # for Trường | 1.0.0 |
| 12 | `.uno:AcceptAllTrackedChanges` (Chấp nhận tất cả) vs `.uno:AcceptTrackedChanges` (Quản lý) | Xem lại (W) | near-identical page + check | b | MEDIUM | Quản lý: list of changes with a gear or pane | 1.0.0 |
| 13 | `org.hst.office.vi:EditVba` (Macro VBA) vs `.uno:BasicIDEAppear` (Chỉnh sửa vĩ lệnh) | Nhà phát triển (W/S) | the same `basicideappear` code window | b | MEDIUM | Give Macro VBA its own glyph (code window + "VB" bars or a module sheet) | 1.0.0 |
| 14 | Wrap: `WrapOff`/`WrapOn`/`WrapIdeal`/`WrapLeft`/`WrapRight`/`WrapThrough` (Không, Song song, Tối ưu, Trước, Sau, Xuyên qua) | Bố cục, Định dạng Ảnh/Hình, Đối tượng, Đa phương tiện (W) | six near-identical boxes-and-lines | c | MEDIUM | Make the object a solid block and vary only the text sides; test at 16 px | 1.0.0 |
| 15 | `.uno:PresentationLayout` vs `.uno:AssignLayout` | Slides › Thiết kế | identical glyph | b | MEDIUM | AssignLayout: layout + apply arrow | 1.0.0 |
| 16 | File panel: Mới, Thông tin, Xuất PDF, Đóng | File panel | the same page silhouette with a tiny badge at 16 px | b, c | LOW | Larger, distinct badges (+, i, PDF arrow, ×) | 1.0.0 |
| 17 | `.uno:FunctionDialog` vs `.uno:FunctionBox` (fx) | Sheets › Công thức | identical fx | b | LOW | Fine if FunctionBox stays a formula-bar control; otherwise use fx + list | 1.0.0 |
| 18 | `BibliographyComponent` (Cơ sở dữ liệu thư tịch) vs `InsertAuthoritiesEntry` (Trích dẫn) | Tham khảo (W) | open book with or without + | b | LOW | Trích dẫn: quote marks | 1.0.0 |
| 19 | `InsertAnnotation` (Chú thích) vs `CalloutShapes` vs `DrawCaption` (Khung thoại) | Chèn (W/S/Sl) | three speech bubbles | b | LOW | Comment bubble + plus (the Office pattern) | 1.0.0 |
| 20 | `ParaspaceIncrease` vs `ParaspaceDecrease` | Trang đầu › Đoạn văn | differ only in arrow direction at 16 px | c | LOW | Larger arrowheads | 1.0.0 |
| 21 | `SaveGraphic` (Lưu) | Định dạng Ảnh (W) | the same floppy as Lưu tài liệu | b | LOW | Floppy + picture badge | 1.0.0 |
| 22 | `ZoomNext`/`ZoomPrevious` | Slides › Xem | magnifier + arrow, like Tìm và thay thế | b | LOW | Different tab; leave, or use a zoom-history arrow | 1.0.0 |
| 23 | `RedactDoc` | Xem lại (S/Sl) | plain page | a | LOW | Page with black bars | 1.0.0 |
| 24 | Status bar: save indicator, view layout | Status bar (all apps) | Colibre (red floppy, blue page icons) | e | LOW | HST statusbar resources | 1.0.0 |

Counts: HIGH 5 (4 drawn, 1 reported to the Extensions-tab agent); MEDIUM 10 (#6–#15); LOW 9 (#16–#24).

Not issues:
- Ω on Ký tự đặc biệt (`CharmapControl`) is the Office metaphor and is right there.
- $ on Định dạng số: tiền tệ matches Office; the VND button has its own đ glyph.
- English command names in the contact sheets (DataRanges and so on) come from my label dump of a non-chart module. The ribbon shows Vietnamese labels.

## Drawn replacements (HIGH only)

The work is on branch `icon-audit-261106` in worktree `/home/wt-iconaudit`, off GitHub main `5c5b210`. It is NOT committed.
- `icon-themes-src/hst/drawing.py`: `recsearch`
- `icon-themes-src/hst/stage2_documents.py`: `insertcaptiondialog`, `fontworkgalleryfloater`
- `icon-themes-src/hst/stage2_tables.py`: `framelinecolor`
- regenerated `glyphs/stage-1/recsearch.svg` and `glyphs/stage-2/{insertcaptiondialog,fontworkgalleryfloater,framelinecolor}.svg`; `metadata/stage-1-review.json` has the new hash for recsearch

Verification: `python3 drawing.py --stage 1` and `--stage 2` regenerated only these 4 masters. `scripts/brand/build-hst-icon-theme.py --out` then `--check` passed, and so did `tests/brand/test-hst-icon-theme.py` (5 tests OK). Apart from the 4 glyphs, the new zips match the shared build byte for byte.

`drawing_extension_tab.py` was not touched.

## Outputs

All under `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/icon-audit/`:
- `before-after-<glyph>.png`, one sheet per item: `recsearch`, `fontworkgalleryfloater`, `insertcaptiondialog`, `framelinecolor`. Each shows 16/32 px plus a 4× zoom of the 16 px icon, light and dark, and the real UI before and after:
  - light and dark at 100%;
  - 200% where the button fits.
  - Tìm tính năng is in a 1900 px wide Writer window, because at 1485 px Công cụ collapses into the overflow. The same sheet shows the sidebar Tìm deck.
  - Chữ nghệ thuật is in a 3000 px wide Slides window; at normal widths it sits behind ">>".
- `before-after.png`: all four sheets stacked into one image, 1180×14752. That is too tall to read as a single page, so use the per-item sheets.
- Capture coverage reached:
  - every tab and contextual tab at light 100% for all three apps;
  - dark 100% for Writer and Sheets;
  - Writer at 200% light and dark, before and after.
  - The rest of the 200% and dark Slides runs was stopped to save time after the 15:20 scope cut. The contact sheets cover those icons at 16/32 light and dark straight from the zips.
- `contact-sheets/<app>-NN-<tab>.png` (66 sheets, grouped by tab and group), `contact-sheets/index.json`, `contact-sheets/same-glyph-same-tab.json`
- `review/<app>-pNN.png`: compact grids
- `shots/`: before captures (light 100% for every tab; more runs listed below); `shots-after/`: after captures (Writer)
- `inventory.json`: every ribbon button with command, label, icon key and resolved file
- `tools/`: capture driver, inventory, sheet generators

## Open questions

1. Giải pháp HASON TECH: may the trademark mark go into the CC BY icon zip as a command icon? The `res/mainapp_*` carve-out says it can be copied unchanged as a trademark. Owner and Extensions-tab agent to decide.
2. Tìm tính năng shares `lc_recsearch` with the sidebar's Tìm deck. The magnifier-over-lines works for both. If the owner prefers a light bulb (Office "Tell me"), the three `notebookbar.ui` files need a separate `icon-name` (patch change), which is out of the frozen scope.
3. Màu viền relies on the dynamic colour swatch at the bottom. It shows in the captures; please confirm on Windows/macOS.
