# HST Office 1.0.2 trial on HST4: Phiên bản trước, AutoRecovery, banner counts

Date: 2026-11-12, Asia/Saigon. Build: GitHub run 43164717603, main 24696ac (trial MSI), installed on HST4 over 1.0.1.
Tooling: `/home/wt-realwin-102` (origin/test/real-windows, bf8efca). Nothing committed or pushed.

Status: PARTIAL. Install, Writer versions, Sheets/Slides versions, options switch, and the unit tests pass. Khôi phục,
clear-all, AutoRecovery kill-and-recover, banner counts, and realistic save timing are not verified. Manual steps for the
owner are at the end.

## Summary

- The trial installs as an upgrade over 1.0.1 with exit 0. Profile kept.
- Build labelled 1.0.1 (VERSION file says 1.0.1). Bump before publishing.
- Writer versions: 4 saves give 4 versions, newest first, times and stored bytes correct.
- **FAIL, unchanged saves duplicate versions** (run writer10, before the fix merged on main as 17103b2; not re-tested,
  per the owner's note).
- **FAIL, plain-text hang**: a 50 MB .txt never finished loading in Writer (about 21 min, 1262 CPU-s); a 20 MB .txt
  hangs too (owner's report). Separate investigation.
- Headless (separate profile, no desktop): Writer, Calc and Impress version lists and reopen checks pass. Save timing
  with 5 MB text was not completed (see below).
- Not verified: Khôi phục, clear-all, AutoRecovery GUI kill-and-recover, banner counts.

## Access constraints this round

- HST4 was rebooted at about 18:05. The owner is at the Admin console and active there. `kiemtra` is a disconnected
  session with no desktop, so no GUI test could run without touching the owner's session. All checks here ran headless
  in `kiemtra` over SSH, with `-env:UserInstallation=file:///C:/hst-test/tester-profile`.
- Owner's processes (Admin, `swriter.exe` PID 5660 and 2480) were never touched. Processes started at 17:47 that open
  `C:\hst-test\docsign\writer.odt` are not mine and were left alone.

## Results

| # | Check | Result | Evidence |
|---|---|---|---|
| I1 | Upgrade over 1.0.1, default options, log in C:\hst-test | PASS | exit 0, 66 s; `{80DD8759…}` replaced by `{651EAC8D…}`; `C:\hst-test\install\install-102.log` |
| I2 | Profile kept | PASS | registrymodifications.xcu sha256 `8F2D471B…`, 702 items, unchanged |
| S1 | Writer smoke, 3 starts (GUI, earlier run) | PASS | ooLocale vi, UILocale vi, SymbolStyle auto; first window 11.8 s then 1.8 to 2.5 s; 3 clean closes |
| W1–W4 | Four saves with edits: count, newest first, copy text, times | PASS | counts 4; copies hold the earlier texts; time gaps under 0.1 s |
| W5 | Dialog opens, list in local time newest first | PASS (screenshot) | `vt-writer-dialog-list-1.png` (local scratch) |
| W7/W8 | Mở xem read-only copy, file unchanged | PASS once (screenshot) | run writer8 shows `(bản 12-11-2026 16.58.27) (chỉ đọc)` with the newest text; file sha unchanged |
| W9–W11 | Khôi phục restores, current kept as version | NOT VERIFIED | no keystroke or message path reached the button in this session |
| W12 | Unchanged re-saves add no version | FAIL on 24696ac | writer10: 2 versions added, same size, different SHA-256; merged fix 17103b2 not re-tested |
| W13/W14 | Unsaved and empty-state messages | screenshots only | not reviewed |
| O0 | Tùy chọn page opens | PASS (screenshot) | `vt-options-page` |
| O1/O2 | Enabled off: no version; on: version | PASS | count 1 → 1, then 1 → 2 (config key, not the checkbox) |
| O3 | Clear-all | NOT RUN | needs GUI |
| C1 | Calc, 2 saves: 2 versions; reopens with latest edit | PASS (headless, 18:1x) | `H-calc` checks |
| P1 | Impress, same | PASS (headless) | `H-impress` checks |
| P1 GUI | Sheets and Slides dialog (GUI, earlier) | PASS for counts | dialog-step bug fixed afterwards |
| Z1 | Save timing, up to 5 MB | NOT VALID | see below |
| R1 | AutoRecovery configuration | PASS | TimeIntervall 3, UserAutoSaveEnabled false |
| R2 | Untitled edit written to backup after 3 min | FAIL (headless, inconclusive) | no backup for the untitled document after 200 s; only older files present |
| R3–R6 | Kill, restart, Document Recovery dialog | NOT RUN | depends on R2 |
| B1/B2 | Banner counts, visible vs minimized | NOT RUN | needs the UI banner |
| U | Unit tests on build snapshot: version store and capture | PASS | 52 tests |
| U | Unit tests on build snapshot: banner impressions | PASS | 38 tests |

### Save timing (Z1), why it is not valid

- The 1 MB test wrote a 10 KB `.docx`, because repeated filler text compresses almost completely. Real size needs
  varied text.
- Building a 5 MB document through UNO with about 75,000 single-line inserts ran for more than 25 minutes, with
  1293 CPU-s and 2.4 GB working set, and produced no timings. The test was stopped. This is also a performance concern
  to look at, separate from the save-time question.

## Bugs

1. **Plain-text load hang in Writer** (50 MB and 20 MB .txt, GUI, Writer 1.0.2 trial). Separate investigation.
2. **Duplicate versions on unchanged save** (docx/xlsx/pptx). Cause: each save changes the file bytes (timestamps), so
   the byte-level SHA-256 never matches. Fix merged as 17103b2 on main; not in the installed build.
3. **Build label**: the trial reads 1.0.1.10000 (VERSION file).
4. **AutoRecovery untitled document** not written to backup after 3 minutes (headless). Needs confirmation in the GUI
   before this is a bug.

## Manual steps for the owner (not run by the tester)

Prepared document: `D:\hst-test\docs\manual-khoi-phuc.docx`. Its versions are in the tester profile
(`C:\hst-test\tester-profile`), so open it with that profile, not with the normal profile.

**Khôi phục (3 versions):**
1. Mở cmd, then run:
   `"C:\Program Files\HSTOffice\program\soffice.exe" -env:UserInstallation=file:///C:/hst-test/tester-profile --writer "D:\hst-test\docs\manual-khoi-phuc.docx"`
2. Chọn Tệp tin ▸ Phiên bản trước. Xác nhận có 3 bản, mới nhất ở trên, giờ đúng.
3. Chọn bản cũ nhất, bấm **Khôi phục**, rồi **Khôi phục bản này**. Tài liệu phải mở lại với nội dung "Phiên bản 1".
4. Mở lại Phiên bản trước: bản hiện tại (Phiên bản 4) phải có trong danh sách.

**Xóa toàn bộ (O3):** Công cụ ▸ Tùy chọn ▸ HST Office ▸ Phiên bản trước ▸ **Xóa toàn bộ phiên bản đã lưu** ▸ Xóa. Chỉ làm
trong hồ sơ thử nghiệm đã nêu ở trên.

**AutoRecovery:** mở tài liệu mới, gõ một dòng, không lưu, chờ hơn 3 phút, rồi tắt tiến trình soffice của chính
bạn. Mở lại HST Office: hộp thoại "Khôi phục tài liệu" phải hiện ra.

**Banner:** đếm trong `%APPDATA%\HSTOffice\4\user\hst-banners\impressions.json`. Xem một banner ít nhất 1 giây, rồi
đóng. Thu nhỏ cửa sổ rồi đợi: số không được tăng.

## Next steps

1. Fix the plain-text hang (separate investigation).
2. Bump the version to 1.0.2 and rebuild, then re-run W12 on the merged fix 17103b2.
3. Run the GUI checks (Khôi phục, AutoRecovery, banner, clear-all) when the owner is away from the console, in the
   tester profile.
4. Re-run save timing with varied text and documents up to 5 MB, and look at the UNO build cost.

## Unresolved questions

1. Is the headless AutoRecovery miss a real bug or a headless limitation? Needs the GUI result.
2. Does the owner want the GUI checks scheduled for a time when the console is idle?
3. Should unchanged-save capture be disabled outright (not only deduplicated)?
