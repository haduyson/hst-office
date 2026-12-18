# Module windows and tab detach: implementation report

## Phase Implementation Report

### Executed Phase
- Phase: 1 (module window groups and tab detach)
- Plan: /home/office/plans/261112-1805-module-windows/plan.md
- Branch/worktree: `feat/module-windows` in /home/wt-module-windows (head be06445, pushed; not merged)
- Status: completed with concerns (Windows and macOS not run; the last two fixes are not yet GUI-verified)

### Series line
Append on main, after every existing line:
```
hst-module-window-groups.patch
```
The branch already has this line as the last entry of `patches/libreoffice/series`. The fresh-apply check on the pristine tarballs ends with 0.

### Files
- `patches/libreoffice/hst-module-window-groups.patch` (new). It covers:
  - framework: `documenttabgroup.{hxx,cxx}`, `documenttabbar.{hxx,cxx}`, `include/framework/documenttabs.hxx`, `loadenv.cxx`, `dispatchprovider.cxx`, `titlebarupdate.{hxx,cxx}`, `strings.hrc`
  - officecfg: `GenericCommands.xcu`
  - desktop: `app.cxx` (Appear event)
  - vcl: `syswin.cxx`, `salframe.hxx`, `osx/salframe.{h,cxx}`
  - Vietnamese translations: `framework/messages.po`, `UI.po` (the entry sits in the contiguous GenericCommands run)
- `tests/unit/test_module_window_groups.py` (new, 125 lines)
- `tests/runtime/check-module-windows.py` (new, 194 lines, runs under Xvfb)
- `README.md` (feature line) and `extensions/hst-vietnamese-tools/help/giao-dien.html` (new section "Cửa sổ và thẻ tài liệu")

### Design summary
Several tab groups now exist. Each group has a kind: `office`, which accepts any document, or a module key (`writer`, `calc`, `impress`, `draw`, `pdf`, or another module id).
- **Where a document comes from.** The origin is the Referer `private:OpenEvent`. DispatchWatcher already sets it on every command-line and IPC request: the `--writer/--calc/--impress` launchers, Windows shortcuts and open verbs, Linux `.desktop %U`, macOS Finder, and HST PDF `soffice file.pdf`. So no launcher, IPC or packaging change was needed.
- **Routing rules:**
  - The Start Center goes to an HST Office window.
  - A document from outside gets a new window of its module.
  - Otherwise it joins the active window if that window accepts the module. If not, it gets a new module window.
  - The first window of the process is an HST Office window. This covers autorecovery and documents opened by macros.
- **Taskbar identity:** tabs of an HST Office window use the Start Center application id (Windows AUMID `HASONTECH.HSTOffice.Startcenter`, X11/Wayland `vn.hasontech.hstoffice-startcenter`). Module windows keep their module id.
- **Detaching a tab:** drag it out of the strip, use the context menu "Tách ra cửa sổ mới", or the command `.uno:DetachDocumentTab` (label "Tách thẻ tài liệu ra cửa sổ mới"; it can be bound to a key).
  - The new window keeps the source window's kind.
  - It gets the source window's restored size and is never maximized. The size can be shrunk to fit on screen.
  - It opens at the drop point, or cascaded when detached from the menu or command.
  - A window with only one tab cannot be detached.
- **Other drag behaviour:** a drag inside the strip reorders tabs. Dropping on the strip of a compatible window merges the tab into it; this is disabled on Wayland and in full screen.
- **"+" button:** in an HST Office window it offers every application. In a module window it offers that module's new document plus Open. In PDF or Draw windows it opens the file dialog directly.
- **Unchanged contracts:** Next/PrevDocumentTab and the title-bar close act on the frame's own window. The DocumentTabs option off still dissolves every group.
- **HST Office launched again:** it brings an HST Office window to the front. If none exists, a new Start Center opens, but never while the office is quitting or still starting.

### Tasks completed
- [x] Plan written (outcome, owner decisions, acceptance criteria, files, risks, test plan, open questions).
- [x] Multi-group routing, origin detection, recycle guard, and frames shown for the load progress.
- [x] "+" menu per window kind, Next/Prev per window, title-bar close per window, Appear handling.
- [x] Detach by drag, context menu and command; reorder; merge.
- [x] Taskbar identity per window kind; macOS native full-screen tabs stay within one group (per-group tabbing id).
- [x] Vietnamese texts, help page, README.
- [x] Independent code review. No crash or compile issue was found. I fixed:
  - Appear could open a Start Center while the office was quitting or starting.
  - The internal show counter is now a RAII guard.
  - Groups and members are looked up again after `Show()`.
  - Merge no longer drops into a window behind the source window.
  - The full-screen check now covers the whole group.
  - The command status is now real.

### Tests status
- Unit tests: `python3 -m unittest discover -s tests/unit` passed (1267 tests before the new file; the new file has 11 tests, all passing).
- `check-workflows.py` OK; `check-doc-links.py` OK; `check-extensions.py` PASS (after `build-extensions.py`); `check-authored-lines.py` 0 failures.
- Compile: gcc `-fsyntax-only` with `-Wall -Wextra` on all touched Linux sources gave no warnings. CI desktop-linux run 43212494260 was green. The coordinator's batch1 run (43272674650) and the local batch2 build (cac9177) include the branch up to 62c946e.
- Linux GUI (Xvfb, batch2 .deb, one instance, throwaway profile):
  - PASS: in the HST Office window, Writer and Sheets are tabs of one window.
  - PASS: the HST Writer launcher (`--writer`) opens its own window; the HST Sheets launcher then opens another.
  - PASS: in the HST Writer window, a new text document becomes a tab and a new spreadsheet opens a Sheets window.
  - PASS: an external `.ods` opens in its own window while a Sheets window is active.
  - PASS: `.uno:DetachDocumentTab` moves a tab into a new window; the context menu shows "Tách ra cửa sổ mới".
  - PASS: drag-out detach works; on a full-screen-sized window the new window is moved back onto the screen.
  - PASS: WM_CLASS is startcenter for HST Office tabs and writer/calc for module windows.
  - FAIL, fixed in cbced63 but not yet verified: an external CSV (a filter with a dialog) joined the active Sheets window. The frame is shown for the load progress before its document exists.
  - FAIL, fixed in be06445 but not yet verified: dragging a tab out of a small window under GTK without a window manager did not deliver motion outside the window, so the tab was reordered instead of detached. The drop now uses the system pointer position.
  - Not verified (needs the next build): merge by drop.
- Windows and macOS: not built or run by me. The coordinator schedules the Windows build from the batches; real-PC tests come later.

### Issues encountered
- My desktop-linux dispatch at 17:31Z cancelled the pending run of `feat/file-button-visibility`. The coordinator resolved it, and builds are now batched by the coordinator.
- CI run 43212494260 first failed on apt.llvm.org (infrastructure); the rerun was green.

### Next steps
- Include cbced63 and be06445 in the next batch. Then re-run `tests/runtime/check-module-windows.py` and a drag/merge probe on Linux.
- Windows real-PC checks:
  - The taskbar groups the HST Office window under the HST Office icon and module windows under HST Writer/Sheets/Slides.
  - Double-clicking a file opens a new window.
  - Drag-out across monitors.
  - Start menu shortcuts.
- macOS checks:
  - Dock launchers open module windows.
  - Native full screen plus tabs in two windows.
  - Detach is disabled in full screen.

### Unresolved questions (owner)
1. **Double-click or launcher click while a window of the same module is open.** It currently opens a **new separate window** every time, following "cửa sổ riêng". The alternative is a tab in the existing HST Writer window.
2. **Opening a different-module document from a module window while a window of that module exists.** It currently opens a **new window**. The alternative is to join the existing module window.
3. **HST Office Start Center alone, then the HST Writer launcher.** The Start Center is replaced by the Writer document and the window becomes a Writer window (upstream behaviour). The alternative keeps the Start Center and opens a second window.
4. **Autorecovery.** Restored documents go into one mixed HST Office window.
5. **macOS:** HST Office is the running app itself, so a Dock click on HST Office does not open a new HST Office window when only module windows are open (behaviour unchanged).
6. **The `.uno:DetachDocumentTab` command** has no default shortcut and is not in any menu. It is reachable from the tab context menu and Tools ▸ Customize.

Status: DONE_WITH_CONCERNS
Summary: Module windows (HST Office mixed window vs HST Writer/Sheets/Slides/PDF own windows) and tab detach/reorder/merge are implemented in hst-module-window-groups.patch on feat/module-windows. Linux builds and most GUI scenarios pass.
Concerns/Blockers: The two latest fixes (external CSV routing, drag outside small windows) and merge-by-drop still need the next batch build to verify on Linux. Windows and macOS are untested. Owner questions 1–3 are open.

---

## Follow-up 13/11/2026: owner decisions B1–B6

Branch `feat/module-windows` (head 1d181c5, pushed). It is merged with `origin/rc/1.0.2-batch2` and includes cbced63 and be06445. The series still has exactly one line, `hst-module-window-groups.patch`, at the batch2 position, i.e. before the batch2 ribbon/menubar patches. The fresh-apply of the whole series on the pristine tarballs ends with 0. That position matters: `hst-menubar-toggle*.patch` edits the same menubar.xml files after this patch and still applies.

- **B1:** a launcher or a file from outside opens as a tab in the most recently used window of its module. Only if no such window exists does a new module window open. The HST Office window is never used. Every group now has a use counter (`touch`), and `recentGroupOfKind()` picks the most recent.
- **B2:** opening another module's document from a module window (or from any window that does not accept it) goes to that module's most recent window, or a new one.
- **B3:** a document from outside never replaces the Start Center or a document of an HST Office window. This is enforced in LoadEnv recycling through `DocumentTabGroup::mayRecycle`. On macOS, the Start Center that LibreOffice shows before a launcher's first document (tdf#41775) is marked by `desktop/app.cxx` (`DocumentTabs::markLaunchStartCenter`) and may still be replaced.
- **B4:** the window/tab layout is restored after a crash.
  - The layout is written to `<backup folder>/hst-document-tabs.txt`, 1.5 s after every change (tabs, titles and URLs, window move or resize). It records window kind, tab order, shown tab and window state. Documents are identified by URL, new documents by title.
  - The file is removed on a normal quit.
  - `AutoRecovery::implts_doRecovery` and `implts_doSessionRestore` call `beginRestoreLayout()` and `endRestoreLayout()`. Recovered frames are placed into rebuilt windows of the saved kind and geometry. Once every saved tab is back (or 10 s after the end, at most 120 s), the tabs are ordered and the saved shown tab is activated.
  - Without the file (old recovery data), documents are routed as before.
- **B5:** `.uno:ShowStartModule` (macOS Dock click, also the tray/Dock menu "Start Center") opens a Start Center as a new HST Office window when only module windows exist (`startmoduledispatcher.cxx`). If an HST Office window already exists, nothing changes compared with upstream.
- **B6:** the default shortcut is **Ctrl+Alt+Shift+N** (`N_SHIFT_MOD1_MOD2`, Global; Cmd+Option+Shift+N on macOS). It is free in the Global and in all module sections of the patched Accelerators.xcu, in the extension's Accelerators.xcu, and in the Writer/Calc/Impress key handlers I checked.
  - View ▸ "Tách ra cửa sổ mới" was added at the end of the View menu in the Writer, Calc, Impress and Draw `menubar.xml` files.
  - The command label is now "Move to New Window" / "Tách ra cửa sổ mới".
- **Docs:** the help page `giao-dien.html` ("Cửa sổ và thẻ tài liệu") was updated with B1/B3/B6 and recovery, plus a link to khoi-phuc-tai-lieu.html. `phim-tat.html` and `docs/SHORTCUTS-MSOFFICE.md` gained the shortcut, and the README line was updated.
- **Tests:**
  - `tests/unit/test_module_window_groups.py`: 15 tests.
  - `tests/runtime/check-module-windows.py` was rewritten for the new rules, adding B3, B1 and B2 scenarios plus an external CSV becoming a tab of the Sheets window.
  - The full unit suite (1351 tests) is OK; check-workflows, check-doc-links, check-extensions and check-authored-lines all pass.
  - A gcc syntax check with `-Wall -Wextra` is clean on documenttabgroup, loadenv, startmoduledispatcher, autorecovery and app.cxx. The only errors in autorecovery come from a header mismatch with the local build tree (STR_FULL_DISC_*), not from these changes.
- **GUI:** the runtime check could not run against these changes. The batch2 .deb predates them, and framework lives in libmergedlo, so swapping in rebuilt files would need a local LibreOffice build, which is not allowed on this server. The next batch build has to cover:
  - `check-module-windows.py`;
  - a crash-recovery probe: kill soffice, restart with restore enabled, and compare windows and tabs;
  - the drag/merge probe.

Status: DONE_WITH_CONCERNS
Summary: B1–B6 are implemented on feat/module-windows (one patch, same series line, applies with batch2), with tests and help updated. Compile-checked on Linux, not yet GUI-verified.
Concerns/Blockers: Every B1–B6 behaviour still needs the next batch build for GUI verification. B4 (crash layout restore) depends on how AutoRecovery shows recovered frames; it was traced in code but not run.

---

## Batch3 GUI verification, 13/11/2026 (local build c81db99, Xvfb, throwaway profiles)

Screenshots: /home/office/plans/reports/batch3-shots/

- **check-module-windows.py: 11/11 PASS.** The first run failed only because the test expected the wrong frame counts (the Start Center turns into a document in the same frame); that is fixed in the test. Results:
  - B3 PASS: HST Writer next to the Start Center keeps the Start Center and opens its own window.
  - PASS: the HST Office window holds Writer and Sheets as tabs.
  - B1 PASS: HST Sheets opens its own window. HST Writer clicked again becomes a tab of the HST Writer window.
  - B2 PASS: a spreadsheet created in the HST Writer window becomes a tab of the HST Sheets window.
  - PASS: an external CSV becomes a tab of the HST Sheets window.
  - PASS: Next tab and detach act on their own window; the HST Office launcher again opens no new window.
  - PASS: WM_CLASS is startcenter for the HST Office window and writer for the HST Writer window.
- **B5 PASS.** `.uno:ShowStartModule` with only an HST Writer window open opens an HST Office (Start Center) window. A second call adds no further window.
- **B6 PASS.**
  - The View menu entry is present in Writer, Sheets, Slides and Draw.
  - The label reads "Tách ra cửa sổ mới".
  - Ctrl+Alt+Shift+N moves the tab into a new window.
- **Drag and merge:**
  - PASS: dropping an HST Writer tab on another HST Writer window's strip merges it.
  - FAIL, fixed in 9a4d63e but not yet verified: a tab dragged out landed one ribbon height too high relative to the pointer. The grab point was measured from the strip's parent instead of the top-level window. The window was also pushed back on screen, which is expected near the screen edge.
- **B4 PASS** (crash: TimeIntervall set to 1 min, autosave, kill -9, restart, "Khôi phục mục đã chọn").
  - The HST Office window came back with the same kind (WM_CLASS startcenter), the same shown tab (Sheets) and the same geometry (10,20).
  - The HST Writer window came back with the same kind (writer), the same tab order (Không tên 3, Không tên 4), the same shown tab (Không tên 4) and the same geometry (870,500, 702x452).
  - All 4 documents were restored.
  - Finding, fixed in 9a4d63e but not yet verified: on a fresh profile the layout file was not written until autorecovery had created the backup folder. saveLayout now creates the folder.
- **Probe notes:**
  - In the batch3 build, `doAutoSave` skips documents modified less than one interval ago (adaptive autorecovery), so the test set the interval to 1 minute and waited 75 s.
  - SIGSEGV did not lead to recovery data on this server; kill -9 after an autosave did.

---

## Batch4 recheck, 13/11/2026 (local build 67106e8)

- **check-module-windows.py:** 11/11 PASS.
- **B5 / B6 / merge by drop:** PASS again.
- **B4 on a fresh profile: PASS.** The layout file exists before the first autosave, so the 9a4d63e fix works. After kill -9 and recovery, both windows came back with the same kind, tab order, shown tab and geometry.
- **Drag-out placement: still FAIL.** The x position was exact, but y was 188 px too low, so the pointer sat near the window top instead of on the tab. Measuring from the top-level window's output origin is not reliable for the strip.
  - Fixed in ff7e128 (not yet verified): the new window is now placed at the source window's state position moved by the same amount as the pointer, with both ends in window-state coordinates. Compiles; needs the next build.

## Batch4 rebuild with ff7e128 (d071caad9a)
- Drag-out placement: PASS. Pointer dropped at (900, 400): the new window opened at (840, 215), with the grabbed tab under the pointer.
- B5, B6 and merge by drop: PASS (probe 12/12).
- check-module-windows.py: 11/11 PASS.
