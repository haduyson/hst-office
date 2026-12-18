# S4 product UX: start-up questions, default apps, "In hai mặt", ND30 list fix, VBA Writer, theme name

Date: 2026-11-07 (Asia/Saigon). Branch `s4/product-ux`, based on origin/main f2e6cbd. Worktree `/home/wt-s4-ux`.

## Outcome

- The start-up dispatcher, the default-apps question, "In hai mặt" for every administrative type, the ND30 list fix,
  the new "Giao diện" options page, VBA Writer and the colour theme name are done.
- Everything was checked by unit tests and by runtime checks on a Linux build.
- Two new engine patches need series lines from S0.
- Windows and macOS behaviour still needs the owner's machines (R1).

Coordinator scope changes are applied:
- Moved to Codex and not touched here:
  - the template mm deviations;
  - the stale runtime tests;
  - the check-branding allowlist and the "Tập tin" docstrings.
- Added on request: the "Giao diện" options page.

## What was done

1. **Start-up dispatcher** (`python/hst_office/startup_prompts.py`, Jobs.xcu)
   - One job on onFirstVisibleTask.
   - Order: crash question → `mac_app_location.offer_move_once(ctx)` (S3) → welcome → default apps → update outcome.
   - The first step that shows a modal question ends that start's chain. The non-modal update check always runs last.
   - A step that raises is logged and skipped.
   - The S3 call uses S3's signature (`offer_move_once(ctx) -> bool`). The stub with the same signature is used while
     `mac_app_location.py` is not on this branch.
   - The crash question keeps its OnStartApp capture.
2. **Default apps**
   - The question is exactly "Mở tài liệu văn phòng bằng HST Office?" with Đồng ý / Để sau. A note lists the types,
     e.g. "tài liệu văn bản (.doc, .docx, .odt)". No vendor names.
   - When it is asked:
     - on a start after the welcome start;
     - Để sau or Esc asks again 14 days later, at most 3 times;
     - never once agreed;
     - never when HST already opens .docx/.xlsx/.pptx, or the Windows marker
       `SOFTWARE\HASON TECH\HST Office\DefaultApps\ChosenAtInstall=1` exists (HKLM or HKCU; contract agreed with S2).
   - State lives in `defaultapps.xcs`. An administrator can lock `Ask=false`.
   - Linux: `xdg-mime default vn.hasontech.hstoffice-<app>.desktop <ODF/OOXML/.doc/.xls/.ppt types the launcher
     declares>`, then a query that proves the choice was recorded. xdg-mime exits 0 when it cannot write
     `~/.config`; this was found in the runtime test and is now reported to the user.
   - macOS: `LSSetDefaultRoleHandlerForContentType` through ctypes, for the UTIs HST's Info.plist declares.
     Bundle id `vn.hasontech.hstoffice`.
   - Windows: opens `ms-settings:defaultapps?registeredAppMachine=<the RegisteredApplications name starting with
     "HST Office">`, with plain `ms-settings:defaultapps` as fallback, then explains what to pick.
     `StartupDefaults.xcu` sets `Common/Misc/PerformFileExtCheck=false`; the upstream share layer sets it true on
     Windows. So the upstream notice never appears with this one.
   - The same action is in the HST menu ("Dùng HST Office để mở tài liệu văn phòng") and in Tùy chọn ▸ HST Office ▸
     Mở tài liệu. That page is an extension page in the HST Office group, with `AllModules=true`.
3. **"In hai mặt"**
   - A wizard checkbox for every type (off by default).
   - An HST menu check item "In hai mặt" for existing documents. Its check mark follows each toggle.
   - The choice is stored as document properties "HST In hai mặt" and "HST Loại thể thức". Unmarked documents are
     guessed: a Party heading near the top means a Party document.
   - The attached-document page style ("kèm theo") inherits `PageStyleLayout`.
   - The clause is cited in `nd30_duplex.py`, in `nd30_page.py`, in help `nd30.html#in-hai-mat` and in the wizard
     tooltip.
   - The printer's own two-sided mode cannot be stored in ODF or DOCX, so the help tells users to pick it in the Print
     dialog (owner decision 11-06 21:45).
4. **ND30 "Loại văn bản" list:** `typeList` is now inserted right after `typeOpen` in `wizard_nd30.py`, with the VCL
   z-order reason in a comment.
5. **VBA Writer: 25/28 → 29/29.** Root cause: `hst-vba-word-fixes.patch` ends a paragraph's Range after its mark,
   i.e. at the start of the next paragraph in Writer.
   - New patch `hst-vba-word-paragraph-scope.patch`: Range.Style, ParagraphFormat, ListFormat and Paragraphs stay in
     their paragraph. ApplyBulletDefault had bulleted paragraphs 2 and 3; `.Style` had restyled both.
   - In the same patch, Words gives punctuation as separate words, as Word does.
   - The test macro for the Dictionary word count now strips vbCr; real Word returns `1|True|7` for the old macro.
   - The Words count expectation is now 12 (Word semantics).
   - New case `writer-paragraph-scope`.
   - Cases moved to `vba_cases_writer.py` because of the 199-line limit.
   - The help line in macro-vba.html is updated.
6. **The "libreoffice" palette name**
   - The palette list already showed "HST Office" (`hst-debrand.patch`), and the selected palette is stored under that
     display name.
   - The remaining user-facing "LibreOffice" was the default document colour theme. It appeared in Format ▸ Theme and
     as the theme name inside saved .docx/.pptx/.xlsx files.
   - New patch `hst-palette-own-name.patch` renames it to "HST Office".
   - Compatibility: a document whose theme is named "LibreOffice" keeps its name and colours. New ThemeTest case with
     its own fixture.
7. **Owner add-on, Tùy chọn ▸ HST Office ▸ Giao diện**
   - "Kiểu biểu tượng: ( ) Hiện đại (nhiều màu) ( ) Cổ điển", default Hiện đại.
   - It writes `Common/Misc/SymbolStyle`: Hiện đại = `auto`; Cổ điển = `hst` or `hst_dark`, chosen from the dark mode
     when OK is pressed.
   - It applies live: the config change notifies SvtMiscOptions, which calls SetIconTheme (`svtools miscopt.cxx`), so
     no restart text is shown.
   - The preview image controls stay hidden until S7 ships `dialogs/icon-style-modern.png` and
     `dialogs/icon-style-classic.png`.
8. **Extension contract** (`scripts/extension_content.py`): `default_apps_linux.py` and `default_apps_os.py` may import
   subprocess and ctypes, never a network module.

## Duplex rule table (with clauses)

| Profile (types) | "In hai mặt" on | Clause |
|---|---|---|
| dang: Party documents (22 types) | Mirrored margins. Front: top 20, bottom 20, left 30, right 15 mm. Back: top 20, bottom 20, left 15, right 30 mm. Off: the front margins on every page | Hướng dẫn 05-HD/VPTW (27/5/2026), Phần II, IV.4.1 (front) and IV.4.2: "Trường hợp văn bản in hai mặt, mặt sau vùng trình bày như sau: lề trên 20 mm, lề dưới 20 mm, lề trái 15 mm, lề phải 30 mm" |
| nd30: state administrative documents, forms, copies, registers (49 types) | Margins unchanged. One layout for left and right pages. The centred page number is the same on both sides. Blank auto-pages stay at the default. The choice is recorded | Nghị định 30/2020/NĐ-CP, Phụ lục I, Phần I, Mục I: khoản 3 "Định lề trang: Cách mép trên và mép dưới 20 - 25 mm, cách mép trái 30 - 35 mm, cách mép phải 15 - 20 mm"; khoản 7 (page number centred in the top margin, not on page 1). **No clause on two-sided printing or back-page margins.** |
| qppl: Thông tư (2 types) | As nd30 | Nghị định 78/2025/NĐ-CP, Phụ lục I, Mục 1, I.3 (top, bottom and right 15–20 mm, left 30–35 mm) and I.7 (page number). **No clause on two-sided printing.** |

Sources and lookup:
- ND30 Phụ lục I PDF, 16 pages: hcmyu.hpu2.edu.vn.
- Full Công báo appendices .doc, 62 pages: cdn.thuvienphapluat.vn.
- Decree text, 20 pages.
- ND78 Phụ lục I .doc: cdn.thuvienphapluat.vn.

All were searched for "hai mặt", "mặt sau", "mặt trước", "trang chẵn" and "trang lẻ"; none occurs. This matches
Codex's independent lookup (`orchestrate-261107-1130-codex/c4-nd30-duplex.md`). Types with no rule: none. Every type
falls under one of the three profiles.

## Tests run

- **Unit:** all tests/unit and tests/brand pass.
  - New: test_startup_prompts (16), test_default_apps_os (10), test_nd30_duplex (7), test_nd30_wizard_model_order (3),
    test_appearance_options (5).
  - test_hst_menu_order passes plus 1 new assertion.
  - test_nd30_wizard_model_order fails on the beta.5 wizard, as expected.
- **Quality gate** (`scripts/ci-quality.sh`): 102 commands, 1 failure. The failure is `apply-patches --check` against
  the shared tree ("hst-icon-theme.patch is not applied but a later patch is"). That is another stream's in-flight tree
  state, not this branch. check-extensions, check-authored-lines and check-templates (84) pass.
- **Runtime, Linux Xvfb, copy of the shared instdir with this extension:**
  - `check-nd30-type-list.py`:
    - gtk3: 8/8 pass;
    - gen: 8/8 pass;
    - beta.5 wizard: fails 6 checks, including hover (flat rows 0.90), wheel and click.
  - `check-startup-prompts.py`: 11/11. Covered: welcome alone on the first start; the question on the next start;
    Đồng ý makes `xdg-mime query default` give `vn.hasontech.hstoffice-writer.desktop` under a private HOME; never asked
    again; Để sau stores Asked=1 and the next start does not ask.
  - `check-duplex-margins.py`: 14/14, measured in the exported PDFs. Party back page left 15.0 / right 30.0 mm; ND30
    and Thông tư 30/15 mm on both pages; the menu toggle turns mirroring on and off.
  - `check-hst-options-pages.py`: 8/8. Both pages load. Cổ điển writes `hst`, Hiện đại writes `auto`. The Options tree
    shows HST Office ▸ Giao diện and Mở tài liệu (screenshot).
  - A dispatch probe shows that `org.hst.office.vi:ToggleDuplex` and `:DefaultApps` are dispatchable and that the
    toggle stores the choice.
- **Local build of the two patches** (hstbuild, under `lo-make.lock`):
  - Sequence: apply → `make sw.build svx.build sd.build Library_merged` → `CppunitTest_sw_core_theme` OK (9, new case
    included) → copy instdir → revert → rebuild the same targets → release (05:25:54–05:33:59Z).
  - `check-vba.py --only writer` on that build: **writer 29/29**, writer-upstream 5/8 (unchanged "limited" cases;
    testWordsCount still passes).

## Series lines (append, in this order)

```
hst-vba-word-paragraph-scope.patch
hst-palette-own-name.patch
```

Both dry-run cleanly on the series state of their files, and both built and passed under the lock.

## Commits (branch s4/product-ux, pushed)

- 3440273 fix(nd30): document-type list stays above the fields it covers
- eef7aa9 fix(vba): Word paragraph members stay in their paragraph; Words lists punctuation
- 544982b fix(branding): default document colour theme is named HST Office
- c7baeaa feat(extension): start-up questions, default apps, two-sided printing, HST options

## Files outside the phase's ownership list

None of these is owned by another stream:
- `dispatch.py`, `actions.py`: the two menu commands.
- `nd30_writer`: unchanged.
- `locales/{vi,en}.json`, `META-INF/manifest.xml`, `hst_office_component.py`.
- `help/bat-dau.html`, `help/nd30.html`, `help/macro-vba.html`.
- `scripts/extension_content.py`: the extension contract.

## Process note

- My first locked build (05:21–05:24Z) built without `Library_merged` and released the lock after reverting the
  sources only, without a rebuild. The shared instdir therefore held my `vbaswobj` for about 80 s until my next locked
  run (lock retaken 05:25:54Z) rebuilt it to the series state.
- That first build had no valid VBA verification; the 29/29 result comes from the second build.
- No other process of mine is running, and Xvfb :154 is stopped.

## Status

Status: DONE_WITH_CONCERNS
Summary: All S4 items in scope are implemented, tested on Linux and pushed. Two engine patches await series lines. The
phase's Sheets page-dialog width and the five suite re-runs are not done.

## Unresolved questions

1. Start-up order: S3's contract says to call `offer_move_once` "first in your dispatcher", but the plan puts the crash
   question first. I kept the plan's order (crash, then macOS move). Should the macOS move come first instead?
2. S7 must confirm the SymbolStyle values (`auto` for Hiện đại, `hst`/`hst_dark` for Cổ điển) and deliver the two
   preview images. Also, the core page "Diện mạo" sits next to the new "Giao diện" and could confuse users: does the
   owner want a different label?
3. Not done from the phase's sweep (step 6):
   - Sheets Page dialog width at most 1366×768 (it is S5's file? not checked);
   - confirming that "Bỏ dấu" replaces the selection in place;
   - re-running update-lock, update-install, digital-signature, banner-service and dialogs-writer.
   Who takes them?
4. Windows, R1 on the owner's PC: do the deep link `registeredAppMachine=HST Office …` and the `ChosenAtInstall`
   marker from S2's MSI both work? On macOS: does `LSSetDefaultRoleHandlerForContentType` succeed for the OOXML UTIs?
5. In the start-up runtime test, the harness's profile seed `Welcome/Shown=true` did not hide the welcome dialog on this
   build (it read back False), so the test closes the welcome dialog itself. Is the seed broken for other suites too?

---

## Follow-up (S0 answers, 2026-11-07 13:30–14:50)

All four items are done and pushed: b74d5da and 2d06012 on `s4/product-ux`. No build was needed, and the series lines
are unchanged.

1. **Start-up order.**
   - `offer_move_once(ctx)` now runs first, then the crash question, welcome, default apps and the update outcome.
   - On macOS the default-apps question waits, uncounted, while the app runs outside `/Applications`. This covers the
     .dmg, Downloads and translocated `/private/var/folders/.../AppTranslocation/...` copies.
   - The menu and options action refuses there with "Hãy chuyển HST Office vào thư mục Ứng dụng (Applications) rồi thử
     lại."
   - New unit tests cover the order, the waiting question (not counted), the bundle-path rule (5 outside paths, 1
     inside) and the refusal.
   - A crash question skipped behind the move question is not carried over to the next start, as stated in the
     dispatcher's docstring.
2. **Icon style and page name:** no change. The values stay `auto`, `hst` and `hst_dark`, and the owner keeps
   "Giao diện".
3. **Sweep.** All runs used a copy of the shared build with this branch's extension, on Linux Xvfb.

   | Item | Result |
   |---|---|
   | Sheets Page dialog (`check-sheets-page-tab`) | **Fits**: 963×580 px (percent and pages modes) and 963×592 px (width/height mode) inside 1366×768. No fix needed. No S5/S6 branch or phase-05 file touches it. |
   | Bỏ dấu in place (`check-vietnamese-utilities`) | **Confirmed**: the selected cell itself is converted, formula and number are kept, and one undo restores it. The whole suite passes (rc 0). |
   | update-lock | 1 failure, **also on origin/main** (A/B): "ribbon button Kiểm tra cập nhật… greyed out (enabled=True)" under the xcd lock; the menu command is correctly disabled. Updater/ribbon area (S3/S6), not S4. |
   | update-install | **Pass** (rc 0, all checks). Its fixed HTTP port 22093 is held by another session's office (`scratchpad/v2b`, root), so it ran from a scratch worktree with ports 22193/22194. That port clash can hit any run. |
   | digital-signature | Fails **identically on origin/main**: `AttributeError: getCurrentController` at `check-digital-signature.py:345`, because `load_visible` returns a component without a controller. S1 area. |
   | banner-service | **Pass** (rc 0). |
   | dialogs-writer | The full run hangs after `table-rows` (the beta.5 "timeout"). Run group by group, every group passes: table-wrap 8, picture 21, frame 2, borders 8, page-border 6, page-art 14 (it needs the source tree next to instdir), insert-table 4, tabs 4, find 38, find-others 6, autofit 11, autofit-large 1. The exception is **autofit-real**: 1 failure ("the edit is in the marked table", 37 docx), **also on origin/main**. |

4. **Harness: the "welcome already shown" setting read back false.**
   - **Cause:** the `--terminate_after_init` warm-up registers the bundled extensions but never writes
     `user/extensions/bundled/lastsynchronized`. The first real start therefore syncs again and re-inserts the
     extension schemas, which drops every user value seeded for them. Core values such as ShowTipOfTheDay survive.
   - **Proven step by step:** every warm-up dropped the seed; a settled profile kept it.
   - **Fix** (`hst_gui_profile.settle_extensions`): short full runs (converting an empty file) until a clean exit, then
     seed. A settle run left at exit 81 broke the AT-SPI menu lookups of `check-vietnamese-utilities`; this was shown by
     A/B (no settle: pass; one run left at 81: fail; repeated until 0: pass).
   - **Side effect, handled:**
     - once the seed works, every fresh test profile reaches the modal default-apps question;
     - the harness therefore also seeds `DefaultApps/Ask=false`;
     - `check-startup-prompts` turns it back on and starts each scenario with a clean private HOME;
     - a `mimeapps.list` left by an earlier run had counted as answered.
   - `hst_gui.py` (344 lines) is split into `hst_gui_profile.py` and `hst_gui_x11.py` (199-line rule). Every name the
     70 callers use stays importable from `hst_gui`.
   - Verified with the final harness:
     - `check-startup-prompts` 12/12;
     - `check-vietnamese-utilities` rc 0;
     - `check-sheets-page-tab` 3/3;
     - unit tests and `check-authored-lines` pass.
   - One `check-vietnamese-utilities` run on :154 failed the two AT-SPI menu checks while the dialogs-writer groups were
     running at the same time; the rerun on a quiet display passed.

Cleanup: Xvfb :154 and :155 are stopped. My two scratch worktrees are removed. The instdir copies and copied test
installs are deleted (scratch is 337 MB of logs and screenshots). No process of mine is running.

### Commits added
- b74d5da feat(startup): macOS move question first; no default-apps question outside /Applications
- 2d06012 test(runtime): seeded profile values survive the first start

### Status (final)
Status: DONE_WITH_CONCERNS
Summary: The four follow-up items are done and pushed. The open failures (update-lock ribbon button, digital-signature
load, dialogs-writer autofit-real and its combined-run hang) also fail on origin/main and belong to other streams.
Concerns:
- update-install's fixed port 22093 clashes with another session's office.
- macOS and Windows default-apps behaviour still waits for the owner's machines in R1.

### Unresolved questions (follow-up)
1. Who owns the three failures that also occur on origin/main?
   - update-lock: the ribbon "Kiểm tra cập nhật" button is not greyed under the lock (S3 or S6?).
   - digital-signature: `load_visible` without a controller (S1?).
   - dialogs-writer: autofit-real, and the hang of the combined run after `table-rows`.
2. Should update-install / update-notify / update-outcome take their ports as options (S3's files), so they stop
   clashing with other sessions?

---

## Review fixes (Codex c20 review), 2026-11-08

All 7 review defects are fixed on branch `fix/s4-review` (from origin/s0/integration f7bc59c, 4 commits, pushed). Each
fix has a unit test that failed first: 8 failing tests were recorded before any fix, and a ninth case was added
during runtime verification (item 2, see below).

| # | Defect | Fix | Test (failing first) |
|---|---|---|---|
| 1 | Appending a sao y / sao lục / Party copy block reset the duplex layout | `nd30_duplex.applies_to()`: layouts with a flow never apply duplex; used by `actions.nd30_wizard` | `test_copy_blocks_never_change_the_page_layout`; runtime `check-duplex-margins` "a copy block keeps the document's two-sided pages" |
| 2 | Main and "kèm theo" styles out of step | `style_group()`: the toggle changes both styles from either section; `read_choice(doc, cursor)` reads Party state from the group's layout; the menu check mark passes the view cursor | `test_toggle_from_the_attachment_changes_the_whole_group`, `test_party_state_reads_from_the_page_layout`, `test_layout_read_back_as_a_uno_enum` |
| 3 | Windows deep link always used registeredAppMachine | Names keep their hive: HKCU → `registeredAppUser`, HKLM → `registeredAppMachine`; the user's own wins | `test_windows_deep_link_keeps_the_registration_hive` |
| 4 | macOS partial LaunchServices failure reported success | Any refused format raises with the extensions named ("macOS chưa cho đặt HST Office cho các loại tệp .xlsx, .pptx, …") | `test_mac_partial_failure_names_the_formats_left` |
| 5 | /Applications/**/ and ~/Applications rejected | `mac_in_applications` reuses `mac_app_location.locate()`: only volume, downloads and translocated copies (`MOVABLE`) wait or refuse | `test_mac_permanent_locations_count_as_installed` |
| 6 | Cổ điển in dark mode pinned `hst_classic_dark` | Always stores `hst_classic`; the selector (`styleForMode`) adds `_dark`. hst, hst_dark and hst_classic_dark still read as Cổ điển and are rewritten on the next OK | `test_classic_stores_the_base_style`, `test_saving_classic_in_dark_mode_replaces_a_pinned_dark_pack` |
| 7 | The repaint assertion was relaxed by its baseline | `nd30_type_list_pixels.py`: each screenshot is judged on its own (flat share ≤ 0.8). The covered-field repaint must leave the band pixel-identical, and the baseline must show the list | `test_nd30_type_list_pixels` (3 cases) |

Notes:
- **Item 2:** runtime verification found that PageStyleLayout reads back as a UNO enum, so the first layout-based read
  never matched. `is_mirrored()` now accepts both the enum and the number; this is the ninth case listed above.
- **Item 7:** the old 0.6 limit failed a visible list on the "Địa danh" band (0.62: one short row plus line gaps). The
  measured values are a visible list 0.00–0.62 and an empty field painted over it 0.90. A flat-share metric cannot
  catch a field whose new text is painted over the list, so the repaint case now requires an identical band.

Tests run on fix/s4-review:
- Unit and brand: all pass.
- check-authored-lines: 0 failures.
- check-extensions: PASS.
- Runtime (Linux Xvfb, shared instdir copy with this branch's extension): check-nd30-type-list 11/11,
  check-duplex-margins 15/15, check-hst-options-pages 8/8, check-startup-prompts 11/11.
- `ci-quality.sh`: 134 commands, 1 failure, `check-access-keys --strict`. Its snapshot is stale against the shared
  tree's ribbon (Impress Transitions, the Writer Extension tab, HstContentControls). This branch touches no ribbon or
  menu file.

Commits:
- 2b34c32 fix(nd30): two-sided printing keeps copy blocks out and one state per page-style group
- 54475a8 fix(default-apps): Windows hive, macOS partial failures and permanent locations
- 5b0024f fix(options): Cổ điển stores the base icon style in any UI mode
- c9a7f19 test(nd30): type-list visibility judged per screenshot, not against the baseline

No build is needed, there are no series changes, and no process of mine is running.

Status: DONE_WITH_CONCERNS
Summary: All 7 review defects are fixed, each with a failing-first unit test, and pushed on fix/s4-review.
Concerns:
- ci-quality's access-key snapshot is stale against the shared tree (not this branch).
- Windows (HKCU deep link) and macOS (LaunchServices, permanent locations) still need a real-machine check.
