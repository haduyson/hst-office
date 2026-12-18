# Page Setup ("Thiết lập trang") for 1.0.2: verification, fix, gaps

Branch `fix/page-setup-dialog`, based on `origin/rc/1.0.2-batch5` and pushed, not merged. It has three new patches at the end of `patches/libreoffice/series`, five l10n overrides and new regression checks. Screenshots are in `plans/reports/page-setup-shots/` (`before/`, `after/`, `reference/`).

## Outcome

- **Fixed: Page Setup always opens on the "Trang" tab.** Before the fix, Writer's Page Setup reopened on whichever tab it was last closed on. After a user looked at "Chung" (the organizer), the next ribbon or ↘ launcher click opened on "Chung". This was reproduced on HST4 with batch5 9a2e846. Sheets already opened on "Trang" but listed "Chung" first.
- **Changed: "Chung" (style organizer) is now the last tab in Sheets, as it already was in Writer.** This applies to the page style dialogs only; cell and paragraph style dialogs are unchanged.
- **Changed: Writer's Lề menu now offers Bình thường, Hẹp, Vừa and Rộng.** "Vừa" (Moderate: top and bottom 2.54 cm, left and right 1.91 cm) is new. "Chuẩn" is renamed "Bình thường". The orientation menu "Nằm dọc / Phong cảnh" is renamed "Dọc / Ngang", matching the dialog and Sheets. Sheets' "Thường" is renamed "Bình thường".
- **Fixed: a Windows crash in both Page Setup dialogs.** Closing them over UNO with `XDialog.endExecute()`, as a macro or extension would, killed the office. The cause and the fix are in the "Separate finding" section below.

## Before

| Check (HST4, batch5 9a2e846 MSI, fresh profile, vi UI, en-US Windows locale) | Writer | Sheets |
|---|---|---|
| Ribbon tab | Bố cục: Lề, Hướng giấy, Khổ giấy, Cột, Ngắt, Gạch nối từ, Đánh số dòng, ↘ | Bố trí trang: Lề, Hướng giấy, Khổ giấy, Vùng in, Ngắt trang, Đầu trang và chân trang, Thu phóng, ↘ |
| First open (launcher command) | "Trang" (pos 0) | "Trang" (pos 1) |
| Tab order | Trang, Đầu trang, Chân trang, Cột, Viền, Cước chú, Vùng, Độ trong suốt, **Chung** | **Chung**, Trang, Đầu trang, Chân trang, Trang tính, Viền, Nền |
| Reopen after closing on the last tab | **"Chung"** (bug) | "Trang" |
| Reopen after closing on tab 2 | **"Chân trang"** (bug) | "Trang" |
| Lề dropdown | Hẹp, Chuẩn, Rộng, Đối xứng, Giá trị tùy chỉnh gần nhất, Văn bản hành chính, custom fields, Tùy chọn khác; **no Vừa** | Thường, Rộng, Hẹp, Lề tùy chỉnh |
| Hướng giấy dropdown | **Nằm dọc / Phong cảnh** | Dọc / Ngang |
| Khổ giấy dropdown | A0–A6, B0–B6 (ISO), Phong bì C5, Lá thư, Legal, Thêm tùy chọn | A4, A3, A5, Letter, Legal, Khổ giấy khác |

Shots: `before/writer-ribbon.png`, `before/writer-dropdown-*.png`, `before/writer-dialog-first-*.png` (every tab plus the Lề/Giấy/Bố trí sub-tabs), `before/writer-dialog-reopen-after-last-tab-00-opened.png` (opens on Chung), and the same set for `sheets-*`. The raw tab data is in `before/log.json`.

## Fix (branch `fix/page-setup-dialog`, commits 1b4c504e and 6989282a)

| Patch (appended to series) | What it does |
|---|---|
| `hst-page-setup-opens-on-page.patch` | Writer `basesh.cxx`: when `FN_FORMAT_PAGE_DLG` (`.uno:PageDialog`) is called without a page argument, it uses `"page"`. Callers that name a page (header, footer, columns, area) are unchanged. Sheets `styledlg.cxx`: the page style dialog calls `HstMoveOrganizerToEnd()`, then opens on `"page"`, or on `"organizer"` for a new style. |
| `hst-writer-margin-moderate.patch` | `pagemargincontrol.ui` gets a new `hstmoderate` button after Normal, and the later children are renumbered. `PageMarginControl` gets the handler, a tooltip, and in landscape moves the button after `normalL`. A vi `.po` hunk translates it as "Vừa". gla11y passes. |
| `hst-tabcontrol-disposed-pages.patch` | The `endExecute` crash fix (see "Separate finding" below). `TabControl` now skips disposed pages in `ImplCalculateRequisition` and `ImplPosCurTabPage`. |
| `l10n/vi-overrides.jsonl` (+5 rows) | Writer margins: "Chuẩn" becomes "Bình thường". Writer orientation: "Nằm dọc"/"Phong cảnh" become "Dọc"/"Ngang". Sheets margins: "Thường" becomes "Bình thường". |

The "Bình thường" preset keeps its 2 cm value. That matches a new Writer document on a metric (vi-VN) system (`docdesc.cxx`: 2 cm). The reference suite's Normal is 2.54 cm. I left the value unchanged on purpose; see the gap table.

## After (HST4, MSI q261114-122314-3799, sha256 1ccad8fe…)

| Check | Writer | Sheets |
|---|---|---|
| First open | Trang (pos 0) | Trang (pos 0) |
| Tab order | Trang … Độ trong suốt, Chung (last) | Trang, Đầu trang, Chân trang, Trang tính, Viền, Nền, **Chung** (last) |
| Reopen after closing on the last tab or tab 2 | **Trang** | **Trang** |
| Lề | Hẹp, **Bình thường, Vừa**, Rộng, Đối xứng, Giá trị tùy chỉnh gần nhất, Văn bản hành chính, Tự chọn, Tùy chọn khác | **Bình thường**, Rộng, Hẹp, Lề tùy chỉnh |
| Hướng giấy | **Dọc / Ngang** | Dọc / Ngang |
| `XDialog.endExecute()` on the first, second or last tab | office survives (batch5: crash) | office survives (batch5: crash) |

Shots: `after/dropdowns-montage.png`, `after/writer-*.png`, `after/sheets-*.png`, `after/log.json`.

## Verification

- **Linux** (branch .deb q261114-111724-799c, plus the vcl module build q261114-122315-a297):
  - `check-dialogs-writer.py page-setup margin-presets`: 11/11 ok.
  - `check-dialogs-sheets.py page-setup page-scaling`: 23/23 ok.
  - Negative control on the batch5 .deb: "reopens on the page tab after the organizer" fails with "Chung", and margin-presets fails because `hstmoderate` is missing. So the new checks catch both bugs.
  - Limit: the vcl overlay only shipped a separate `libvcllo.so`, so the Linux run may not have loaded the TabControl change. Linux never reproduced the crash, so Linux only proves the change compiles; the crash fix is verified on Windows.
- **Windows** (HST4, MSI extracted to `D:\hst-test\page-setup`, kiemtra's own session, PrintWindow capture):
  - Before/after matrix as in the tables above.
  - `endExecute` on tabs 1, 2 and last, plus the title-bar X, in both apps: 8/8 cases the office survives. The batch5 build crashed every time.
- **Static checks:**
  - fresh-apply (`fresh-apply2.sh`) last line is 0, and the applied files match the authored ones.
  - `gla11y-fresh-tree.sh`: 0 fatal in every module; ribbon layout 0 broken rules.
  - `check-access-keys.py --strict`: 0 problems.
  - `check-authored-lines.py`: 0 failures.
  - Unit tests `test_patch_series_complete`, `test_vi_*`: OK.
  - `check-ui-po-runs.py` reports 2 failures, both in other patches (`hst-module-window-groups`, `hst-document-window-modes`).
- **New regression checks:**
  - `check-dialogs-writer.py page-setup`: opens on "Trang"; reopens on "Trang" after closing on the organizer; survives `endExecute`.
  - `check-dialogs-writer.py margin-presets` (new): Hẹp, Bình thường, Vừa, Rộng; Vừa applies 1.91/2.54 cm.
  - `check-dialogs-sheets.py page-setup`: opens on "Trang"; organizer last; reopens on "Trang"; survives `endExecute`.
  - `hst_dialog_uitest.end_execute_survives` is the shared helper.

## Separate finding: `XDialog.endExecute()` killed the office on Windows (fixed)

- **Symptom:** On batch5 9a2e846 (Windows only), a macro or extension that closes Writer's `.uno:PageDialog` or Sheets' `.uno:PageFormatDialog` with `XDialog.endExecute()` crashes soffice.bin. WER logs it as KERNELBASE+0x6567c, code 0. Font, Paragraph and Format Cells survive the same call. The Cancel, OK, Escape and title-bar X paths never crashed. Linux (svp) does not reproduce it.
- **Repro:** Start the office with a UNO socket. Create a new document. Dispatch `.uno:PageDialog` (or `.uno:PageFormatDialog` in Sheets) from a thread. Find the dialog's toolkit top window and call `endExecute()`. The office is gone within about 3 seconds.
- **Root cause:** Taken from a WER minidump on HST4, unwound with the modules' `.pdata`:
  - The stack is `SystemWindow::ImplHandleLayoutTimerHdl` → `VclGrid::calculateRequisition` → `TabControl::GetOptimalSize` → `ImplCalculateRequisition` → `vcl::Window::get_preferred_size` on a disposed TabPage, which is an access violation.
  - Page Setup's page tab holds the nested notebook Lề/Giấy/Bố trí (`hstPageTabs`, from hst-dlg-page-setup.patch).
  - When the builder is torn down, that notebook's page windows are disposed before the notebook, and its item list keeps pointing at them.
  - `endExecute` leaves the dialog alive through its UNO peer, so the dialog's pending layout idle measures the dead pages.
- **Fix:** `hst-tabcontrol-disposed-pages.patch`, two guards in vcl `tabctrl.cxx`. It cannot change behaviour for live pages.
- **Harness note:** the earlier HST4 crashes at 10:31–10:40 were my harness closing with `endExecute`; after that I switched to Cancel/OK. The coordinator's `fix/harness-no-blind-keys` (close via WM_CLOSE) is not merged here; this branch needs no further Windows runs.

## Gap table vs the reference suite (not implemented unless marked)

| # | Area | Reference suite | HST Office (after) | Cost |
|---|---|---|---|---|
| 1 | Opens on | Margins (word processor) / Page (spreadsheet) | Trang in both apps | **done** |
| 2 | Organizer tab | none | "Chung", last, page dialogs only | **done** |
| 3 | Margin presets | Normal 2.54, Narrow, Moderate, Wide, Mirrored | + Vừa; Bình thường = 2 cm (HST metric default) | **done**. Making Bình thường 2.54 cm needs an owner decision: the preset would then differ from new Vietnamese documents (2 cm). S. |
| 4 | Orientation labels | Portrait / Landscape | Dọc / Ngang everywhere | **done** |
| 5 | "Apply to: This point forward / This section" | yes | missing | L (page-style split plus page or section break insertion; 2–3 days) |
| 6 | "Set As Default" | yes | missing (feat/set-as-default in progress by another agent) | M |
| 7 | Multiple pages: 2 pages per sheet / Book fold | yes | only mirrored ("Bố trí trang"); brochure lives in the Print dialog | M (1 day; maps to print settings) |
| 8 | Paper source: first page vs other pages | 2 lists | 1 tray list | S–M |
| 9 | Layout: Section start | yes | missing (sections ≠ page styles) | L |
| 10 | Layout: Vertical alignment (Top/Center/Justified/Bottom) | yes | missing in the UI | M (engine has TextVerticalAdjust for DOCX; UI + undo ~1 day) |
| 11 | Headers: different odd/even, first page, distance from edge | on the Layout tab | on the Đầu trang / Chân trang tabs | (placement only) |
| 12 | Sheets "Sheet options" launcher (↘) opens the Sheet tab | yes | opens "Trang tính" | **done** (commit 5aafbe1a) |
| 13 | Sheets Header/Footer preset dropdowns ("Page 1 of ?" …) | yes | on/off + Sửa… | M |
| 14 | Sheets Print area field in the dialog | yes | ribbon "Vùng in" only | S–M |
| 15 | Sheets "Cell errors as" | yes | missing | M |
| 16 | Print quality | yes | driver dialog | n/a |
| 17 | Paper name "Lá thư" for Letter | "Letter" | Writer list says "Lá thư"; Sheets menu says "Letter" | S (l10n override) |
| 18 | Units and default paper follow the OS locale | cm/A4 in the reference's own setup | en-US Windows shows inches and Letter; vi-VN gives cm and A4 | by design; note for testers |

## Follow-up: Sheet Options launcher (commit 5aafbe1a, on top of 6989282a)

Owner decisions: "Bình thường" stays at 2 cm. The Sheets launcher opens the Sheet tab in 1.0.2.

- **Change:** `hst-sheets-sheet-options-launcher.patch`, appended to the series.
  - `scalc.sdi`: `PageFormatDialog` takes an optional `(SfxStringItem Page SID_FORMATPAGE)`, as `ParagraphDialog` and `BorderDialog` already do.
  - `docsh4.cxx`: when that is the only argument, the dialog opens on that tab. Without arguments it still opens on "page". Any other arguments keep the old meaning (no dialog).
  - `notebookbar.ui`: only `btnHstLaunchLayoutSheetOptions` now sends `.uno:PageFormatDialog?Page:string=sheet`. All other launchers are untouched (fix/ribbon-launchers audits those).
- **Checks:**
  - fresh-apply returns 0.
  - gla11y for scalc: 0 fatal; ribbon layout: 0 broken rules.
  - check-authored-lines: 0 failures.
- **Linux** (`--modules sc` overlay q261114-131212-9d31 on the branch .deb):
  - The overlay does not ship `.ui` files. The packaged `notebookbar.ui` was byte-identical to the source before the patch, so I placed the patched one in the test tree by hand.
  - `check-dialogs-sheets.py page-setup page-scaling`: 24/24 ok, including the new "sheet options launcher: asks for the Sheet tab" and "opens on the Sheet tab: 'Trang tính'".
- **Not run:** Windows (nothing here is Windows-specific) and `check-ribbon-hst-commands.py` (needs a gtk3 display).

## Unresolved questions

- None open: "Bình thường" stays 2 cm and gap 12 is done (owner decisions).
- Merge note for feat/set-as-default: both branches edit the end of the page branch of the ctor in `sc/source/ui/styleui/styledlg.cxx`. This branch merges first; they rebase onto it.

Status: DONE
Summary: Page Setup now opens on "Trang" in Writer and Sheets; "Chung" is last; Writer's Lề menu has Bình thường/Hẹp/Vừa/Rộng with Dọc/Ngang orientation; a Windows crash when a macro closes the dialog with endExecute (root-caused from a minidump) is fixed in vcl. Verified on HST4 and Linux, with regression checks.
