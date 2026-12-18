# beta.4: update-check admin lock, dark mode (DSP-04), RV-02, RV-03

Agent: update-lock / dark mode / leftovers. Date: 2026-10-31. All work is pushed to `main`.

## Commits
| SHA | What |
|---|---|
| a8b6e2c | `hst-update-config.patch`: core schema `org.openoffice.Office.HSTUpdate` (+ series) |
| 571fb61 | the extension reads the core settings; ManualCheck; AutoCheck checkbox; policy builder `--xcd`; `docs/UPDATE_ADMIN.md`; `check-update-lock.py` |
| 45a4e33 | RV-02 `hst-template-name-case.patch` |
| 3b4766e | DSP-04: dark-mode colours of the welcome dialog and the ND 30 wizard |
| b9ee0e2 | RV-03 `hst-impress-slide-format.patch` |
| e3250a9 | fixes my slip in b9ee0e2 (see Concerns) |

`update_config.py` and `test_update_config.py` were written by me and committed by the update-now agent in 9bd8205, as coordinated.

## 1. Admin lock of the update check
- **Core schema.** `officecfg/.../Office/HSTUpdate.xcs` is added to `officecfg/files.mk` and to `postprocess` main.xcd.
  - Properties: `AutoCheck`, `ManualCheck` (new: false disables the "Kiểm tra cập nhật…" command and stops all server contact), `CheckIntervalHours` (24, from 1 to 8760), `AllowInstall`, `Channel` (empty, `stable` or `beta`), `LastCheck`, `SkippedVersion` and `LegacyMigrated`.
  - The patch applies to the pristine 26.8.1.1 tarball.
  - `make officecfg postprocess` succeeded, and the schema is in `instdir/share/registry/main.xcd`.
- **`update_config.py`** decides the precedence: core finalized > macOS managed preference > legacy finalized (the old policy `.oxt`) > core value.
  - It copies the old per-user values from `/org.hasontech.hstoffice.UpdateCheck` once, controlled by the `LegacyMigrated` flag.
  - On macOS it reads `/Library/Managed Preferences[/<user>]/vn.hasontech.hstoffice.plist`, dictionary `HSTUpdate`. LibreOffice has no macOS configuration layer, so the extension reads this file itself.
- **Changes to the `update_*.py` files**, made after main gave the go:
  - `update_ui`: settings are read and saved through `update_config`; new `release_info_for()` applies `Channel`.
  - `update_logic`: `check_due(..., interval)`; new `effective_channel()`.
  - `update_job`:
    - the interval comes from `CheckIntervalHours`;
    - `ManualCheck=false` means `:Check` does nothing;
    - `addStatusListener` reports `IsEnabled=False`, so the menu entry is greyed.
  - `update_install`: honours `Channel`.
  - `update_result`: new checkbox "Tự động kiểm tra cập nhật khi khởi động". It is disabled, with the tooltip "Quản trị viên đã khóa…", when `AutoCheck` is locked. The dialog is now 300×86 and the coordinates in `check-update-notify.py` were updated.
  - `dialogs.on_change` now also handles checkboxes.
- **`build-update-policy-oxt.py`**:
  - the `.oxt` now carries both the core lock and the old lock;
  - new options `--no-manual-check` and `--xcd FILE` (writes the `share/registry` file).
- **Docs:**
  - new `docs/UPDATE_ADMIN.md` (Vietnamese) covering the `.xcd` file (Linux/Windows), the HKLM/HKCU `Policies\LibreOffice\org.openoffice.Office.HSTUpdate\<prop>` keys with `Value`/`Final` (`.reg` and PowerShell examples), a macOS `.mobileconfig`, backward compatibility and verification;
  - `UPDATE_CHECK.md` and `PRIVACY.md` now point to it.
  - I verified the Windows key format against `configmgr/source/winreg.cxx`: the key path maps to `/org.openoffice.Office.HSTUpdate`, prop `<name>`.
- **Tests:**
  - Unit tests: `test_update_config` 13/13, `test_update_job` (adds interval and channel cases), `test_update_check` (adds `effective_channel` and the interval).
  - **`tests/runtime/check-update-lock.py` (Linux, finalized `.xcd`): 14/14 PASS.**
    - The values read back as locked, and a user write is refused.
    - `SkippedVersion` and `LastCheck` migrate once from an existing beta.3-style profile.
    - `:Check` reports `IsEnabled=False`, shows no dialog, and no request reaches the server.
    - With only `AutoCheck` locked, the start-up check is silent, the menu check works, and the checkbox is disabled.
  - `check-update-notify.py`: 11/11 PASS. Its policy phase now reads the core path.
  - Screenshots: `tests/output/screenshots-update-lock/03-menu-check-autocheck-locked.png` (disabled checkbox) and `tests/output/screenshots-update-b4/05-menu-new-version.png` (dialog with the checkbox).
- **What does not grey out:**
  - The "Kiểm tra cập nhật…" button on the ribbon tab "Phần mở rộng". Upstream `NotebookBarAddonsMerger` ignores the command state; the click does nothing.
  - I could not screenshot the classic HST menu. Classic-mode Writer currently aborts in `libmergedlo`, with "DTG evt hide" debug output from the tab agent's in-progress build. The status-listener result (`IsEnabled=False`), which is what the classic menu uses, is verified.

## 2. Dark mode (DSP-04)
- **Setup:** Xvfb :84, `GTK_THEME=Adwaita:dark` and `ApplicationAppearance=2`. This works: the dialog background is #353535. The earlier audit got light surfaces because it did not set `GTK_THEME`.
- **Before** (`tests/output/beta4-darkmode/before/`):
  - Welcome dialog: links #0B57D0 and the muted tip #5F6368 were unreadable on the dark background; the logo's dark "HST OFFICE" lettering was nearly invisible.
  - ND 30 wizard: the description #555555 was unreadable; the error colour #C5221F was weak.
  - Readable: CSV import, encoding conversion, the update dialog, the Start Center banner (white card), its buttons and the badge.
- **Fix:** `dialogs.is_dark()` reads the active window's `StyleSettings.DialogColor`, so it works on every OS whenever LibreOffice draws dark.
  - Light/dark palettes: link 0B57D0 / 8AB4F8, muted 5F6368 / BDC1C6, error C5221F / F28B82.
  - The welcome logo sits on a white card in dark mode, as on the Start Center.
  - The light-mode rendering is unchanged (checked in `after-light/welcome-dialog.png`).
- **After:** `tests/output/beta4-darkmode/after/{welcome,nd30}-dialog.png`.
- **Not done:**
  - The macOS runner in dark appearance, because the earlier probe showed `AppleInterfaceStyle=Dark` did not switch the app.
  - The install/progress dialogs of "Cập nhật ngay": they use default colours and have no hard-coded colours.

## 3. Leftovers
- **RV-02 (fixed):**
  - `ja_ott_normal` has the title "Japanese normal" and the key is "Japanese Normal". `SfxDocumentTemplates::ConvertResourceString` now compares with `equalsIgnoreAsciiCase` (`hst-template-name-case.patch`).
  - Built and linked (merged lib, 14:48).
  - The vi Template Manager now shows "Tiếng Nhật thông thường": `tests/output/beta4-darkmode/rv02/dlg-uno_NewDoc.png`. The before state is the audit's `vi-w-templates.png`.
- **RV-03 (fixed defensively; I could not reproduce it):**
  - Six attempts showed "Screen 16:9": en, en with tabs, en after other dialogs, Start Center plus print preview, the audit's own instdir snapshot, and the audit's en profile.
  - Source finding: `SlideBackground` selects the format only from controller notifications.
    - A notification that arrives before `FillPaperSizeEntries` selects in an empty list (`set_active(-1)`, which is blank).
    - Notifications are not repeated while the size stays the same. This fits the audit (blank in all three en captures, orientation filled).
  - Fix: `RequestUpdate()` for orientation, then size, at the end of `Initialize()` (`hst-impress-slide-format.patch`).
  - `libsdlo` built and linked. After the fix it still shows "Screen 16:9" (`rv03/after/format-crop.png`).
  - Codex proposed the same change. I verified the reasoning and the runtime myself.

## Codex
One read-only analysis of RV-02 and RV-03. RV-02 was correct. RV-03 was a hypothesis only, and Codex labelled it as such. All implementation and testing are mine.

## ci-quality (final run: 34 commands, 1 failure)
- The only failure is `apply-patches --check`: "hst-document-tabs.patch is not applied but a later patch is". It comes from the tab agent's in-progress source edits. Not mine.
- Two earlier failures are gone now:
  - the published-manifest unit test (which expected beta.2 while the website manifest said beta.3);
  - the access-keys snapshot check.
- I verified each of my three patches separately: it applies to pristine and reverse-applies on the tree.

## Concerns
- **I broke `main` for about a minute.** b9ee0e2 also staged the language agent's uncommitted `hst-language-selection.patch` line in `series`, while the patch file itself is untracked. e3250a9 removes it. The line is restored in the shared working tree as they had it. Main was told.
- **Disk:** 9.2 GB free, below the 10 GiB rule. My instdir copies are hard links (small).
- The shared instdir changes under me: other agents relink `libmergedlo`/`libfwklo`. My runtime tests used hard-linked copies under `tests/output/{update-lock,beta4-darkmode/inst}`.
- Xvfb :84 is stopped, and none of my soffice processes are left.

## Unresolved questions
- Should the ribbon addon button grey out too? That needs a small vcl patch to `NotebookBarAddonsMerger` / the toolbox status.
- Should macOS dark mode be checked on the owner's M2 (screenshots of the welcome dialog and the ND 30 wizard)?
- RV-03: if the owner ever sees a blank Format again with this build, a profile and the steps are needed.

Status: DONE_WITH_CONCERNS
Summary: The update check is now lockable through a core `.xcd`, the Windows registry or a macOS profile (Linux test 14/14 PASS, docs in Vietnamese). Dark-mode colours of the welcome dialog and the ND 30 wizard are fixed with before/after screenshots. RV-02 is fixed and verified; RV-03 has a defensive fix (not reproducible here).
Concerns: a brief series slip, fixed in e3250a9; the ribbon button does not grey out (upstream); no macOS dark check; disk is below 10 GiB; the only ci-quality failure is the tab agent's apply-patches state.

## Follow-up (owner approved): the ribbon button greys out (commit 4f8a0ef)
- **Root cause:** `sfx2/source/sidebar/ControllerFactory.cxx::CreateToolBoxController` called `pToolBox->EnableItem(nItemId)` unconditionally *after* `xUpdatable->update()`.
  - Built-in dispatches report state asynchronously, so they were unaffected.
  - Our Python protocol handler reports `IsEnabled=false` synchronously inside `addStatusListener`, and that state was overwritten.
- **Fix:** `hst-addon-command-state.patch` enables the item before the first update. It is generic for every sidebar and notebookbar toolbox item, including extension addon items.
  - It applies to pristine and reverse-applies on the tree.
  - sfx2 compiled, and `Library_merged` relinked at 16:55.
  - Only my series line was staged (update-index); the language agent's line stays uncommitted in the tree.
- **`check-update-lock.py`: 16/16 PASS.** New checks:
  - With `ManualCheck` locked off, the ribbon "Kiểm tra cập nhật…" is greyed.
  - With `ManualCheck` allowed, it is enabled.
  - The check is a pixel comparison of the ribbon text row; the screenshots are kept: `tests/output/screenshots-update-lock/01-ribbon-check-disabled.png` and `04-ribbon-check-enabled.png`.
  - The UNO accessibility API cannot be reached over the bridge on the container window.
- `docs/UPDATE_ADMIN.md` now also names the ribbon button.
- **ci-quality: 34 commands, 0 failures.** Xvfb :84 is stopped; no soffice processes are left.
- macOS dark mode is deferred by the owner.
