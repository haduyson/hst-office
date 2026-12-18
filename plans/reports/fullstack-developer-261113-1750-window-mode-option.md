# Chế độ cửa sổ cho từng ứng dụng: thẻ hay cửa sổ riêng (HST Office 1.0.2)

## Tóm tắt (tiếng Việt)

- **Đã làm xong:** mỗi ứng dụng (HST Writer, HST Sheets, HST Slides, HST Draw, HST PDF) có lựa chọn riêng, đặt tại **Công cụ ▸ Tùy chọn ▸ HST Office ▸ Chung ▸ Thẻ tài liệu**. Bảng có 5 dòng, mỗi dòng 2 nút chọn: "Gom các tệp vào cùng một cửa sổ (dạng thẻ)" (mặc định, như hiện nay) hoặc "Mỗi tệp một cửa sổ riêng".
- **Tài liệu theo lựa chọn của ứng dụng của nó.** Ví dụ HST Sheets chọn cửa sổ riêng, HST Writer chọn dạng thẻ: mỗi .xlsx mở một cửa sổ riêng, các .docx gom thành thẻ.
- **Ở chế độ cửa sổ riêng:**
  - không có hàng thẻ;
  - "Tách ra cửa sổ mới" bị tắt;
  - không thả thẻ khác vào cửa sổ đó được;
  - sau sự cố, khôi phục lại một cửa sổ cho mỗi tài liệu.
- **Ngoại lệ, cửa sổ HST Office:** tài liệu mở *từ* cửa sổ HST Office luôn là thẻ của cửa sổ đó, bất kể lựa chọn của ứng dụng. "Mở từ cửa sổ HST Office" gồm: Trang bắt đầu, danh sách tài liệu gần đây, nút "+", và Tệp tin ▸ Mở/Mới trong một thẻ của cửa sổ đó.
  - Tệp mở từ bên ngoài (nhấp đúp, biểu tượng HST Writer/Sheets/Slides/PDF, dòng lệnh) thì theo lựa chọn của ứng dụng.
- **Lưu và áp dụng:**
  - Lựa chọn lưu trong hồ sơ người dùng (registry), giữ nguyên sau khi mở lại. Quản trị viên khóa được; trang Tùy chọn hiện biểu tượng ổ khóa.
  - Đổi lựa chọn có hiệu lực ngay với tài liệu mở sau đó.
  - Ô **"Áp dụng cho các cửa sổ đang mở"** tách hoặc gom các cửa sổ đang mở theo từng ứng dụng. Ô này chỉ chạy sau khi đóng hộp thoại Tùy chọn. Tài liệu chưa lưu được giữ nguyên, không mở lại, không đóng.
- **Cách mở trang cài đặt:** thêm Xem ▸ "Thẻ hay cửa sổ riêng..." (Writer/Sheets/Slides/Draw). Alt+Q tìm được với các từ khóa "cửa sổ riêng", "gom thẻ", "tách cửa sổ", "tab".
- **Kiểm thử:**
  - Linux (Xvfb): 15/15 PASS cho hai chế độ × 5 ứng dụng × nhiều cách mở, cả áp dụng khi có tài liệu chưa lưu và khởi động lại. Kiểm tra khôi phục sau sự cố (kill -9): 3/3 PASS.
  - Windows HST5 (phiên console thật): mọi kiểm tra chức năng PASS ở lần chạy thứ nhất, trừ một kiểm tra; nhãn tiếng Việt trên trang Tùy chọn đúng trên bản build mới (prio 45). Chi tiết hai lần chạy ở mục "Windows HST5".
  - Chưa chạy được trên HST4 vì có office của người khác đang chạy.
- **Cần chủ máy quyết:** cửa sổ HST PDF trên Windows chưa có AppUserModelID riêng. Đây là lỗi có từ trước, không do thay đổi này. Xem "Unresolved questions".

## Phase Implementation Report

### Executed Phase
- Phase: per-application window mode option (owner request 13/11/2026 17:50, refined 17:53 and 17:55)
- Branch: `feat/window-mode-option` in /home/wt-window-mode, head 724fd83, pushed.
  - It is based on `origin/fix/error-report-6` @18ba01f, merged in. Their commits were not edited.
  - No CI was run and nothing was pushed to main.
- Status: completed with concerns (HST4 not run; the HST PDF taskbar id is an owner decision)

### Series line
Append this line at the end of the series, after `hst-ui-mode-per-tab.patch`:
```
hst-document-window-modes.patch
```
- A fresh apply on the pristine tarballs (`fresh-apply2.sh`) exits 0.
- The applied tree is byte-identical to the edited tree.
- The patch does not overlap the files of `hst-document-tab-switch-no-flash.patch` or `hst-ui-mode-per-tab.patch`.

### Design decisions
- **Settings:** five booleans, `Office.Common/Misc/DocumentTabsWriter`, `…Calc`, `…Impress`, `…Draw` and `…Pdf`. The default is `true` (tabs).
  - They apply only while the existing `DocumentTabs` option is on. Turning `DocumentTabs` off still gives one window per document everywhere, including the HST Office window.
  - HST Draw has its own setting, as the owner decided at 17:53.
- **Routing rule:** in `chooseGroup` a window takes a new tab only when `takesNewTab()` allows it:
  - An HST Office window always takes it.
  - A module window takes it only when it accepts the module and neither the window's application nor the document's is set to separate windows.
  - For an application set to separate windows, the most recently used window of its module is never reused, so a new window opens.
- **What counts as "opened from HST Office":** the document is not opened from outside (no `private:OpenEvent` Referer), and the active window is an HST Office window, i.e. the window of the Start Center. That covers the Start Center, its recent list, "+", and File ▸ New/Open from one of its tabs.
  - A file or launcher from outside always follows the per-application setting, even while the HST Office window is active.
- **Separate windows and the strip:** a single-tab window of an application set to separate windows shows no strip. Drop-merge into such a window is refused.
- **Mixed cases:** a tab group only ever receives documents of applications set to tabs, except the HST Office window, which receives everything.
- **Apply to the open windows:**
  - It runs from a timer that waits while any modal dialog is up. The Options dialog's Apply button keeps the dialog open; this was a review finding.
  - **Split:** every tab except the kept one moves into its own window through `detach()`, cascaded. The kept tab is the shown one, else a visible one, else the first.
  - **Merge:** the other windows' documents become hidden ("parked") tabs of the window the user works in, else of the window used last.
  - HST Office windows, full-screen windows and a lone Start Center are left as they are.
  - No document is closed, reloaded or saved.
  - The same action is available to scripts as `.uno:DocumentWindowMode` with `ApplyToOpenWindows=true`.
- **Crash restore:** a saved window of an application that is now set to separate windows is restored as one window per document. The first one gets the saved geometry.
- **Discoverability:** View ▸ "Tabs or Separate Windows..." (`.uno:DocumentWindowMode`, label "Thẻ hay cửa sổ riêng...") opens the Options page directly (`OptionsPageID=OFA_TP_MISC`). Alt+Q finds it through the keywords in the bundled extension.
- **No per-module ribbon toggle.** The View menu command and Alt+Q already reach the page from every application.
- **Taskbar identity is unchanged:** module windows keep `HASONTECH.HSTOffice.<Module>` or WM_CLASS `vn.hasontech.hstoffice-<module>`, and HST Office windows keep `Startcenter`. On macOS each window keeps its own tab-group id.

### Files Modified
- `patches/libreoffice/hst-document-window-modes.patch` (new, 1410 lines). It covers:
  - framework: `documenttabgroup.{hxx,cxx}`, `include/framework/documenttabs.hxx`
  - cui: `optgdlg.{hxx,cxx}`, `optgeneralpage.ui`
  - officecfg: `Common.xcs`, `GenericCommands.xcu`
  - the Writer, Calc, Impress and Draw `menubar.xml` files
  - Vietnamese translations: `cui/messages.po`, `officecfg/…/UI.po`
- `patches/libreoffice/series` (+1 line)
- `extensions/hst-vietnamese-tools/FeatureSearch.xcu` (Alt+Q keywords for `.uno:DocumentWindowMode` and `.uno:DetachDocumentTab`)
- `extensions/hst-vietnamese-tools/help/giao-dien.html` (new section "Thẻ hay cửa sổ riêng cho từng ứng dụng"), `README.md` (feature line)
- Tests:
  - `tests/unit/test_document_window_modes.py` (14 tests)
  - Linux GUI checks: `tests/runtime/check-document-window-modes.py` and `check-document-window-modes-recovery.py`
  - Windows check: `check-windows-document-window-modes.py`
  - Helpers: `document_window_modes_helpers.py`, `windows_window_modes_helpers.py`, `pdf_fixture.py`

### Tests Status
- **Unit:** the full suite ran OK (1420 tests, 10 skipped). The new file has 14 tests, all passing. `check-authored-lines` reports 0 failures, and `check-doc-links`, `check-extensions` and `check-branding` all pass.
- **Compile:** `clang++ -fsyntax-only -Wall -Wextra` is clean on `documenttabgroup.cxx` and `optgdlg.cxx`.
  - It ran against `/data/hst-office-build/src/lo`, read-only.
  - It used an overlay of the generated `officecfg/Office/Common.hxx` that adds the five new properties.
- **gla11y** (`gla11y-fresh-tree.sh` on the fresh tree): 0 fatals in every module, cui included.
- **Independent code review:** nothing critical. I fixed:
  - M1: a split could leave a window's last tab hidden.
  - M2: apply could run while the Options dialog was still open.
  - L1, L2, L4, L5.
  - Not fixed: L3, cosmetic. After a restore in separate mode, only the first window of each saved group is brought to the front.
- **Linux build** `q261113-185843-b14e`, `check-document-window-modes.py` on Xvfb: **15/15 PASS**. Evidence is in `window-mode-shots/evidence-linux.json`.
  - Two documents from outside per application: Writer separate gives 2 windows; Sheets tabs gives 1; Slides separate gives 2; Draw tabs gives 1; PDF separate gives 2. The Start Center is kept.
  - In a separate Writer window, File ▸ New opens a new window, and Move to New Window does nothing.
  - HST Office window exception: a new text document becomes its tab although Writer is set to separate.
  - Every mode inverted, then apply: the counts are exactly right (Writer merged, Sheets/Draw split, Slides/PDF merged, HST Office kept). All 11 documents are the same objects, still modified, with their text intact.
  - View ▸ Tabs or Separate Windows opens the Options page.
  - Restart: the first session ended normally, the inverted modes are kept, and HST Sheets now opens separate windows.
- **Linux crash recovery** (`check-document-window-modes-recovery.py`, autosave then kill -9 then recover): **3/3 PASS**.
  - All 4 documents came back with their unsaved content.
  - There was one window per document. The saved two-tab Sheets window was split, because Sheets had been switched to separate before the crash without applying.
- **Windows HST5** (console session of kiemtra, admin-extracted MSI in `C:\hst-test\window-mode\inst`; I checked that no other office was running before each start):
  - **Run 1** (MSI `q261113-225611-7abc`): every functional check passed (two documents from outside per application, the HST Office window exception, apply, data kept, clean quit, restart). The only FAIL was the taskbar check, because of the HST PDF windows: they have no AppUserModelID.
  - The same run showed that every other window had the correct id: Writer×2 `HASONTECH.HSTOffice.Writer`, Sheets `.Calc`, Slides×2 `.Impress`, Draw `.Draw`, HST Office `.Startcenter`. The Windows 11 taskbar shows separate groups for HST Office, Writer, Sheets, Slides and Draw (`win-04-options-page.png`).
  - **Run 2** (priority-45 MSI `q261113-232240-3ca3`, built with the catalogue fix, PDF excluded from the id check): all PASS except the HST Office exception check. That check failed only because another agent's office (hsto10) opened `a.xlsx` on the same desktop during the run and its window was counted. Run 1 passed this check on the same code.
  - **Vietnamese labels verified** on run 2: "Gom các tệp vào cùng một cửa sổ (dạng thẻ)", "Mỗi tệp một cửa sổ riêng" and "Áp dụng cho các cửa sổ đang mở".
- **HST4:** not run. Offices of other users were running in both the console session and kiemtra's session 2 every time I checked (19:4x, 00:4x). I did not touch them.
- **macOS:** not built or run.

### Screenshots (/home/office/plans/reports/window-mode-shots/)
- `04-options-page.png` (Linux) and `win-04-options-page.png` (Windows): the Options page with the five rows, the lock column and the apply box.
- `01-per-application-modes.png`, `02-office-window-exception.png`: separate Writer windows without a strip, and the HST Office window holding two Writer tabs.
- `03-after-apply.png`, `win-02-after-apply.png`: after the modes were inverted and applied.
- `05-after-restart.png`, `win-03-after-restart.png`: a separate Sheets window, no strip.
- `10-before-crash.png`, `11-after-recovery.png`: crash recovery.

### Issues Encountered
- **Force-push denied.** After `fix/error-report-6` moved (18ba01f, `hst-ui-mode-per-tab.patch`), the force-push of my rebase was denied. I merged their head into my branch instead (merge commit 0738e10).
- **Two Windows builds.** The first Windows job failed in `images_breeze.zip` (infrastructure) and was resubmitted. At the coordinator's request, I rebuilt at priority 45 so the Vietnamese catalogues would be fresh.
- **Test finding, applies to the whole repo.** `tests/runtime/check-shortcuts.py`, `check-msoffice-shortcuts.py` and `check-msoffice-save-format.py` set `Office.Impress/Misc/StartWithTemplate`, but that key has no effect. The real key is `Office.Impress/Misc/NewDoc/AutoPilot`.
  - With the wrong key, the modal Slides template chooser stays open and blocks the quit. The next start then shows "Lần trước HST Office bị đóng đột ngột".
  - My checks use the correct key. I did not change the other files because they are outside my ownership.

### Next Steps
- Include `feat/window-mode-option` in the next batch.
- Re-run `check-windows-document-window-modes.py` on HST4 once it is free, and on HST5 when no other agent is using the console desktop.
- Run on macOS: Dock launchers in both modes, native full screen.

### Unresolved questions
1. **HST PDF taskbar id on Windows (owner).** HST PDF windows have no AppUserModelID, in both modes and before this change too. Windows therefore groups them under the executable rather than under HST Office, Writer or Draw.
   - Options: give them `HASONTECH.HSTOffice.Draw`, which groups them with HST Draw, or a new `HASONTECH.HSTOffice.Pdf`. A new id needs a matching Start menu shortcut or ProgID, otherwise pinning does not match.
   - This touches `titlebarupdate.cxx`, which `hst-module-window-groups.patch` owns.
2. **Launcher with a file while only the Start Center is open.** I kept the rule that a launcher or file from outside follows the per-application setting even while the HST Office window is active. A command such as `soffice file.docx` cannot be distinguished from a double-click. Please confirm.

Status: DONE_WITH_CONCERNS
Summary: Five per-application window-mode settings (tabs or separate windows) are implemented in hst-document-window-modes.patch on feat/window-mode-option. They come with the HST Office window exception, apply-to-open-windows without data loss, crash restore, a View menu command, Alt+Q keywords, vi/en strings and help. Linux passed 15/15 plus 3/3 for recovery. On Windows HST5, every functional check passed in run 1 except the HST PDF taskbar-id check, and the Vietnamese labels are verified.
Concerns/Blockers: HST4 was not run (other users' offices were running). HST PDF windows have no taskbar id of their own (pre-existing; owner decision). In Windows run 2, one check failed because another agent's office window was on the shared desktop.

---

## Follow-up 14/11/2026 (coordinator answers 1–4)

Branch `feat/window-mode-option`, head 8351192, pushed. No CI was run and nothing was pushed to main.

### Tóm tắt (tiếng Việt)
- Cửa sổ HST PDF có id thanh tác vụ riêng `HASONTECH.HSTOffice.Pdf` (Linux: `vn.hasontech.hstoffice-pdf`). Tệp .pdf mở từ Explorer dùng cùng id. Không thêm lối tắt Start menu, theo quyết định của điều phối viên.
- Đã gộp `fix/error-report-6` @9ca11b1 và tạo lại patch chế độ cửa sổ trên nền mới. Thay đổi trên nền mới: thẻ trước được ẩn từ một idle.
- Đã sửa khóa Slides sai trong ba kiểm tra.
- Linux 15/15 + 3/3 PASS. HST5 13/13 PASS, chạy có khóa console.

### Changes
1. **HST PDF taskbar identity:** new patch `hst-pdf-app-user-model-id.patch`, appended after `hst-document-window-modes.patch`.
   - **framework `titlebarupdate.cxx`:** a frame whose controller supports `org.hasontech.hstoffice.PdfViewer` gets the application "Pdf". A PDF tab of an HST Office window keeps HST Office's id.
   - **scp2:**
     - New macro `CONDITIONAL_REGISTER_DOC_EXTENSION_APPID`.
     - The `.pdf` ProgID `HSTOffice.Pdf` now has AppUserModelID `HASONTECH.HSTOffice.Pdf`.
     - "Open with" and the registered capabilities stay HST Draw's.
   - **sysui `pdf.desktop`:** `StartupWMClass=vn.hasontech.hstoffice-pdf`.
   - No Start-menu shortcut was added, as the coordinator decided.
   - Unit tests: `tests/unit/test_pdf_app_user_model_id.py`, 4 tests.
2. **Confirmed rule:** a file opened from outside follows the per-application setting even while the HST Office window is active. No code change.
3. **Test key fix:** `check-shortcuts.py`, `check-msoffice-shortcuts.py` and `check-msoffice-save-format.py` now use `Office.Impress/Misc/NewDoc/AutoPilot`. `tests/runtime/check-vba-save-format.py:124` still has the wrong `StartWithTemplate` key; I left it because it was not assigned to me.
4. **Merge of `origin/fix/error-report-6` @9ca11b1 (merge 4e7924f):**
   - Their updated `hst-document-tab-switch-no-flash.patch` changed `documenttabgroup.cxx`: the previous tab is now hidden from a lowest-priority idle.
   - My patch had one rejected hunk, a single line in `shutdown()`. I fixed it and regenerated the patch.
   - `park()` is still synchronous, so merge and split behave the same as before.
   - My Linux check needed one wait: the window count is now checked only after the previous tab has been hidden.

### Verification
- **Static checks:**
  - Fresh apply exits 0 with both patches, and the applied tree equals the edited tree.
  - gla11y: 0 fatals.
  - Unit tests: 1435, all OK.
  - `check-authored-lines`: 0 failures.
  - `clang -fsyntax-only -Wall -Wextra` is clean on `documenttabgroup.cxx`, `optgdlg.cxx` and `titlebarupdate.cxx`.
- **Builds (priority 45):** Linux `q261114-012209-0f50`, Windows `q261114-012210-7847`. The Windows build uses the fixed infra, so the catalogues are fresh.
- **Linux, Xvfb:**
  - `check-document-window-modes.py`: 15/15 PASS.
  - `check-document-window-modes-recovery.py`: 3/3 PASS.
  - Probe: HST PDF windows have WM_CLASS `vn.hasontech.hstoffice-pdf`, and the Start Center has `…-startcenter`.
- **Windows HST5**, console session, run under `C:\hst-test\console-lock.txt` (acquired 02:25, released when done; the coordinator has been told HST5 is free): `check-windows-document-window-modes.py` **13/13 PASS**.
  - Taskbar ids: Writer×2 `.Writer`, Sheets `.Calc`, Slides×2 `.Impress`, Draw `.Draw`, PDF×2 `.Pdf`, HST Office `.Startcenter`.
  - The Options page shows the Vietnamese labels.
  - Evidence: `window-mode-shots/evidence-windows-hst5.json` and `windows-hst5-run4.txt`.
  - Earlier HST5 runs 2 and 3 had foreign windows from other agents on the desktop and are superseded.
- **HST4:** not run. Four `soffice.bin` processes of other users were running (console session 1, and kiemtra's session 2 since 12/11), and I did not touch them.

Status: DONE_WITH_CONCERNS
Summary: Window modes per application, HST PDF's own taskbar identity (Windows id, Linux class, .pdf ProgID) and the template-key test fixes are on feat/window-mode-option, rebased onto fix/error-report-6 @9ca11b1. Linux passed 15/15 + 3/3 and HST5 passed 13/13 under the console lock.
Concerns/Blockers: HST4 was not run (other users' offices were running); macOS was not run; check-vba-save-format.py still has the wrong template key (outside my assignment).

### Addendum 14/11/2026
- `tests/runtime/check-vba-save-format.py:124` now uses `Office.Impress/Misc/NewDoc/AutoPilot` too (commit 270310f, pushed; head 270310f). No `StartWithTemplate` key is left under tests/.
- The HST4 run will happen in batch-5 QA, as the coordinator decided.
