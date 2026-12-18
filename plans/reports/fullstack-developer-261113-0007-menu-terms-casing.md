# Thanh trình đơn, viết hoa tên thẻ, menu HST (1.0.2)

Branch `feat/menu-terms-casing` (commit 478689c, pushed, not merged), worktree `/home/wt-menu-terms`.
New patch: `patches/libreoffice/hst-menubar-toggle.patch`, series line 265 (last line): `hst-menubar-toggle.patch`.
Fresh-apply check: last line `0`. CI not dispatched.

## Done
1. **Terms.** "Thanh trình đơn" replaces "Thanh menu" (`.uno:Menubar` label in `l10n/vi/officecfg.jsonl` plus an override, because the
   l10n/vi layer only fills empty strings; Impress/Draw groupedbar strings; glossary term and `corrections`; `term-report.py` WRONG list;
   help pages). "Đa phương tiện" replaces "Phương tiện" (`labelInsertMedia` Writer/Slides, Draw compact UIs, avmedia, EPUB "Thư mục đa
   phương tiện:", Gallery tooltip, tip of the day, single-mode toolbar name, `office-parity.json`). `docs/L10N_GLOSSARY.md`: 3 new rows.
2. **Sentence case.** 37 override rows recased and 5 new override rows for strings the ribbon patches add (`PivotTabLabel`,
   `HeaderFooterTabLabel`, `labelHeaderFooterHstMain`, `labelMailingsHst*`). Examples: "Bố trí trang", "Thiết kế bảng", "Định dạng ảnh",
   "Định dạng hình dạng", "Bố trí bảng", "Đầu trang & chân trang", "Thiết lập trang", "Sắp xếp & lọc", "Tên đã xác định". Access-key letters
   are unchanged. The title-case wording ("Bố trí Trang") is gone from the glossary doc. `data/ribbon/office-parity.json` and
   `launchers.json` (hst_tab, hst_group, inventory_where) and the runtime checks were updated to match. Draw's `TabbedDraw` strings were
   already in sentence case. New guard: `tests/unit/test_vi_ribbon_terms.py`. It fails on main (6 failures) and passes here.
3. **Menu bar** (patch). `.uno:Menubar` ("Thanh trình đơn") is added to the classic View menu after "Giao diện người dùng" in Writer, Sheets
   and Slides. In a mode without a ribbon the item is hidden and the command does nothing (`appserv.cxx`), so the classic UI cannot lose its
   menu bar. Alt+Q finds the item because it is now in the menubar index, and a FeatureSearch keyword entry also matches "thanh menu" and
   "menu bar". Key tips (`HstRibbonKeyTips.cxx`):
   - With the menu bar shown, Alt+letter and F10 are left to the menu bar.
   - Alt pressed and released alone still shows the ribbon key tips.
   - With the menu bar hidden, F10 shows the key tips (as in Office), and F10 again closes them.
   - The menu bar counts as shown when the window's `MenuBar` is displayable, which is what the layout manager toggles.
4. **≡ popup** (sw/sc/simpress): "Thanh trình đơn" is added at the top. Mới, Gần đây, Đóng, the UI-mode chooser and the toolbars item are
   removed.
5. **HST menu** (`Addons.xcu`):
   - One "Đọc số thành chữ" item now covers Writer and Sheets. The Writer dialog title and undo text use the same name
     (`utilities_texts.py`).
   - The top-level "Định dạng ngày (dd/mm/yyyy)" is removed. The Tiện ích tiếng Việt ▸ Định dạng ngày tháng submenu keeps all 4 formats
     and matches the ribbon. `fmtDate` is dropped from the locales and the help table is updated.
   - **Name choice:** "Kiểm tra cập nhật HST Office" (en-US "Check for HST Office Updates…") is used in both places. The item sits in a
     submenu, so there is room.
   - The m8 node now sits after m7 in the file. Display order was already m1..m9, m10.. (configmgr sorts by name length, then name).
   - Draw now has the HST menu for Văn bản hành chính, Nhập CSV, USB Token, Ngôn ngữ giao diện, Dùng HST Office để mở…, Tìm tính năng,
     Giải pháp, and Kiểm tra cập nhật. I also added Draw to the Trợ giúp entries (update check, Báo lỗi). That goes beyond the HST menu,
     so drop it if you don't want it.
   - Văn bản hành chính is kept in Sheets and Slides.
   - New tests check one name per command, no duplicate command, file order equal to shown order, and the Draw contexts.

## Gates
- Unit tests: 1293 run, 0 failures, 10 skipped (full discover). The targeted tests ran first.
- `g++ -fsyntax-only`, using the existing build tree's headers, passes on the patched `HstRibbonKeyTips.cxx` and `appserv.cxx`.
- `check-access-keys --strict`: 0 problems. The snapshot was regenerated from a fresh tree. It also picks up drift from patches already on
  main (Accessibility groups and others), which is why the diff has about 400 lines. The 3 exception label sets were recased.
  - With `--tree` there is 1 strict problem in starmath `spacingdialog.ui`. I did not touch starmath, so it is most likely pre-existing,
    but I did not run `--tree` on main to confirm.
- `apply-overrides` on that tree: 3564 rows, 0 errors.
- `check-translations --strict` on the overrides: the same 20 errors and 65 warnings as main. The changed jsonl files are clean.
- Also passed: `check-ui-po-runs`, `check-doc-links`, `check-authored-lines`, `build-extensions` with `check-extensions` (and self-test),
  `check-branding`, `check-workflows`, `check-msi-*`.
- `check-templates` cannot run here because `dist/templates` is missing (not related to this change).
- No user-facing text names a Microsoft product.

## Not done / needs you
- **Writer ribbon button** "Đổi số\nthành chữ" (tooltip "Đổi số thành chữ tiếng Việt") is a non-translatable label in
  `sw/uiconfig/swriter/ui/notebookbar.ui` (`btnExtensionHstNumberToWords`, added by `hst-ribbon-extensions-tab.patch`). An l10n override
  cannot change it, so it needs a `.ui` edit by the owner of the ribbon branch. Until then, `help/giao-dien.html` (Phần mở rộng list) and
  `docs/user-guide/labels.md` still describe the Writer ribbon button as "Đổi số thành chữ".
- **Draw** (`sd/uiconfig/sdraw`, off-limits to me): add `<menu:menuitem menu:id=".uno:Menubar" menu:style="text"/>` after `.uno:UIPicker`
  in `menubar/menubar.xml`, and apply the same ≡ edit to `popupmenu/notebookbar.xml`. The `appserv.cxx` guard already covers Draw: the
  item stays hidden until Draw runs a ribbon.
- **Website help mirror** (`website/.../huong-dan`) is not updated. It is synced from the extension help when 1.0.2 is published.
- **Runtime not verified:** Alt+letter and F10 with GTK3 native and VCL menu bars, the check mark on the ≡ item, and Alt+Q finding
  "Thanh trình đơn". `tests/runtime/vietnamese_utilities_dialogs.py` now expects the Writer dialog title "Đọc số thành chữ".

## Unresolved questions
- Should Draw also get the Trợ giúp entries (update check, Báo lỗi)? I added them; drop them if they are unwanted.
