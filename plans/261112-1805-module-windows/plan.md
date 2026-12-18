---
title: "Cửa sổ riêng theo ứng dụng (HST Writer/Sheets/Slides/PDF) + kéo thẻ ra cửa sổ mới"
status: implemented-pending-verification
owner_decision: "12/11/2026 ~18:05 — quy tắc nhóm cửa sổ theo nơi khởi chạy; ~18:20 — kéo thẻ ra thành cửa sổ mới"
---

# Module windows and tab detach

## Outcome
1. **HST Office** (Start Center launcher): one mixed window, every document (Writer, Sheets, Slides, PDF) is a tab in it (today's behaviour).
2. **HST Writer / HST Sheets / HST Slides / HST PDF** launchers: that module opens in its own window; it never joins an HST Office window or another module's window.
3. Inside a module window: File ▸ New / File ▸ Open / "+" of the **same** module → tab in that window; a document of a **different** module → a new window of that module.
4. File-manager double-click (.docx/.odt/.xlsx/.pptx/.pdf…) → a new window (like that module's launcher); never joins the HST Office window.
5. (Addition 18:20) Drag a tab out of the tab strip → it becomes its own window at the drop point (same kind as its source window); tab context menu "Tách ra cửa sổ mới" (+ command `.uno:DetachDocumentTab`) for keyboard/accessibility parity.

Non-goal: separate processes (one soffice process; does not isolate hangs).

## Design (patch `patches/libreoffice/hst-module-window-groups.patch`, after all existing patches)
- `DocumentTabGroup` (framework) keeps its name/API but manages **several groups**. Each group has a *kind*: `office` (mixed) or a module key `writer|calc|impress|draw|pdf|<other module id>`.
- A frame's module key: HST PDF controller (`org.hasontech.hstoffice.PdfViewer`) → `pdf`; ModuleManager: text.* → writer, sheet → calc, presentation → impress, drawing → draw, StartModule/no component → `start`; anything else → its module id.
- Origin of a new frame:
  - **external** = LoadEnv media descriptor `Referer == private:OpenEvent`. Every launcher (`--writer/--calc/--impress`, Windows Start menu/desktop shortcuts, macOS Dock launchers), every file-manager double-click (Linux `.desktop %U`, Windows ProgID open verb, macOS Finder Apple Event) and HST PDF (`soffice file.pdf`) reach the office through the command line / IPC pipe → `DispatchWatcher`, which always sets this Referer. No launcher, IPC or packaging change is needed; the origin rides the existing descriptor.
  - **in-window** = the group of the desktop's active task frame (the window the user acts in), falling back to the most recently used group.
- Routing of a frame that is not yet a member (`chooseGroup`):
  1. `start` (Start Center) → most recent Office group, else a new Office group.
  2. external → always a **new** group of the document's module (decision 2/4).
  3. in-window group accepts the module (Office accepts all; module group accepts the same module) → join it.
  4. no group exists yet → new Office group (first Start Center, autorecovery restore, documents opened by macros at startup → one mixed window as today).
  5. otherwise → new group of the module (decision 3).
- Existing member shown again with a module key (recycled Start Center frame, document loaded into its own frame): a group with only this member adopts the new module (an external load into a lone Office Start Center makes it that module's window, e.g. macOS first launch from HST Writer shows the Start Center first, tdf#41775); in a multi-tab group a non-accepted module is detached into its own window.
- LoadEnv: before the document is loaded the frame has no component, so LoadEnv passes a module hint from the URL/type detection (`SvtModuleOptions::ClassifyFactoryByURL`; PDF type → `pdf`).
- "HST Office" started again (second `soffice` without arguments, IPC "Appear" event): bring an Office window to the front; when only module windows exist (or none), open a new Start Center = new Office window. macOS: HST Office is the running app itself (Dock click), behaviour unchanged.
- Tab strip "+" per kind: Office → new Writer/Sheets/Slides + Open; Writer/Sheets/Slides window → new document of that module + Open; PDF/Draw/other → Open only. Opened files follow rule 3.
- Next/PrevDocumentTab (Ctrl+Alt+. / ,) cycle within the window that received the key.
- Title-bar close closes the tabs of that window only; Desktop terminate unchanged.
- Option `Office.Common/Misc/DocumentTabs` off → every document its own window as today (no groups at all).
- Taskbar identity: tabs of an Office window carry the Start Center id (Windows AUMID `HASONTECH.HSTOffice.Startcenter`, X11/Wayland `vn.hasontech.hstoffice-startcenter` = StartupWMClass of HST Office); module windows keep their module id (`…Writer`, `…-writer`, PDF → Draw/start as before). macOS: one Dock icon for the process, no change.
- macOS native full screen: the NSWindow tab join only joins windows of the **same** group (group id passed to vcl); tabbing identifier per group.
- Detach (drag-out / context menu / `.uno:DetachDocumentTab`): only when the window has ≥2 tabs; the tab leaves its group and becomes a new group of the **same kind** (a tab from an Office window → new Office window; from HST Writer → new Writer window). New window: restored (not maximized) size of the source window, top-left at the drop point (menu/command: cascaded +30 px). Wayland: positions are ignored by the compositor (it places the window); detection only needs "released outside the strip".
- Drag inside the strip reorders tabs. Drop on another window's strip merges when that window accepts the module (Writer tab → Writer or Office window); disabled on Wayland (no global pointer position) and in native full screen.
- Drag mechanics: press on an inactive tab activates it on release (if no drag happened) so the drag source window stays mapped; threshold 6 px (DPI scaled); mouse captured during the drag (VCL CaptureMouse: X11/Windows/macOS deliver motion outside the window; GTK/Wayland implicit grab delivers it surface-relative).

## Acceptance criteria
- AC1 HST Office launcher → Start Center; New Writer/Sheets/Slides from it and its "+" → tabs of that one window.
- AC2 HST Writer launcher while an HST Office window is open → a separate window (Writer); HST Sheets launcher while the Writer window is open → another separate window.
- AC3 In a Writer window: "+" offers only "HST Writer — Văn bản" and "Mở tệp..."; File ▸ New ▸ Text Document and opening an .odt → tab; opening an .xlsx → a new Sheets window.
- AC4 File-manager open (`soffice --writer file.docx`, `soffice file.pdf`) → a new window, not a tab of any open window.
- AC5 Drag a tab of a 2-tab window outside the strip → 2 windows, each with one tab; context menu "Tách ra cửa sổ mới" does the same; with one tab the item is disabled and a drag does nothing.
- AC6 Ctrl+Alt+. cycles only within the focused window; title-bar X closes only that window's tabs.
- AC7 DocumentTabs off → every document is its own window; no strip.
- AC8 Autorecovery restore → one mixed window (as before).
- Gates: unit tests, check-workflows, check-doc-links, check-extensions, check-authored-lines; fresh-apply on pristine tarballs; CI desktop-linux + desktop-windows (mode=full) green; Linux GUI (Xvfb) runtime check `tests/runtime/check-module-windows.py`.

## Files
- New patch `patches/libreoffice/hst-module-window-groups.patch` (series line `hst-module-window-groups.patch`, appended last): framework documenttabgroup.{hxx,cxx}, documenttabbar.{hxx,cxx}, include/framework/documenttabs.hxx, loadenv.cxx, dispatchprovider.cxx, titlebarupdate.{hxx,cxx}, strings.hrc, GenericCommands.xcu, desktop app.cxx (Appear), vcl syswin.cxx + salframe.hxx + osx salframe (group id), vi translations (framework messages.po, UI.po).
- `tests/unit/test_module_window_groups.py` (source-level checks of the patch), `tests/runtime/check-module-windows.py` (Xvfb).
- Docs: README feature line, help page in the extension if tabs are documented there, docs/ entry.

## Risks
- Big edit of documenttabgroup.cxx on top of three patches touching it → keep it one coherent rewrite in the new patch; compile only via CI.
- Wayland: no window placement / merge; macOS/Windows: GUI unverified here (owner schedules real-PC tests).
- Frames shown without LoadEnv (macros, Window menu) route by the active window; documented.

## Open questions (owner)
- Q1 Double-click a file (or click HST Writer) while an HST Writer window is already open: implemented = **new separate window** each time (owner said "cửa sổ riêng"); alternative = become a tab of the existing Writer window.
- Q2 Opening a different-module document from a module window while a window of that module exists: implemented = new window; alternative = join that existing module window.
- Q3 Lone HST Office Start Center + HST Writer launcher: Start Center is replaced by the Writer document (upstream behaviour, the window becomes a Writer window) instead of leaving an empty Start Center.
- Q4 Autorecovery: restored documents go into one mixed HST Office window.

## Phases
- Phase 1 (fullstack-developer, worktree `/home/wt-module-windows`, branch `feat/module-windows`): all of the above.
- S0: review, append series line on main, real-PC tests (Windows/macOS).
