# Windows: opening a file from Explorer "hangs" — root cause and fix

Branch `fix/windows-open-verb-hang` (worktree `/home/wt-win-open-verb`), based on origin/main 0c28492.

## Outcome

- **Root cause (proven):** on the first start of a profile, HST's start-up dialog chain (`StartupPromptsJob` → welcome, default-apps question, crash-report question, update notice) opens its modal dialog **inside the document import**. The document loader shows the document's frame *before* importing (upstream `loadenv.cxx`: "show the frame as early as possible"). Showing that frame fires `onFirstVisibleTask`. The job posts the chain one event-loop pass later (`welcome_job.run_later`). The import then reschedules the event loop for its progress bar, so the dialog runs nested inside the import and holds it. The window behind the dialog stays untitled and flat grey, with "Load document" in the status bar. The file never appears until someone closes the dialog. After closing it, the document draws within 1.5 s.
- **Affected:** Sheets, Writer and Slides alike, through every Explorer route (double click, right-click ▸ Open, Open with ▸ HST app, ShellExecute verbs). It happens whenever the dialog chain has a modal to show at that start: the welcome on a new profile (measured), and by the same code path the default-apps question, the crash-report question and the update-outcome notice.
- **The newer build does not fix it.** cb4cb7a (run 42786113915) behaves exactly like the owner's 9b6c879. Between those commits the chain code is unchanged except `error_report_crash.py` (diagnostics log).
- **Fix:** an extension change, `4db12ee`. `run_later` now waits until no shown task frame lacks a controller, which means no document is still being imported. It checks every 0.25 s from a timer thread, never by spinning in the nested loop, gives up waiting after 300 s, and runs the chain anyway if the check itself fails. The dialog now opens over the loaded document. It is verified on both builds by overlaying the extension (82/82 routes pass on cb4cb7a + fix).
- **Permanent check:** new r1-auto item **W16** (`tests/runtime/r1auto/open_routes.py`, `open_routes_windows.py`). The workflow also gets an `overlay_extension` input.

## Route × app × build (seconds until the document is drawn and in front of Explorer; 100% and 150% runners agree)

The runs were: owner build 9b6c879 = r1-auto 42904434711; newest cb4cb7a = 42908098750; owner build + fix = 42911362894; cb4cb7a + fix = 42913625813. The "fixed" column uses the cb4cb7a + fix run.

| Route | State | Sheets .xlsx/.ods 9b6c879 · cb4cb7a · fixed | Writer .docx/.odt 9b6c879 · cb4cb7a · fixed | Slides .pptx/.odp 9b6c879 · cb4cb7a · fixed |
|---|---|---|---|---|
| double click | new profile | never (welcome) · never · 5.8 | – | never · never · 3.0–4.8 |
| right-click ▸ Open | new profile | never · never · 3.2–4.7 | never · never · 3.1–3.9 | – |
| Open with ▸ HST app | new profile | never · never · 3.5–4.5 | – | – |
| double click | warm, office not running | 1.5 · 1.5 · 1.5 (ODF too) | 1.5 · 1.5 · 1.5–3.1 | 1.5 · 1.5 · 1.5 |
| right-click ▸ Open | warm, not running | 1.5 · 1.5 · 1.5 | 1.5 · 1.5 · 1.5 | 1.5 · 1.5 · 1.5 |
| Open with ▸ HST app (.xlsx and .ods etc.) | warm, not running | 1.5 · 1.5 · 1.5 | 1.5 · 1.5 · 1.5 | 1.5 · 1.5 · 1.5 |
| verb `open` (default) / `new` | warm, not running | 1.5 · 1.5 · 1.5 | 1.5 · 1.5 · 1.5–3.1 | 1.5 · 1.5 · 1.5 |
| double click / Open / Open with | office running (joins a tab) | 1.5 · 1.5 · 1.5 | 1.5 · 1.5 · 1.5 | 1.5 · 1.5 · 1.5 |
| double click 0.3 s after the last document closed | office exiting | 1.5, once nothing launched (100%) · 1.5 · 1.5 | 1.5 · 1.5 · 1.5–3.1 | 1.5 · 1.5 · 1.5 |

"never" means not drawn within 90 s. The only office window was "HST Office chào đón bạn" (the welcome), and it was the foreground window. After the probe closed the welcome, the document drew in 1.5 s. 1.5 s is the probe's first sample, so the document was drawn at or before that. The first run, 42881828167, is discarded: the probe counted the blank frame as open, and a forced close spread the Document Recovery dialog into later routes.

## Timeline: new profile, owner build (run 42904434711, Sheets, double click)

- t=0: double click in Explorer starts `scalc.exe → soffice.exe → soffice.bin`.
- About 1.1 s: the first soffice.bin exits and a second one starts. This is the first-start restart after the bundled extensions are synchronized.
- 1.8 s: a frame exists but has no title. The status bar says "Load document".
- 3.3 s: the welcome is the only titled office window and the foreground window, above Explorer.
- From 3.3 s to 90 s: nothing changes; the import stays held.
- After the probe closes the welcome: the document draws in 1.5 s.

Screenshots are in the run artifacts as `W16/0N-*-fresh-*.png`.

## Suspects

| Suspect | Verdict | Evidence |
|---|---|---|
| Modal start-up dialog behind other windows | **Confirmed, in a different form**: the dialog holds the import; it was not behind Explorer on the runner | Census z-order and foreground show the welcome on top. The frame is untitled and blank, so nothing in the taskbar names the file. Not knowing that the window behind the dialog is the requested file, a user sees "loading forever". |
| Verb command line | Refuted | Registry: `HSTOffice.Xlsx` `open` = `"…\scalc.exe" -o "%1"`, `new` -n, `print` -p, `printto` -pt "%2" "%1". No DDE. On the runner "Open with…" opens the Open-with dialog (one handler), and "HST Sheets/Writer/Slides" is listed and works. Every verb takes 1.5 s warm. |
| Hand-off to a running office / tab parking | Refuted | Every running-state route on both builds: the document joins as a tab in 1.5 s. |
| Close crash or zombie soffice.bin holding the pipe | Not reproduced | 17/18 closing-race routes pass. The one miss (owner build, 100%) had no HST process at all from 1.1 s on, so no zombie held the pipe. It happened before the 50 ms launcher trace existed, and the 12 traced reruns all passed. Risk noted from code: `sal/osl/w32/pipe.cxx` waits on `WaitNamedPipeW(NMPWAIT_WAIT_FOREVER)`, so an office hung while exiting would block new launches forever. W16 now dumps any office that shows no window. |
| Slow first start | Refuted | The first start takes 3.0–5.8 s to a drawn document, including one soffice.bin restart. |

Seen in passing: the upstream "Tip of the Day" opens once a day over a loaded document on a warm start. It does not hold the load.

## Files changed

- `extensions/hst-vietnamese-tools/python/hst_office/welcome_job.py`: `loading()`, and `_Later` waits for imports. `startup_prompts.py` gets a docstring update.
- `tests/unit/test_startup_prompts_after_load.py`: new.
- `tests/runtime/r1auto/open_routes.py` and `open_routes_windows.py`: new.
- `run.py`, `results.py`, `cleanup.py`: W16, and the extension overlay.
- `.github/workflows/r1-auto-windows.yml`: `overlay_extension`, and W16 json evidence.
- `docs/r1-auto.md`; `tests/unit/test_r1_auto.py`.

Checks: `python3 -m unittest discover -s tests/unit` passes (1018 tests, 6 skipped). `python3 scripts/check-workflows.py`: ok, 18 workflows. No LibreOffice patch was needed, so the series is unchanged. The branch is pushed and not merged.

## Recurrence prevention

W16 runs on every r1-auto Windows dispatch. It fails if any route leaves the document undrawn or behind Explorer: a new profile, office off, office running, office exiting. Its evidence is `W16/open-routes.json`, which records z-ordered windows, the foreground window, every launcher process at 50 ms, and dumps of an office that shows no window. It will fail on builds without `4db12ee` until a build includes that commit. Nothing user-visible changes; the dialog texts are unchanged.

## Unresolved questions

- Build 42465399901 (4232b0d) was not run on its own. The coordinator asked for 42786113915 (cb4cb7a) instead, which contains 4232b0d.
- Which modal the owner actually had. On a profile carried over from a beta, the welcome is usually already marked seen; the default-apps question, the crash question after the close crash, or the update notice take the same path and are fixed by the same change. A screenshot from the owner would confirm it.
- The single closing-race miss on the owner build is unexplained. It was not reproduced afterwards; W16 now records the launcher processes and takes dumps if it recurs.
- The welcome opens at the top-left of the screen rather than centred over the document. This is cosmetic and was not changed.
- A full Windows build is needed to ship the fix.

Status: DONE_WITH_CONCERNS
Summary: The start-up dialog chain (welcome / default-apps / crash / update) opened its modal inside the document import, so a file opened from Explorer on a start with a pending question stayed a blank, untitled window until the dialog was closed. This is the same on 9b6c879 and cb4cb7a. The extension fix 4db12ee defers the chain until the import ends, and is verified by overlay on both builds (82/82 routes pass). W16 in r1-auto-windows now checks every route.
Concerns/Blockers: A full Windows build is needed to ship the fix, and W16 fails until a build contains 4db12ee. 4232b0d was not run separately. One unexplained miss in the closing race (not reproduced). Which dialog the owner actually saw is unconfirmed.
