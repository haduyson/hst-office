# Linux smoke nd30-insertion stall (39 PASS, then timeout)

## Outcome

- The stall is a **product hang**: the known gtk3 clipboard deadlock. It is not the ND30 wizard and not a harness bug.
- Opening a new Writer document over UNO builds the ribbon on the UNO request thread. Its Paste control state asks the system clipboard, and `gtk_clipboard_wait_for_targets` runs a nested main loop on that thread while the main thread waits for the glib context. Neither thread moves again.
- "39 PASS" is exactly the end of scenario 6 (`table_last_in_document`): the hang always sits in the `loadComponentFromURL(private:factory/swriter)` of the next scenario. The earlier "12 PASS" and "5 PASS" stalls were also scenario boundaries.
- The fix for the hang is `hst-gtk-clipboard-main-thread.patch` (fix/er6-followups). Its owner is redoing it as a cached-targets version.
- Testing that patch under load exposed a **second, independent product crash** on close: a SIGSEGV in `ImplBorderWindow::Resize`.
  - Root cause: the ribbon banner's dispose releases the SolarMutex in the middle of `ImplBorderWindow::dispose`.
  - Fixes: fix/border-window-dispose-order (mine) and fix/banner-detach-no-unlock (ribbon/banner owner).
- Harness: the check now fails fast with stacks and names the deadlock (exit 3). The 40-minute silent timeout is gone.

## Evidence

Setup: own Xvfb `:193`–`:196` at 1920x1080, ports 23193–23196, a private profile per run, and the check run with the office's bundled python. Load was 12 busy loops at nice 19 with a hard timeout, with up to 4 runs in parallel. The two builds were the stock batch5 .debs (9a2e846 `q261114-093804-d51a`, ad72544 `q261114-114012-1288`) and ad72544 plus the er6 gtk3 plugin, which is exactly ad72544 + `hst-gtk-clipboard-main-thread.patch` (`/data/hst-agents/er6f/ov/...-73a4af59d0-vcl`).

| Build (under load) | Runs | Hang (clipboard deadlock) | Crash on close | Pass |
|---|---|---|---|---|
| stock 9a2e846/ad72544 | 16 | 5 | 0 | 11 |
| ad72544 + er6 clipboard patch | 28 | 0 | 4 | 23 (1 comment flake, fixed) |
| stock, no load | 1 | 0 | 0 | 1 (112/112, about 5 min) |

- **Hang stacks**, in `runs/load1/gdb-all.txt`, `runs/load2/gdb-all.txt` and `runs/{b5-2,b7-2,r2-b2}/hang-gdb.txt` under `/data/hst-agents/fix-nd30-insertion-stall/`:
  - The `cppu_threadpool` thread runs `VclBuilder::makeObject` → `svt::ToolboxController::bindListener` → `SfxDispatcher::QueryState` → `SwBaseShell::StateClpbrd` → `SwView::IsPasteAllowed` → `TransferableDataHelper::CreateFromSystemClipboard` → `gtk_clipboard_wait_for_targets` → `g_main_loop_run`.
  - Thread 1 sits in `Application::Execute` → `GtkSalData::Yield` → `g_main_context_iteration` → `g_cond_wait`.
  - The harness thread (faulthandler) is in `hst_gui.load` ← `nd30_insertion_scenarios._doc`.
- **Crash stack**, caught by gdb in `runs/g2-0/gdb-attach.txt`:
  - The UNO thread runs `SwXTextDocument::close` → `SfxFrame::DoClose` → `VCLXWindow::dispose` → `vcl::Window::dispose` → `ImplBorderWindow::dispose` → `VclBuilder::disposeBuilder` → `HstRibbonBanner::dispose` → `SolarMutex::doAcquire`. It is re-acquiring after `Core::Detach` joined the banner workers inside a `SolarMutexReleaser`.
  - Thread 1 runs `DispatchUserEvents` → `ImplHandleUserEvent` → `ImplBorderWindow::Resize+0x3f`: `mov (%rdi)` with `rdi=0`, which is `mpBorderView`. `ImplBorderWindow::dispose` had already reset it before disposing the banner.
  - The stripped offsets were symbolised by matching function bytes (0.97–0.99) against the slot-1 libmergedlo symtab.
  - The scenario is always `read_only` (storeToURL, then close). Stock hangs before the close, or loses the race (0/16).
- The integrator's run of ad72544 has no stack (`/data/hst-agents/batch5/nd30-stall/`). It shows the same boundary, 39 PASS, at load average ≈ 20.

Ruled out:
- ND30 wizard logic: every wizard check before the stall passed, and the hang is in a plain document load.
- A port or office collision: own ports, and `ensure_own_office` passed.
- Display leftovers: each run had its own fresh Xvfb.
- A clipboard owner on a shared display: the runs were separate displays.
- The er6 patch as the cause of the crash: no thread was in clipboard code at the crash.

## Changes

- **fix/nd30-insertion-stall** (pushed, tests only, no build needed): a3cfa54c, 5fc1f6d3.
  - New `tests/runtime/hst_gui_hang.py`: a `HangWatch` that, after `--hang-after` seconds without progress (default 300), writes `hang-python.txt` and `hang-gdb.txt` (all threads). It prints `FAIL no progress … gtk3 clipboard deadlock` when the stacks match, kills only this profile's office, and exits 3.
    - Proven end to end on stock: `b5-2`, `b7-2` and `r2-b2` each failed after 150 s with the deadlock named, instead of running into a 40-minute timeout.
  - `check-nd30-insertion-point.py` beats the watchdog on every check line and every scenario open/close.
  - `nd30_insertion_scenarios.comment_editing` waits up to 30 s for the comment focus, which arrives from a posted event. Under load the decision was read too early in 1/28 runs (`f6-1`).
  - Unit test `tests/unit/test_hst_gui_hang.py` (6 tests: classifier from real stacks, report, quiet on progress).
- **fix/border-window-dispose-order** (pushed, dba8bd47, in the train queue for linux): new appended `hst-border-window-resize-disposed.patch`. `ImplBorderWindow::Resize` returns when `isDisposed()`. That covers the null border view, and it also stops `Resize` from creating a new `HstRibbonBanner` on a dying window.
  - Unit test `tests/unit/test_border_window_resize_disposed.py`. fresh-apply ends with 0. check-authored-lines 0.
- The banner half (no SolarMutex release in `Core::Detach`) is on fix/banner-detach-no-unlock (acd86b097015d210f). The clipboard half is on fix/er6-followups (aa1882120b51d2534), which was ejected from train 003 for a compile error in gtkinst.cxx.
- The repro kit is in `/data/hst-agents/fix-nd30-insertion-stall/repro/fixed-rounds.sh <instdir> <prefix> <rounds> [display] [port]`. It runs 4 parallel runs per round with load and gdb attached. Output goes to `RUNS=`.

## Combined verification (done)

verify/clipboard-close-combo = rc/1.0.2-batch5 6f8fe6b1 + fix/er6-followups 4afef551 (cached clipboard targets) + fix/banner-detach-no-unlock acaa625c + fix/border-window-dispose-order dba8bd47; full Linux build q261114-180526-cf64 (instdir /data/hst-agents/er6f/verify/opt/hst-office1.0). `fixed-rounds.sh ... c 5 193 23193`, 4 parallel runs per round + 12-loop load, while the er6 owner ran another 4 in parallel on :201-204 (host load average 38-41): **20/20 runs 112/112 PASS, 0 hangs, 0 crashes** (no `Fatal` in last-session.err, no SIGSEGV under gdb, no watchdog firing). Logs: /data/hst-agents/fix-nd30-insertion-stall/runs-combo/c{1..5}-{0..3}/.

## Prevention

- The harness hang watchdog: `hst_gui_hang` can be reused by other `hst_gui` checks (ui-mode-tabs hit the same deadlock).
- Design rule: never release the SolarMutex (`SolarMutexReleaser`, `syncExecute`, nested loops) inside a dispose or close path. Other threads, including the main loop, then see half-disposed windows.

## Unresolved questions

- Which posted event resizes the border window during the close: likely a ribbon or menubar relayout. It is not needed for the fix, because the guard covers any caller.
- Whether the other unguarded `mpBorderView` users (`InvalidateBorder`, `UpdateView`, `SetCloseButton`, ...) can also be reached during that release window. None was seen.
