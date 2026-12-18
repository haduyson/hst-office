# Trộn thư (mail merge) UI/UX for Vietnamese users — implementation report

**Latest SHA: ca8ba63** (owner correction: "ông/bà", ông before bà). Before it: ac77ac6 (round 2, the full redesign) and a6c65ba (round 1).

## Verified on the real build of ca8ba63
Build: q261113-155731-2629, `/data/hst-build-queue/out/q261113-155731-2629/HSTOffice_1.0.1_Linux_x86-64.deb`. The package was extracted as built, with nothing of mine copied in.
- **Ribbon strings (AT-SPI):** all 13 Gửi thư labels and the 5 captions are present: Tạo, Bắt đầu trộn thư, Soạn và chèn trường, Xem trước kết quả, Hoàn tất. So are Bản ghi đầu/trước/sau/cuối and "Bản ghi" (`screenshots/24-real-build-ribbon.png`).
- **Greeting defaults (read from the configuration):** female `Kính gửi bà <1>,`, male `Kính gửi ông <1>,`, neutral `Kính gửi ông/bà,; Kính gửi các bạn,; Kính gửi Quý vị,; Xin chào,`. Wizard step 4 shows them (`22-wizard-greeting-fixed.png`).
- **Wizard strings:** the "Exchange Databases" dialog is titled "Đổi cơ sở dữ liệu"; the address-list column is "Danh xưng".
- **Full flow:** all ▾ menus, the address block, the greeting, rules, preview and "Sửa từng văn bản". Merged: "Kính gửi: Bà Trần Thị Bích Ngọc … Kính gửi bà Ngọc, … 12.345.678 - STT 2".

## Owner correction 15:55 ("ông/bà", ông before bà): done in ca8ba63
- Dòng chào: unknown gender gives "Kính gửi ông/bà Ánh,"; no name gives "Kính gửi ông/bà," (was "Kính gửi Quý ông/bà,").
- Address block fallback: "Kính gửi: Ông/Bà …".
- Wizard neutral default: "Kính gửi ông/bà," first.
- The help page and the tests follow; a test fails on any "bà/ông" in the texts.


## Round 2 (owner: the whole redesign ships in 1.0.2)
Everything that round 1 listed as "later" is implemented, tested on the 1.0.2-batch4 .deb, and pushed.
- **▾ menus.** `Controller.xcu` registers `GenericPopupToolbarController` on the HST commands and a Python PopupMenuController (`mail_merge_menu.py`) that fills the menus.
  - Bắt đầu trộn thư ▾: Thư, Phong bì, Nhãn, Thư điện tử, Văn bản thường (bỏ trộn thư), and the full wizard as the last item.
  - Chọn người nhận ▾: Dùng danh sách có sẵn, Nhập danh sách mới, Chọn từ danh bạ.
  - Chèn trường trộn: a split button. ▾ lists the columns, including the computed ones, and ends with "Định dạng trường đang chọn".
  - Quy tắc ▾ and Hoàn tất và trộn ▾ (edit / print / e-mail / PDF / DOCX).
  - Note: unohelper passes the factory arguments to the constructor and never calls `initialize()`; the controller handles that.
- **Nhập danh sách mới.** A list editor with editable columns (Vietnamese defaults) and a form for the selected person. It saves .xlsx or .ods (numbers and dates typed, leading zeros kept) and then uses the new list.
- **Chọn từ danh bạ.** Any registered data source (address book, database), read through SDBC.
- **Khối địa chỉ.** Vietnamese order: "Kính gửi: Ông <Họ và tên>" / chức vụ / đơn vị / địa chỉ. Empty lines are dropped, and no postcode or country is needed. Columns are guessed from the headers and can be changed in the dialog.
- **Dòng chào.** "Kính gửi ông An," (given name) or the full name. The title column wins; otherwise the gender column gives Ông/Bà or Anh/Chị; otherwise the neutral "ông/bà". Opening, ending and capitalisation are options.
- **Quy tắc.** Nếu…Thì…Khác (texts may contain `{Cột}`), Bỏ qua bản ghi nếu (shows how many it skips), Hỏi (asked once before merging), Đặt số thứ tự. Comparisons ignore case and diacritics; numbers and dates compare by value.
- **How it is built.** The address block, the greeting and every rule are computed columns of the staging copy. Multi-line values render as lines in both the preview and the engine output (verified), so the preview and the merged documents always match.
- **Kiểm tra lỗi.** Simulates the merge and lists the problems: missing columns, empty fields per person, invalid e-mail (when the type is e-mail), duplicate file names, and a document without merge fields.
- **Fixed: fields looked empty.** Outside the preview, merge fields showed nothing once the source was connected. That affected round 1 too. They now show `<Cột>`.
- **Full wizard strings** (in `l10n/vi-overrides.jsonl`, because overrides are applied after the patches and would otherwise win):
  - Title: "Danh xưng" in the address list (was "Tuổi tác"); the four other wrong "Tuổi tác" become "Tiêu đề" or "Chức danh".
  - "Dear" becomes "Kính gửi" (was "năm"); "Hi" becomes "Chào".
  - Default greetings: "Kính gửi bà <1>," / "Kính gửi ông <1>," (given name), neutral "Kính gửi Quý ông/bà,".
  - "Đổi cơ sở dữ liệu" (was "Cơ sở dữ liệu Exchange").
  - The captions "Bắt đầu trộn thư" and "Soạn và chèn trường".
  - On a full vi tree with the overrides applied, sw has no "Tuổi tác", "phối thư" or "Cơ sở dữ liệu Exchange" left.
- **Ribbon, regenerated.** It fits next to the banner at 1500 px; earlier versions folded two groups.
  - Tạo is compact (small Phong bì and Chèn nhãn).
  - Bắt đầu trộn thư: Start ▾ (big), Chọn người nhận ▾, Sửa danh sách.
  - Soạn và chèn trường: Chèn trường trộn ▾ (big split), Khối địa chỉ, Dòng chào, Quy tắc ▾, and an icon-only field-shadings button.
  - Xem trước kết quả: Xem trước (big), the arrows, "Bản ghi n / N", Tìm người nhận, Kiểm tra lỗi.
  - Hoàn tất: Hoàn tất và trộn ▾.
- **New and changed ids.** New: `btnHstMMStart`, `btnHstMMAddressBlock`, `btnHstMMGreeting`, `btnHstMMRules`, `btnHstMMCheck`. `btnHstMMWizard` and `btnHstMMFieldFormat` were removed (both are now menu items). All group, caption and existing button ids are kept, including `btnHstEnvelope`, `btnHstLabels` and `btnHstMergeMarks`.
- **Compatibility with feat/ribbon-ux-rework @ 2d25afc**, checked with a trial merge in a scratch worktree:
  - Conflicts are only append-style: the series, the overrides, and the one-line help sidebars.
  - The `labelMailingsStart` override row is now byte-identical to theirs, so that row merges cleanly.
  - The combined series fresh-applies to 0, with my patch last.
  - My generator run on the combined base produces the same hunks, because the rework does not touch the Mailings tab content.
  - Their tests `test_ribbon_ux_writer`, `test_generate_ribbon_priorities`, `test_ribbon_regrow` and `test_feature_search_ux` pass on the merged tree.
- **Tests.**
  - The full `tests/unit` suite passes: 167 files, 1457 tests. The new `test_mail_merge_design.py` has 15 tests.
  - Fresh-apply ends with 0, and the generator `--check` is up to date.
  - `check-authored-lines`: 34 files, 0 failures.
  - `check-extensions`: PASS. `check-access-keys --strict`: 0 problems. `check-doc-links`: ok.
- **Screenshots** in `plans/261113-1215-mail-merge-ux/screenshots/07–23` (ribbon, all menus, list editor, address book, block, greeting, rules, Hỏi prompt, check, fixed wizard). The help page is rewritten with new images.
- **Known engine behaviour.** In the merged output, a paragraph whose only merge field is empty may be left out by the engine (for example "Đơn vị: " for a person without a unit). This is LibreOffice's hiding of empty paragraphs in mail merge.


Branch `feat/mail-merge-ux` (worktree `/home/wt-mail-merge`, base `origin/rc/1.0.2-batch4` d071caa).
Plan, design, mockups and screenshots: `/home/office/plans/261113-1215-mail-merge-ux/`
(`plan.md`, `phase-01..05`, `mockups/01–04`, `audit/` = before, `screenshots/` = after).

## Outcome
The MVP is implemented and verified on the local 1.0.2-batch4 Linux build. A Vietnamese user now runs mail merge
from the Gửi thư tab in four steps: Chọn người nhận → Chèn trường trộn → Xem trước kết quả → Hoàn tất và trộn.
Data sources are connected automatically, and merged values follow vi-VN formatting. The engine is
LibreOffice's own (`com.sun.star.text.MailMerge`), and no C++ change was needed.

## Audit findings (before; screenshots in `audit/`)
1. The tab mixes "Bắt đầu phối thư" with "Trợ lý trộn thư"/"Trộn thư". "Nguồn sổ địa chỉ" and "Nguồn dữ liệu" are database jargon. The record box has no label, and the engine's record buttons stay greyed until the wizard has run. "Email" sends the current document, so it is not a merge. "Đổ bóng trường".
2. Wizard step 1: "Đổi cơ sở dữ liệu", "Nguồn dữ liệu của tài liệu hiện tại chưa được đăng ký".
3. Step 3 uses a Western address block: "<Tuổi tác>" is a mistranslation of *Title* (also in the "Tạo" list dialog). It also expects Tên/Họ, Mã bưu điện and Quốc gia. Vietnamese headers show "< chưa khớp >", and "Tiếp theo" stays disabled until fields are matched.
4. Step 4 greets "Thưa ông <Họ>" (Vietnamese people are addressed by given name) and blocks "Tiếp theo" again.
5. Adding a CSV asks separator, text delimiter and charset ("Hệ thống"). It also leaves `danh-sach00N.odb` files in the home folder.
6. "Cơ sở dữ liệu Exchange" (untranslated) lists "Bibliography". "Trường" opens the generic Fields dialog on the Tài liệu tab, so inserting one column takes 5 clicks.
7. Merged values come out as `1500000` and `07/03/85`, with no way to read amounts in words.
8. The output dialog embeds the data browser and its toolbar. File names come from one column only. A UNO merge without a filter produced `.tmp` files.
9. Phone and CCCD numbers lose their leading zero when a driver types the column as a number.

## Design (summary; details in plan.md, mockups 01–04)
- Gửi thư groups keep the order of the ribbon audit (Tạo, Bắt đầu, Chèn trường, Xem trước, Hoàn tất). Terminology follows the owner decision: "Trộn thư"; record label "Bản ghi".
- The data handling is invisible. The chosen .xlsx/.xls/.ods/.csv is read through a hidden Sheets document. CSV is read as UTF-8 or Windows-1258, NFC-composed, with the separator detected. A typed staging `.ods` holds only the checked recipients, in the chosen order, plus computed "(bằng chữ)"/"(tiền bằng chữ)" and "Tên tệp (HST)" columns. It is registered as data source `HST_TronThu_<id>` under `<profile>/user/hst/mail-merge/<id>/`, and every write uses a new file. The document keeps its settings in the user-defined property `HSTMailMerge` (JSON) and reconnects on another machine.
- Field formats travel in the field itself as a vi-VN number format (`#.##0`, `#.##0,00`, `DD/MM/YYYY`, `"ngày "DD" tháng "MM" năm "YYYY`), so every engine path formats the same way. The two word kinds point at the computed columns.
- Preview writes the formatted record into the fields' `Content`. Undo is locked and the modified flag is preserved, so the wizard is not needed.

| | 1.0.2 MVP (done) | Later |
|---|---|---|
| Recipients | file picker, sheet choice, list dialog with ☑, search without diacritics, sort by column / by given name, select all/none/matches, refresh, change list | Nhập danh sách mới, Chọn từ danh bạ (▾ menu), duplicate check |
| Fields | Chèn trường trộn (dialog by header, 7 formats, live example), Định dạng trường, field shadings | ▾ list in ribbon, Khối địa chỉ, Dòng chào "Kính gửi …", Quy tắc ▾ |
| Preview | Xem trước kết quả toggle, Bản ghi đầu/trước/sau/cuối, "Bản ghi n / N", Tìm người nhận | Kiểm tra lỗi |
| Finish | Sửa từng văn bản, In, PDF / DOCX per person (file-name pattern `{Cột}`, live example, folder), e-mail (engine SMTP settings, PDF attachment option), recipients all / current / range | HTML body editor |
| Start ▾ | Phong bì / Nhãn kept; full wizard kept as "Trình hướng dẫn trộn thư (đầy đủ)" | Bắt đầu trộn thư ▾ (Thư, Phong bì, Nhãn, Thư điện tử, Văn bản thường); fix wizard vi strings |

## What is implemented
Extension `extensions/hst-vietnamese-tools` (all ≤199 lines):
- `python/hst_office/mail_merge_format.py` (kinds, codes, vi rendering), `mail_merge_table.py` (headers, kinds, row keys, Vietnamese sort/search, file names, staging rows), `mail_merge_source.py` (xlsx/xls/ods/csv reader), `mail_merge_store.py` (staging .ods, registration, metadata), `mail_merge_session.py`, `mail_merge_fields.py` (insert / change kind / preview / DOCX adopt), `mail_merge_output.py`, dialogs `mail_merge_recipients_dialog.py`, `mail_merge_insert_dialog.py`, `mail_merge_finish_dialog.py`, `mail_merge_small_dialogs.py`, `mail_merge_commands.py`, `mail_merge_handler.py` (protocol `org.hst.office.mailmerge:`, status: Preview check state, Record label, greyed ends), `mail_merge_texts.py` (vi + en-US, chosen from the UI locale).
- Registration: one line in `python/hst_office_component.py` and one node in `ProtocolHandler.xcu`.
- Help: new `help/tron-thu.html` with three screenshots. It is linked in the "Văn bản" sidebar of every help page, in the index table of contents, and in the prev/next chain after "Trang, in và PDF".

Ribbon: `patches/libreoffice/hst-ribbon-mail-merge.patch` is generated by `scripts/patches/generate-mail-merge-ribbon.py` (+ `mail_merge_ribbon_xml.py`, `--check` supported) from a fresh-applied tree. It changes `sw/uiconfig/swriter/ui/notebookbar.ui` and `translations/source/vi/sw/messages.po`.

### Ribbon ids for the ribbon agent (Gửi thư tab)
Unchanged: `gdMailingsHstCreate` (`btnHstEnvelope`, `btnHstLabels`). These group grids and captions are kept but rewritten: `gdMailingsStart`/`lbMailingsStart`, `gdMailingsHstFields`/`lbMailingsHstFields`, `gdMailingsHstPreview`/`lbMailingsHstPreview`, `gdMailingsFinish`/`lbMailingsFinish`.
- Bắt đầu trộn thư: `bxHstMMRecipients/btnHstMMRecipients` (big, `org.hst.office.mailmerge:Recipients`), `bxHstMMEditRecipients/btnHstMMEditRecipients` (EditRecipients), `bxHstMMWizard/btnHstMMWizard` (Wizard → `.uno:MailMergeWizard`).
- Soạn và chèn trường: `bxHstMMInsertField/btnHstMMInsertField` (big, InsertField), `bxHstMMFieldFormat/btnHstMMFieldFormat` (FieldFormat), `bxHstMergeMarks/btnHstMergeMarks` (`.uno:Marks`, kept id).
- Xem trước kết quả: `bxHstMMPreview/btnHstMMPreview` (big, Preview), row 0 `boxHstMMNav` = `bxHstMMNav` (`btnHstMMFirst/Prev/Next/Last`, icons) + `bxHstMMFind/btnHstMMFind`, row 1 `bxHstMMRecord/btnHstMMRecord` (label set by status: "Bản ghi n / N").
- Hoàn tất: `bxHstMMFinish/btnHstMMFinish` (big, Finish).
- Removed from this tab (still in menus): `bxHstAddressBookSource8`, `bxReferencesViewDataSourceBrowser`, `bxHstMergeField` (.uno:InsertFieldCtrl), `bxHstMergeNav`, `bxHstMergeCurrent`, `bxHstMergeDialog9`, `bxHstSendMail`.
- Strings: new msgctxt `TabbedWriter|btnHstMM*` (+ `btnHstMMRecipientsTip`). Captions now read "Bắt đầu trộn thư", "Soạn và chèn trường", "Xem trước kết quả", "Hoàn tất".
- Not mine, for the ribbon agent: the "Đổ bóng trường" → "Tô nền trường" rename is the global vi label of `.uno:Marks` (officecfg UI.po). `.uno:` buttons always show the command label. KeyTips: the HST commands get auto-assigned letters. Office letters (R, D, I, P, F) would need `HstKeyTipTable.hxx` entries, which is C++.

### Series line (appended at the end)
```
hst-ribbon-mail-merge.patch
```
Fresh-apply `bash /data/hst-agents/scratch-keep/fresh-apply2.sh /home/wt-mail-merge /data/hst-agents/mail-merge/fresh2` → last line `0`.

## Verification
- Unit tests (new): `tests/unit/test_mail_merge_format.py`, `test_mail_merge_table.py`, `test_mail_merge_source_store.py`: 44 tests pass with `test_component_lazy_registration`. Full `tests/unit`: 1442 tests pass.
- Runtime on the extracted 1.0.2-batch4 .deb (Xvfb :161, fresh profiles). The patched `notebookbar.ui`, a `sw.mo` built from the shipped one plus the new strings, and the new extension files were dropped into the test install.
  - Ribbon renders as designed and fits next to the banner at 1500 px (`screenshots/01-ribbon-preview.png`). It is greyed until a list is chosen.
  - Picker → `danh-sach.xlsx`/`.csv` → recipient dialog. Double-click unchecks a row, sort "Theo tên (tiếng Việt)" gives An, Ánh, Đạt, Ngọc, and search "ngoc" finds Ngọc.
  - Insert field → preview "Nguyễn Văn An 1.500.000". "Bản ghi sau" → "Trần Thị Bích Ngọc 12.345.678", label "Bản ghi 2 / 4". Find "anh" → Lê Hoàng Ánh.
  - Finish → PDF per person: `Văn bản - <Họ và tên>.pdf`. With the API: `Giấy mời - {Họ và tên} - {Ngày sinh}` → `Giấy mời - Nguyễn Văn An - 07-03-1985.pdf`, and the unchecked person is skipped. DOCX per person works. "Sửa từng văn bản" opens an untitled document whose text equals the preview (`1.500.000`, `1.500.000,00`, `ngày 07 tháng 03 năm 1985`, `Một triệu năm trăm nghìn đồng chẵn`).
  - E-mail through a local SMTP sink: 2 messages to the Email column, subject "Giấy mời họp", formatted body.
  - Leading zeros: `0901234567` stays text from CSV and xlsx.
  - DOCX round trip: formats were lost by the export (MERGEFIELD without switches). This is fixed on reopen by `adopt` (data source name without spaces, plus the last format per column kept in `HSTMailMerge.kinds`). The preview after reopen shows `1.500.000 07/03/1985`.
- `scripts/check-authored-lines.py --base origin/rc/1.0.2-batch4`: 20 files, 0 failures.
- `scripts/check-extensions.py` on a fresh build of the .oxt: PASS. `scripts/check-doc-links.py`: ok.
- `scripts/l10n/check-access-keys.py --strict` with the committed snapshot: 0 strict problems. With `--tree` the snapshot is reported stale, but that is already true on the base for Calc/Draw/Impress/Writer View. A like-for-like comparison (snapshots generated from the base tree and from base + this patch) gives 89 = 89 problems, so this patch adds none. I did not regenerate the committed snapshot, because that needs the integration tree and would carry other branches' changes.
- `scripts/l10n/check-ui-po-runs.py`: 1 problem, `hst-module-window-groups.patch` `DetachDocumentTab`. It is the same on the base, so it was not introduced here.

## Tests
- Full `tests/unit` (every `test*.py` run as in `scripts/ci-quality.sh`): 166 files, 1442 tests, 0 failures.
- New: 44 tests (formats, table/sort/search/file names/staging, CSV values, cp1258 + NFC, grid → table, metadata, handler status, vi/en text parity, no trailing “…”).

## Concerns / follow-ups
- A real build (S0) is needed to see the vi ribbon strings from the build's own `sw.mo`. My test `sw.mo` was derived from the shipped one.
- DOCX templates: the format switches are not exported. HST restores them on reopen, but other office apps show raw numbers. The help page recommends `.odt` for templates.
- Status listeners create a session per Writer document (reading one user-defined property). That cost is negligible, but it is noted here.
- The full wizard is kept unchanged. Its vi strings ("Tuổi tác", "Cơ sở dữ liệu Exchange", "Thưa ông <Họ>") are a separate .po fix and are listed as later work.
- The scratch test install under `/data/hst-agents/mail-merge` was removed after the run (see cleanup).

## Unresolved questions
1. Mail merge dialog texts follow the UI language (vi/en). The ribbon labels are translatable in the same way, because the tab is core Writer UI. Should they instead be Vietnamese-only like other HST features? The coordinator asked for vi + en-US, so they currently follow the UI language.
2. Should the owner want Office KeyTip letters on the Gửi thư commands, that needs a small C++ table change (ribbon agent).
