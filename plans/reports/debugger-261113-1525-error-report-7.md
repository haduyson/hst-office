# Error report HSTO-000007: "Văn bản hành chính" shows an error dialog and does nothing

## Tóm tắt (tiếng Việt)

- **Nguyên nhân (đã chứng minh, tái hiện đúng traceback):** khi người dùng đang **chọn hình ảnh, khung, hình vẽ, chọn nhiều ô của bảng, hoặc đang gõ ghi chú**, lệnh NĐ30 gọi `view_cursor.getText()`; LibreOffice ném `RuntimeException: no text selection` (SwXTextViewCursor::IsTextSelection). Bộ điều phối HST bắt lỗi rồi hiện nguyên văn tên lỗi trong hộp thoại; không chèn gì.
- **Giả thuyết ban đầu "con trỏ trong ô bảng" là sai một nửa:** con trỏ thường trong ô bảng KHÔNG ném lỗi (chỉ bị từ chối "not-body-text" với thông báo rõ); chỉ khi **chọn nhiều ô** (chế độ bảng) mới ném lỗi.
- **Sửa:** helper chung `writer_selection.py` đọc vùng chọn qua `controller.getSelection()` + thuộc tính view cursor (không bao giờ ném). NĐ30: con trỏ/ô chọn trong bảng của thân văn bản → **chèn ngay sau bảng** và báo cho người dùng; hình/khung/hình vẽ/ghi chú, khung, đầu/chân trang, chú thích, phần được bảo vệ, tài liệu chỉ đọc → từ chối kèm hướng dẫn tiếng Việt. Chuyển mã TCVN3/VNI và Đọc số thành chữ dùng cùng helper. Lỗi bất ngờ của mọi lệnh HST: ghi nhật ký, hiện thông báo tiếng Việt thân thiện thay cho tên ngoại lệ.
- **Thêm (yêu cầu HSTO-000008):** tuỳ chọn "Đường kẻ dưới tên cơ quan" (1/3, 2/5 mặc định, 1/2, bằng dòng chữ phía trên, tự nhập mm), cảnh báo nhẹ ngoài 1/3–1/2, ghi nhớ theo người dùng, hiện trong xem trước.
- **Kiểm tra:** unit 1425 OK; runtime Linux 112/112 (18 tình huống) + 26/26 đo đường kẻ trong PDF; Windows HST4 bản MSI thật, giao diện thật: 112/112; fresh-apply 0; check-authored-lines 0.
- Nhánh `fix/error-report-7` đã push (5 commit, gồm sửa `check-deb-install.sh` không còn tắt mọi office trên máy). Windows (MSI thật, giao diện thật, HST4): 112/112 gồm cả tình huống đang gõ ghi chú. Màn hình nhỏ (1366×768, tỉ lệ 125 %): phần nhập liệu của hộp thoại nay cuộn được, nút Chèn/Hủy và các ô chọn luôn hiện; Tab/Shift+Tab đi tới mọi ô. Bộ chạy kiểm tra giao diện thật trên Windows đã đưa vào `tests/runtime`.

## Root cause (evidence chain)

1. User log: `ERROR dispatch Nd30Wizard: RuntimeException: no text selection` at `nd30_writer.py:25 check_insertion_point → view_cursor.getText()` (via `actions.py` nd30_wizard), twice.
2. Upstream `sw/source/uibase/uno/unotxvw.cxx` `SwXTextViewCursor::getText()` → `IsTextSelection(false)` → throws unless `SelectionType::Text|NumberList` is set and `TableCell` is not. `SwWrtShell::GetSelectionType()` (`sw/source/uibase/wrtsh/wrtsh1.cxx`) sets `TableCell` only in table mode (`IsTableMode()`, i.e. several cells selected) and returns no Text bit for selected frames/graphics/OLE, drawing objects, or an active comment (`SelectionType::PostIt`). `getPropertyValue` has no such check; `getString()` returns "" silently.
3. Reproduced on the 1.0.2 batch4 build (`rc_1.0.2-batch4-d071caad9a` deb, Xvfb :173), old code, 17 scenarios:

| Scenario | getSelection() | 1.0.1 check_insertion_point |
|---|---|---|
| cursor in body / table cell / nested cell / cell text selected | SwXTextRanges | [] / not-body-text / … (no exception) |
| **cells selected** | SwXTextTableCursor | **RuntimeException: no text selection** |
| **picture selected** | SwXTextGraphicObject | **RuntimeException** |
| **shape selected** | SvxShapeCollection | **RuntimeException** |
| **frame selected** | SwXTextFrame | **RuntimeException** |
| **comment being edited** | None | **RuntimeException** |
| header / footer / footnote / inside frame | SwXTextRanges | not-body-text |
| protected section | SwXTextRanges | [] → **wizard writes into the protected section** (UNO ignores protection; second latent bug) |

4. End-to-end through the real in-office dispatcher (old build): HST log shows exactly the user's pair `ERROR dispatch Nd30Wizard: … no text selection` + `WARNING command: com.sun.star.uno.RuntimeException: no text selection` (the text the user saw). With the fix overlaid: `WARNING command: Đang chọn hình ảnh, khung, hình vẽ hoặc ghi chú. Hãy bấm vào một đoạn văn bản thường…`, no ERROR; cells-selected opens the wizard.

Eliminated: a plain cursor in a table cell (no exception, proven); multi-selection of text (getText works; "selection" blocker); header/footer/footnote (proper blocker).

Most likely user trigger (from the log alone, cannot be pinned): a selected picture/text box (Quốc huy, logo, docx text box = shape) or selected cells of the header table. Both are covered.

## Fix (commit aba9028)

- `hst_office/writer_selection.py` (new, shared): `selection(controller)` → TEXT/CELLS/OBJECT by service; `single_text_range`; `cursor_property` (view cursor properties only); `body_table` (finds the main-text table holding a cell by walking the body: `SwXTextTable.getAnchor().getText()` is None over the bridge, proven); `protected` (section + parent sections).
- `hst_office/nd30_insertion.py` (new): `insertion_point(doc, controller)` → reasons + body table; `after_table` inserts an empty paragraph after the outermost table (inside the undo step). New reasons `not-text-cursor`, `protected-cursor`.
- `nd30_writer.py`: `check_insertion_point` removed; `insert_layout` uses `nd30_insertion`; returns `afterTable`; copy/prepend flows unchanged.
- `actions.py`: pre-check via controller; success note adds "Văn bản được chèn ngay sau bảng chứa con trỏ." `encoding_writer.check_selection(doc, controller)` and `number_words_action._writer` use the helper (a selected shape was treated as text: `ShapeCollection` has `getCount`).
- `dispatch.py`: unexpected exceptions → traceback in log, user sees `common.unexpected` (Vietnamese, no exception name).
- Audit: every `getViewCursor`/`getSelection` use in the package checked. Calc commands already classify by service (safe). `nd30_page`/`nd30_duplex`/`dispatch._duplex_state` read only `PageStyleName` (property, safe in every mode).
- Locales vi/en, `docs/EXTENSION_CONTRACT.md`, `help/nd30.html` updated. No product names of the other office suite in user text.

## Scope addition: agency rule length (HSTO-000008, commit e258c24)

- Wizard row "Đường kẻ dưới tên cơ quan": 1/3, 2/5 (default = previous `agencyFraction` 0.4), 1/2 of the **longest wrapped line** of the agency name, "Bằng dòng chữ phía trên" (parent-agency line; without one, the name's own line), "Tự nhập (mm)" (min 5 mm, clamped to the cell). Outside 1/3–1/2 → muted note under the preview, insert still allowed. Invalid mm → red error, OK disabled. Disabled for Party forms (no agency rule).
- Wiring: field `_agencyRule` → `nd30_heading.agency_cell` → `nd30_rule_length.agency_rule_mm` (uses `nd30_metrics.widest_line_mm`); preview draws it automatically. Remembered per user: `nd30.xcs` `/org.hasontech.hstoffice.Nd30/AgencyRule`, `nd30_prefs.py` (damaged/missing → 2/5, never blocks the wizard).
- Strings: vi.json + en.json (wizard strings are Vietnamese in every UI language; `test_hst_menu_visibility` enforces en==vi for `nd30`). Help `nd30.html` new section.
- Title (trích yếu) rule option: not added (optional item; `titleFraction` unchanged).
- Verified: unit `test_nd30_agency_rule.py` (fractions, multi-line and explicit line breaks, parent line, mm clamp, range note, prefs, wizard row/preview/accept). Runtime `check-nd30-agency-rule.py` (PDF measurement, real build): 26/26: 1/3 = 19.05 mm, 2/5 = 22.85, 1/2 = 28.59, parent 54.91, mm:30 = 29.93, mm:400 → 62.59 (cell 62.7); all centred under the text within 1 mm and inside the cell. Schema registered from the bundled extension on a fresh profile; choice survives a restart; damaged value normalised.

## Small screens: scrolling wizard form (commits fcf37f7, 258c123)

- Problem (measured): at 1366×768 with 125 % scaling the taskbar-free work area is 1366×708 px (HST5, `SPI_GETWORKAREA`); the full wizard was ≈ 874 px and the compact one ≈ 919 px (≈ 876 px before the rule row), so OK/Cancel were off screen.
- Second cause found while verifying: `Toolkit.getWorkArea()` returns the **whole display**, taskbar included (`VCLXToolkit::getWorkArea` = `Application::GetScreenPosSizePixel`), and the window title bar was not counted, so HST dialogs could be sized under the taskbar. New `screen_work_area.py`: `SPI_GETWORKAREA` on Windows, display minus a 64 px panel margin elsewhere, plus 48 px for frame and title bar. Used by `dialogs.Dialog._exceeds_screen` (all HST dialogs with an oversize fallback) and the scroll band.
- VCL scrolls only a whole dialog or a tab page (`toolkit/source/awt/vclxcontainer.cxx`), which would scroll the buttons away too. `wizard_scroll_band.py` (new, generic): when the compact layout is still too tall, the form fields scroll in a band under a vertical scroll bar; check boxes, note and OK/Cancel move up and stay fixed; the dialog is cut to the work area. Controls show only while wholly inside the band (VCL does not clip siblings). Keyboard: a focused field scrolls to the middle of the band; focus on the first fixed control scrolls the band to its end, on Cancel to its start, so Tab and Shift+Tab reach every field (measured on Linux: forward 0→123 then wraps to 0; backward wraps to 123 and climbs). The scroll bar is not a Tab stop. Mouse wheel scrolls only over the scroll bar.
- Verified:
  - **HST5, real console session switched to 1366×768 at 125 % (restored afterwards: 1920×1080, DPI 96 verified), rebuilt MSI 258c123 (`q261114-003256-9e80`, current translations):** `check-nd30-wizard-fit.py` 10/10; work area 1366×708; dialog 775×660 px client, window rect (128, 1)–(921, 708), i.e. title bar included it ends exactly at the taskbar; compact + scrolling; every field scrolls into view. Screenshot: `/data/hst-agents/hsto7/out/hst5-125/wizard.png`.
  - Linux Xvfb 1366×768 + `GDK_DPI_SCALE=1.25`: dialog 891×656 px in a 1366×704 work area, all PASS (`out/fit2/wizard.png`; scrolled view `out/dlg3/wizard-scrolled.png`).
  - HST4 (disconnected session, forced small): all PASS (`out/up-fit/windows-scrolling.png`).
  - Unit: `test_wizard_scroll_band.py` (6), `test_screen_work_area.py` (3).

## Windows real-UI tooling upstreamed (commit db58391)

- `tests/runtime/hst_gui_windows.py`: `hst_gui.Office` for Windows over `windows_gui.WinOffice` (settles the bundled-extension sync before seeding; headless or real UI).
- `tests/runtime/run-check-windows.py`: runs any hst_gui-based check on Windows (`--ui`; stall report = Python stacks + this office's open windows).
- `tests/runtime/windows-own-session-task.ps1`: runs a command in the calling user's own (possibly disconnected) session via a temporary scheduled task; never another user's session; no host names or credentials.
- `tests/runtime/check-nd30-wizard-fit.py`: fit / buttons-in-view / every field reachable, Linux and Windows.
- `check-nd30-wizard-fit.py` captures only the wizard window (PrintWindow), never the rest of the desktop (a whole-desktop capture recorded other open windows; removed and deleted).
- HST4 with the upstreamed runner, real UI, rebuilt MSI 258c123: `check-nd30-insertion-point.py` 112/112 incl. comment editing.

## Verification

| Check | Result |
|---|---|
| `tests/unit` (full) | 1425 OK, 10 skipped |
| `scripts/check-authored-lines.py` | 0 failures (102 files) |
| `fresh-apply2.sh /home/wt-hsto7 …` | apply exit 0, check 0 |
| `tests/runtime/check-nd30-insertion-point.py` (Linux, deb + overlay) | 112/112 PASS (run 6) |
| **Real Linux deb of cb39f4d (`q261113-211216-61e2`)**: insertion-point check / agency-rule PDF check / remembered choice | **112/112, 26/26, choice kept across restart (no overlay, no tracebacks)** |
| **Final Linux deb 258c123 (`q261114-003255-7ecd`)**: insertion-point / agency-rule / wizard fit at 1366×768 + 1.25 scale | **112/112, 26/26, fit PASS** |
| **Final Windows MSI 258c123 (`q261114-003256-9e80`)**: HST4 real UI insertion-point; HST5 console at real 1366×768 / 125 % wizard fit | **112/112 incl. comment editing; 10/10** |
| `tests/runtime/check-nd30-agency-rule.py` (Linux) | 26/26 PASS |
| HST4 Windows 11 (MSI admin-extract `D:\hst-test\hsto7\batch4`, headless, SSH session, port 2317) | 108 PASS; only `comment_editing` fails: headless cannot open the comment editor, so that scenario never reaches comment mode (passes on Linux) |
| End-to-end dispatcher (in-office code) | old: user's exact log lines; new: friendly Vietnamese text, no ERROR |
| **HST4 Windows 11, real MSI of cb39f4d (`q261113-211217-155c`), real UI** in kiemtra's own disconnected session (scheduled task; console/admin untouched), synthetic docs | **112/112 PASS incl. comment editing** |
| Wizard on Windows (real MSI, 96 DPI, 1920×1080 virtual screen) | full layout 570×330 units = 1156×699 px; compact (forced oversize path) 304×348 units = 624×735 px; new row renders in both (`/data/hst-agents/hsto7/out/win-real-wizard.png`, `win-real-compact.png`; preview pane looks empty only in the PrintWindow capture, its model holds 573 chars) |
| Wizard on Linux, Xvfb 1366×768 | full layout 1283×743 px, fits, not compact (`/data/hst-agents/hsto7/out/dlg2/wizard-1366x768.png`) |

Unit tests added: `tests/unit/test_writer_selection.py` (+ `writer_selection_fakes.py`, view cursor fake throws like the real one), `test_nd30_agency_rule.py`, dispatcher friendly-text assertion in `test_dispatch_no_document.py`; dialog fakes in `test_nd30_wizard_model_order.py` / `test_dialogs_fit_edits.py` learned drop-downs.

## Timeline (Asia/Saigon, 2026-11-13)

- 15:25 worktree `/home/wt-hsto7` from `origin/rc/1.0.2-batch4` (d071caa); deb extracted to `/data/hst-agents/hsto7/root`.
- 16:00 reproduction: 5 scenarios throw the user's exception; protected-section write found.
- 16:30–16:50 fix + runtime check; table anchor `getText()` None found and worked around.
- 17:05 commits aba9028, e258c24 pushed; Linux build `q261113-170627-5a29` queued.
- 17:10–17:45 Windows HST4 run; end-to-end dispatcher logs; schema/prefs persistence.
- cb39f4d harness hardening (close retry on clipboard-query veto).

## Draft reply to the user (for the owner)

> Chào anh/chị,
>
> Cảm ơn anh/chị đã gửi báo lỗi. HASON TECH đã tìm ra nguyên nhân: lệnh **Văn bản hành chính** báo lỗi khi trong tài liệu đang **chọn một hình ảnh, khung chữ, hình vẽ, chọn nhiều ô của bảng, hoặc đang gõ ghi chú**. Lỗi này sẽ được sửa trong HST Office 1.0.2: khi con trỏ nằm trong bảng (ví dụ bảng tên cơ quan – quốc hiệu ở đầu văn bản), văn bản sẽ được chèn ngay sau bảng; các trường hợp khác sẽ có hướng dẫn rõ ràng bằng tiếng Việt.
>
> Trong lúc chờ bản 1.0.2, anh/chị vui lòng: **bấm chuột vào một đoạn văn bản thường, nằm ngoài bảng và không chọn hình hay khung nào** (để con trỏ nhấp nháy ở đó), rồi chọn lại **Công cụ → Văn bản hành chính**. Nếu tài liệu chỉ có bảng ở đầu, hãy đặt con trỏ ở dòng trống ngay bên dưới bảng.
>
> Bản 1.0.2 cũng bổ sung tuỳ chọn độ dài đường kẻ dưới tên cơ quan (1/3, 2/5, 1/2 dòng chữ hoặc tự nhập mm).
>
> Trân trọng,
> HASON TECH

## Recurrence prevention

- Shared helper for all Writer selection probing; unit fakes throw like the real view cursor, so a new `view_cursor.getText()` in a command fails tests.
- Dispatcher never shows exception names to users; traceback stays in `hst-office.log`.
- Monitoring gap: error reports carry only the exception; consider logging the selection kind (`writer_selection.selection` result, no document text) with command failures.

## Concerns

- **Cross-agent harness hazard (fixed, aecb5f8):** `tests/runtime/check-deb-install.sh` ran `pkill -x soffice.bin` **machine-wide** (lines 155, 160); it killed my office mid-run three times ("Binary URP bridge disposed", no crash record). Now `pgrep/pkill -u tester -x soffice.bin` (its offices run as `tester`).
- Windows harness lesson: on Windows `soffice.exe` returns before `soffice.bin` writes the profile and `--terminate_after_init` leaves the bundled-extension sync open, so seeded values (welcome shown, default-apps question) were dropped and the modal welcome blocked `close()`; settle with `soffice.bin --convert-to` runs first (scratch driver `/data/hst-agents/hsto7/win/win_office.py`).
- Final builds (258c123; later commits 9b11226 and the DPI-awareness one touch only `tests/runtime`): Linux `q261114-003255-7ecd`, Windows `q261114-003256-9e80` (the earlier Windows build of db58391 was invalidated for stale translations; functional results stood).
- Two Linux insertion-point runs on the final deb stalled under heavy build load (one hit the 1100 s timeout after 12 PASS, one sat after 5 PASS with no stack captured); the rerun with stack dumps passed 112/112 in ~8 min. No product error was seen; a hang in the harness under load is not excluded.
- HST dialogs did not appear on bare Xvfb when the command is dispatched remotely or from the feature search (old and new code alike), so no wizard screenshot; `check-nd30-entry.py` also cannot find the Home-tab button at 1600 px here. Behaviour verified through the HST log and UNO.
- **Screen fit (before fcf37f7, measured on HST4, scaled):** 1366×768 at 100 %: full layout 699 px ≤ ~720 px work area → fits (was 665 px). **1366×768 at 125 %: does not fit, and did not before this change**: full ≈ 874 px, compact ≈ 919 px (was ≈ 876 px) vs ≈ 708 px work area (768 − 60 px taskbar). The compact layout only drops the preview column, so its height alone already exceeded small 125 % screens; the new row adds ≈ 25 px there. Fixed by the scrolling form (fcf37f7), see above. HST4's only interactive session for tests (kiemtra) is disconnected at 1920×1080, so 1366×768 itself could not be set; numbers are measured px × 1.25.

## Unresolved questions

- Which exact selection the user had (picture/text box vs selected header cells) is not in the log; both are fixed.
- Trích yếu rule option skipped per coordinator.
