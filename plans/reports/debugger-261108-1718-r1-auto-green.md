# R1-auto on real runners: no more hangs, but the gate is not green yet

Branch `fix/r1-auto-green` (worktree `/home/wt-r1-green`, head 60203b0, contains main a762cb2). Builds tested:
Windows 42465399901 (4232b0d) and macOS 42470998955 (2909ae9). The older builds were used only while these ran.

## Outcome

- The macOS hang is gone. Every item now ends PASS, FAIL or SKIP with evidence, on both platforms.
- Root cause of the hang: `mac_startup.prepare()` ran `open -n -a` synchronously. On a quarantined DMG, macOS
  shows a Gatekeeper "Open" sheet, and `open` blocks until someone answers it. The harness only looked for that
  sheet after `open` returned, so it waited forever.
- Every wait is now bounded:
  - M1/M2 run in a child process with a 900 s limit and dump stack traces every 60 s.
  - `open` no longer blocks the harness.
  - Accessibility calls time out after 2 s each and 15 s per walk.
  - Every subprocess has a timeout, and each probe item is limited to 420 s.
- Windows: 11 of 15 items pass on both scales. macOS: 5 of 8 pass. The macOS old-beta.5-profile scenario passes
  20 of 20 checks.
- Remaining FAILs:
  - **3 product crashes** (W4, W12, W9): the office dies when a document is closed.
  - **Harness gap** (W8, W9, W10, M4, M7, M8): no working way to read the ribbon or the print sheet on these
    runners yet.
  - **Product behaviour**, recorded but not failing M2: after moving itself into Applications, the app does not
    reopen itself.

## Final item table: Windows (run 42755266944; W2, W7, W9 rerun in 42758385884)

| Item | 100% | 150% | Evidence | Cause of FAIL |
|---|---|---|---|---|
| W1 | PASS | PASS | MSI box ticked (`W1-default-apps.png`); check-windows-startup-prompts `--expect registered` | |
| W2 | PASS | PASS | About window shown; `soffice.bin` ProductVersion (the HST_RELEASE text About prints) = 1.0.0 | |
| W3 | PASS | PASS | HSTOffice.Docx ProgID → installed swriter.exe; .docx opened via the shell | |
| W4 | FAIL | FAIL | office exit 255 at `writer.close`/`sheets.close` in the 3× cycle; no WER event, no dump | **Product crash** |
| W5 | PASS | PASS | "quyet"+Tab chose quyet-dinh, list closed, focus on Cơ quan chủ quản | |
| W6 | PASS | PASS | check-windows-nd30-type-hover.py (the hover fix 2c44ee2 is in this build) | |
| W7 | PASS | PASS | full text kept; glyph rows inside the field, 4/4 px; display really at 150% | owner reviews the glyph shape |
| W8 | FAIL | FAIL | ribbon geometry unreadable (no UNO accessibility on toolkit windows); `native-tree.log` | Harness |
| W9 | FAIL | FAIL | search popup unreadable (harness) **and** office dies on `doc.close`: exit 0xC0000374 (heap corruption) | Harness + **product crash** |
| W10 | FAIL | FAIL | style boxes unreadable over UNO accessibility | Harness |
| W11 | PASS | PASS | check-windows-options-pages.py: both pages have labels; mapping Cổ điển=auto, Hiện đại=hst_modern | |
| W12 | FAIL | FAIL | not-verified label and reason (en-US), faintness and red stamp pass; office exit 255 at `frame.close` after Print | **Product crash** |
| W13 | PASS | PASS | Draw: watermark faint, stamp red, text over the stamp kept (0.77) | |
| W14 | PASS | PASS | signing refused, "Enter Permissions Password" button, no file written, SHA-256 unchanged | owner review: `W14/permission-refusal.png` (real token) |
| W15 | PASS | PASS | odd page left margin 30.0 mm, even page right margin 30.0 mm, print preview shot | |

## Final item table: macOS (run 42755262981; M1 rerun and old-profile in 42758389290)

| Item | Status | Evidence | Cause of FAIL |
|---|---|---|---|
| M1 | PASS | DMG notarized and stapled (`package-signature.log`); Gatekeeper Open answered; app translocated; first question is "Chuyển HST Office vào thư mục Ứng dụng"; no default-apps question | |
| M2 | PASS | move.log "Move exited with code 0"; start from /Applications: welcome first, default-apps question on start 2 | `product_reopened_itself: false` (product, see P3) |
| M3 | PASS | LaunchServices maps docx, xlsx and pptx to vn.hasontech.hstoffice; Finder opened each in the right module | |
| M4 | FAIL | toolbar unreadable over UNO; the option-page part is covered by old-profile; display is a real 2× (2880×1800) | Harness |
| M5 | PASS | full text kept; glyph rows 13/12 px at 2×, not clipped | owner reviews `M5/vietnamese-fields.png` |
| M6 | PASS | highlight follows the pointer; a click on the row over Cơ quan ban hành selects it | |
| M7 | FAIL | ribbon unreadable: the AX tree of the office holds only the menu bar (95 nodes) | Harness |
| M8 | FAIL | viewer checks pass up to printing; the macOS print sheet is invisible to AX, so "PDF ▸ Save" cannot be pressed; the dialog is now dismissed, no watchdog timeout | Harness |
| Old beta.5 profile | PASS 20/20 | published beta.5 DMG (SHA-256 0959c057…) run once, removed; new build on that profile: question at start 1, both handlers created, pages not blank (ink 0.0141, 0.0104) | |

The same old-profile scenario on the older macOS build f7bc59c failed: blank option pages and handlers that could
not be created. That is the owner's original bug, and the per-build extension version now fixes it.

## Product bugs found (reported, not fixed)

| # | Bug | Evidence |
|---|---|---|
| P1 | The Windows office crashes when a document is closed: Writer/Sheets in the W4 cycle; the PDF viewer after Print (W12); after Alt+Q search (W9, heap corruption 0xC0000374). Seen on both scales, in the owner's configuration (accessibility off) and with it on. | runs 42748674627, 42755266944, 42758385884: `office_exit_code` 255 / 3221226356 in results.json; `crash/office-crashes.log` shows no WER event or dump (fault inside the crash handler) |
| P2 | (open question) On English Windows the default MSI install leaves out the Vietnamese UI language pack (`gm_Langpack_r_vi` Request: Null), so the core UI is English. A 2026-10-31 design note left "ProductLanguage 1066" undecided. | `msi-install.log` of run 42471627670; plans/reports/codex-language-selection-261031-0943-audit-design.md |
| P3 | macOS: after "Chuyển" the move succeeds, but the translocated office neither quits nor starts its reopen waiter. It stays alive with no windows, and the app is not reopened from Applications. This matches `_quit_and_reopen` when `Desktop.terminate()` returns False. | runs 42744365114, 42746967314: `M2-move.log` (code 0, no reopen entry), `M2-ps.log`, `M2-no-reopen.png` |

What the new builds fixed (verified): W6/M6 list hover, W11 icon mapping, and the old-profile option pages and
start-up question. All three failed on the older builds.

## Harness fixes (all committed)

- **macOS start-up**
  - `open` no longer blocks the harness.
  - The Gatekeeper sheet is answered through System Events, only when it names HST Office.
  - Prompts are answered throughout M1/M2, because the translocated office restarts itself once and macOS asks
    again. Leftover prompts are cancelled.
  - Running apps are read with psutil: NSWorkspace never refreshes inside a script.
  - HST dialogs are read through System Events window titles (the question window is titled exactly "HST Office").
  - M2 reopens from Applications as the owner would, and records whether the product reopened itself.
- **macOS display and probes**
  - Real 2× display through a CGVirtualDisplay; the scale is measured from a screenshot.
  - Probes connect over a named pipe (a socket raised the local-network alert, which took the keyboard).
  - Probes start through LaunchServices and are activated before typing.
  - Zombie processes count as stopped.
- **Windows environment**
  - UTF-8 console (the first Vietnamese print crashed on cp1252).
  - Poppler's pdftotext ahead of Git's xpdf copy, which exits 99.
  - The agent console window is minimized; the "System Properties" paging-file box is closed.
  - Screen set to 1920×1080.
  - 150% scale set through DisplayConfig; the Settings route never worked.
  - The tooling process brings the office window to the front itself (the foreground lock refused soffice).
  - Keys are typed at a person's pace (80 ms per character).
  - Crash minidump collection added.
- **Checks**
  - W1/W2/W6/W11 call the merged check-windows-* scripts.
  - Core UI text is accepted as the vi msgstr or the en-US msgid of the same string.
  - W2 reads the release from the binary's ProductVersion.
  - W7/M5 measure glyph rows in the screenshot (`getCharacterBounds` returned empty rectangles).
  - W13 measures text ink that tolerates a 1–2 px shift and coloured edges (the old exact overlap gave 0.09 for
    intact text).
  - M4 uses the current icon mapping.
  - Port check tolerates TIME_WAIT.
- **Evidence**
  - A dead UNO bridge no longer loses an item's evidence; failures carry tracebacks.
  - A crash on close no longer hides an item's own result.
- **New**
  - Old-profile scenario: `mac_old_profile.py` and `mac_options_pages.py`, job `old-profile` in r1-auto-macos.yml.
  - The published beta.5 download is pinned by SHA-256 and bounded against stalls.
  - The workflow records the DMG's signature and notarization.

## Open harness gap (W8, W9, W10, M4 toolbar, M7, M8)

- Evidence (`accessibility census`, run 42746971607): on this engine the toolkit top windows expose no
  XAccessible over UNO (getTypes lists 18 interfaces; `queryInterface(XAccessible)` is None). This holds on
  Windows and macOS. So the r1 checks that read the ribbon through UNO accessibility can never pass.
- The Linux checks read the ribbon through AT-SPI instead.
- First attempts at the OS route:
  - macOS: the AX tree has only the menu bar, both when the office is exec-started and when it starts through
    LaunchServices.
  - Windows: neither the UI Automation desktop root nor EnumWindows found the office at dump time.
- Next step: build an OS-accessibility reader (UIA/IAccessible2 by HWND on Windows; AX with an enhanced-UI
  attribute on macOS) and rewrite ribbon.py, ribbon_fit.py, the toolbar part of appearance.py, and the macOS print
  driver against it.

## Runs

- **Windows** (on the new build 42465399901): 42744370109, 42746971607, 42748674627, 42751960237, 42753584844,
  42755266944, 42758385884.
- **macOS** (on the new build 42470998955): 42478506783, 42744365114, 42746967314, 42748669345, 42751957019,
  42753580759, 42755262981, 42758389290.
- **Older builds**: Windows 42471171719, 42471627670, 42473486667, 42475460387; macOS 42471573001, 42472920150,
  42474965758, 42476302775.

## Unresolved questions

- P2: should the vi UI pack install on English Windows (ProductLanguage 1066)? This is an owner decision.
- P3: which close listener vetoes `terminate()` after the move? Product investigation, not done here.
- A Gatekeeper "Not Opened" sheet appeared once (run 42478506783) on the same notarized DMG and never again; cause
  unknown.
- 42755262981 old-profile: the hosting site stayed below 200 kB/s, so the run failed fast (bounded). It passed on
  rerun 42758389290 with the relaxed limit.

Status: DONE_WITH_CONCERNS
Summary: No hangs remain, and every item reports PASS/FAIL/SKIP with evidence. Windows passes 11 of 15 items on both scales and macOS 5 of 8, plus the old-profile scenario 20/20. Three product bugs are reported, the main one being the office crashing when a document is closed (W4/W9/W12).
Concerns/Blockers: W8/W9/W10/M4 (toolbar)/M7/M8 fail on a proven harness gap (no UNO accessibility on this engine; the OS-accessibility reader is not built yet). The gate cannot go green until that reader exists and P1 is fixed.

---

# Part 2: OS-accessibility reader (branch fix/r1-os-accessibility, 2026-11-11)

## Outcome

- The ribbon items now read the OS accessibility tree: UI Automation on Windows, AX on macOS. The Linux checks
  read AT-SPI the same way.
- Windows build 42786113915 (cb4cb7a, Vietnamese UI): **W8, W9, W10 pass at 100% and at 150%**.
- macOS (only build available: 42470998955): **M4 and M7** pass every reader check (details below). They still
  FAIL, but only on main's new Vietnamese-default check, which this pre-change build is expected to fail.
- **M8:** printing now runs end to end through the real macOS print panel, and every M8 measurement passes.
- The branch merges main 65d5e4e, including cb4cb7a "Vietnamese UI default", so W9, W12 and W14 check only the
  Vietnamese strings.
- **M2** now FAILs when HST Office does not reopen itself after the move. The manual reopen stays only as a
  fallback so M3 can still run.

## How the OS trees were reached (evidence)

- **Why the earlier dumps were empty.** They were taken after `ribbon.run` had already closed the document. With
  `--nodefault` the office then had no window: none on Windows, only the menu bar on macOS. Dumps taken while the
  document is on screen show the whole ribbon.
- **Windows.** The MSI installs `UAccCOM.dll` and `winaccessibility.dll`. VCL starts its MSAA/IAccessible2 bridge
  when the first client asks (`WM_GETOBJECT`); no setting was needed. MSAA showed the frame with 13 children.
  - The UI Automation desktop root did not list the office windows, so the tree is built from the office's own
    windows (`UIAElementInfo(hwnd)`).
  - pywinauto 0.6.9 takes the window handle positionally.
- **macOS.** VCL registers an AX wrapper on every frame when it is shown (`AquaSalFrame::Show` →
  `registerWrapper`).
  - Setting `AXManualAccessibility` or `AXEnhancedUserInterface` is refused (errors -25205 and -25208) and is not
    needed.
  - The tree is walked from `AXWindows`. `AXChildren` repeats the windows and adds the menu bar, whose roughly
    1000 items used up the walk's budget.
  - Python's accessibility (TCC) permission was already granted on the runner.
- **Roles.** `ribbon_os.py` maps AXTabGroup/Tab, AXGroup/Custom, AXStaticText/Text and AXButton/Button to common
  roles. A group is the smallest group box that contains a caption; a folded group button is a named button at
  least 60 high outside any group; the chevron is an unnamed or "»" button.
  - The banner is the single tall link (AX) or edit field (UIA). It is found by role and size, because it rotates
    between products ("HASON TECH", "AIOS").
- **Coordinates.** AX reports the ribbon subtree about 150 points above where the screenshot shows it. Geometry is
  therefore compared inside the tree's own coordinates. Points for the mouse on macOS go through one recorded
  calibration (the ribbon's top-left onto the window's content origin; the run recorded an offset of 0,0).
  Windows UIA coordinates are physical screen pixels.

## Item table (reader items)

| Item | Status | Method | Evidence |
|---|---|---|---|
| W8 100% / 150% | PASS / PASS | OS tree (UIA) | 1920→1100 px: Font 459→363, Clipboard 147→115, Styles 547→205, then Styles folds into a group button at 1300; no group crosses the banner (run 42883100228) |
| W9 100% / 150% | PASS / PASS | OS tree (UIA) | Alt+Q, "bảng": results under the search box, last row "Tìm “bảng” trong tài liệu" (run 42884768788) |
| W10 100% / 150% | PASS / PASS | pointer at UIA positions | paragraph in "Tiêu đề 1"; hovering "Tiêu đề 2" changed the style; leaving restored it; Ctrl+Z changed nothing; no undo or modified state added (run 42886049523) |
| W2 100% / 150% | PASS / PASS | binary ProductVersion | About shows 1.0.1, the VERSION of the build's own commit; it was hard-coded to 1.0.0 before (run 42890685255) |
| M4 | FAIL (only the Vietnamese-default check) | OS tree + screenshot ink | ribbon region found; icons repaint at once (18865 pixels changed); Giao diện page ink 0.0235; 2× screenshots ready for owner review (run 42892534997) |
| M7 | FAIL (only the Vietnamese-default check) | OS tree (AX) | 1920→1100 pt, real 2× display: a group shrinks before Kiểu folds; compact banner at 1100; search results under the box with the last row correct; 2 of 2 hovers previewed; undo clean (run 42892534997) |
| M8 | FAIL (only the Vietnamese-default check) | AX menu button + keys in the save panel | signature not verified, with its reason; watermark faint and stamp red in the viewer (mean 230.2), the print (232.0, page aligned by −25,−23 px), the thumbnail (235.1) and Draw (230.3); Draw keeps the text over the stamp (1.0) (run 42914281282) |

Full Windows run on cb4cb7a (42886812301): 12 of 15 items pass at 100% and 12 of 15 at 150%. The other
failures are W4, W12 and W15, where the office exits with code 255 while closing a document. That is P1, assigned
elsewhere; its fix 4709363 is not in this build. W2 was fixed afterwards (run 42890685255).

## Harness fixes in this part

- **OS-accessibility reader** (`ribbon_os.py`, `native_tree.py`, `os_a11y_diagnose.py`). ribbon_fit, search,
  hover and the M4 ribbon region all use it, and every result names its method.
- **macOS:**
  - virtual Retina display 1920×1200 points (at 1440 points the ribbon was already compact);
  - the M4 options page is judged by screenshot ink, the method the old-profile scenario uses;
  - the print panel's PDF menu is opened through its menu button, and the item is "Lưu thành PDF…";
  - the out-of-process save panel is driven by keys: save to the default folder (Tài liệu), then move the file;
  - each save stage is photographed.
  - a printed page is aligned on the red stamp before the watermark is measured ("Lưu thành PDF…" shifts the page
    by about 25 px); a thumbnail is first scaled to the reference size.
- **Windows:**
  - a transient UI Automation COM error no longer aborts the MSI install step;
  - search runs at full screen (at 150% a default-size window hid the search box);
  - hover starts from "Tiêu đề 1", uses only gallery entries below the tab row, and scrolls the gallery when it
    shows only the current style.
- **Both:**
  - W2 compares About with VERSION at the source run's commit (exported as `R1_RELEASE`);
  - a failed Vietnamese-default check is recorded and the item still runs its other checks, then fails;
  - when the office dies on close, the item keeps its own results;
  - `native()` takes a per-call timeout.

## Not done / blocked

- The new macOS build 42883713643 (4709363) failed outside this work: the arm64 job got a SHA-256 mismatch on
  `libreoffice-translations-26.8.1.1.tar.xz` while fetching pinned sources. I do not dispatch builds. So the
  macOS items cannot pass yet: every item fails the Vietnamese-default check until a build with cb4cb7a exists.
- The M2 reopen check could not be run on a build with the reopen fix (65d5e4e) for the same reason.

## Runs (part 2)

- **Windows (build 42786113915):** 42883100228, 42884768788, 42886049523, 42886812301 (full), 42890685255.
- **Windows (old build, diagnostics):** 42778453516, 42779344554, 42780281808, 42781161939, 42785792856.
- **macOS (build 42470998955):** 42778457480 (cancelled), 42779349486, 42785797454, 42883826462, 42892534997,
  42894513860, 42897049569, 42898444615, 42900251744, 42902193858, 42908108575, 42914281282.

## Unresolved questions

- When will there be a macOS build containing cb4cb7a and 65d5e4e? Build 42883713643 failed on the translations
  tarball checksum. Until then the macOS items cannot pass, and the M2 reopen check cannot be confirmed.
- P1, the Windows crash on close (W4/W12/W15), still reproduces on 42786113915. Its fix 4709363 is not in that
  build.

Status: DONE_WITH_CONCERNS
Summary: The OS-accessibility reader is built. On Windows build 42786113915, W8, W9 and W10 pass at 100% and 150%, and W2 passes. On macOS every M4, M7 and M8 measurement passes on the only available build, but the items still FAIL main's new Vietnamese-default check, which that build predates.
Concerns/Blockers: No green macOS build contains cb4cb7a or the reopen fix (42883713643 failed on a source checksum), so M2, M4, M7 and M8 cannot be shown passing on macOS yet. W4, W12 and W15 on Windows remain P1 (crash on close, assigned elsewhere).
