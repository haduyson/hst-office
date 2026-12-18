# Windows smoke `commands`: "help root exists" fails (runs 42443331988, 42443280207, 42406596300)

Date: 2026-11-08 (Asia/Saigon). Worktree /home/wt-smoke-help, branch **fix/windows-smoke-help-root** (from
origin/s0/integration cf46f7c, pushed). Build under test: Desktop Windows run 42429097550 (main 9b6c879).

## Outcome
Neither (a) nor (b) exactly. This is a **product crash, a release blocker**, but it is not in the tab or
parked-window logic, and the test is not at fault.

- Root cause: ToolBarManager's 50 ms async controller-update timer runs on the main thread while a UNO bridge
  thread is inside `ToolBarManager::RemoveControllers()`, disposing those same controllers. The window
  dispose sends a cross-thread `SendMessage`, which releases the SolarMutex
  (`WinSalInstance::SendWndMessage_impl` → `SolarMutexReleaser`). The timer then calls `update()` on the
  half-disposed style box controller. `FillStyleBox` reads `m_xWidget == nullptr` and faults.
- The tab checks only set it up: the test loads and closes documents over UNO (bridge request thread), and
  the office dies a few hundred ms later. "help root exists" is just the first UNO call after the death.
  `UnknownPropertyException: cannot get value ServiceManager` is how stoc's invocation adapter reports a
  getter that failed on a dead bridge.
- Fix: a new patch `patches/libreoffice/hst-toolbar-no-update-while-removing-controllers.patch`, appended at
  the end of the series. **It needs a full build.** The test was not weakened.

## Evidence chain
1. Full text of the failure (smoke-results.json, 42443331988): `com.sun.star.beans.UnknownPropertyException:
   cannot get value ServiceManager`. soffice.err is empty; no pyuno.log.
2. History: the same test file (unchanged since 2026-10-31) passed on build 42264925378 (runs 42311795292,
   42339219450). It fails on builds 42381460249 and 42429097550.
3. Instrumented test (client-side XTerminateListener, global document events, per-close liveness, launcher
   exit code), 7 runs on build 42429097550:

| Run | Result | Office end |
|---|---|---|
| 42445821397, 42446348930, 42446842229, 42449260567, 42450562410 | crash at `open scalc` | WER event + dump, exit 0 |
| 42446055820 | **34/34 pass**; all docs closed (frames=0), office alive, terminate only from the test | clean |
| 42450104673 | **original symptom**: tabs pass, help fails | died during `doc.close(True)` of the last tab, no terminate listener call, **exit 255**, no WER/dump |

4. Exit codes explained from upstream source:
   - exit 0 with a WER event: LibreOffice's handler → `Desktop::Exception` → `SalAbort` →
     `RaiseException(0)`. Exception code 0 becomes the process exit code.
   - exit 255 with no WER: `sal/osl/w32/signal.cxx` `osl_Signal_ActKillApp` →
     `SetErrorMode(SEM_NOGPFAULTERRORBOX); exit(255)` (a fault while the handler runs).
   - So the "0 dumps" runs were crashes too. Not a clean quit: no queryTermination/notifyTermination fired.
5. Fault context. I extended `print-office-crashes.ps1` to `.cxr` at the KiUserExceptionDispatch frame and
   disassemble there. The fault at mergedlo+0x1B4E58C is `SvxStyleToolBoxControl::FillStyleBox` with the
   style-box patch's `LiveBox()` inlined:
   - `[this+1D8h]` = m_pImpl, `[Impl+30h]` = m_xVclBox, `[Impl+40h]` = m_pBox, `[this+1E0h]` = pool,
     `[this+238h]` = m_nActFamily.
   - Fault: `mov rcx,[pBox+80h]` (m_xWidget) = 0, then `mov rax,[rcx]`.
   - Registers: **rdx = m_xVclBox = 0** with m_pBox non-null. That state exists only inside
     `SvxStyleToolBoxControl::disposing()`: `disposeAndClear` has moved the VclPtr out,
     `SvxStyleBox_Impl::dispose` has reset m_xWidget, and m_pBox is not yet cleared.
6. All thread stacks (`~*kn`, run 42450562410):
   - Main thread "VCL Main": Scheduler → ToolBarManager timer → `update()` → ReBind → state → FillStyleBox
     → AV.
   - Thread 18 `cppu_threadpool::ORequestThread`: `Desktop::loadComponentFromURL` → attachFrame →
     MakeActive → `SfxDispatcher::Update_Impl` → `LayoutManager::destroyElement` → ToolBarManager
     dispose/RemoveControllers → controller dispose → `InterimItemWindow::dispose` → `ComboBox::dispose` →
     `vcl::Window::dispose` → blocked in `osl_acquireMutex` (re-taking the SolarMutex).
7. The earlier failing run 42406596300 (old build) fails at the same point, with a dump of the same timer
   chain ending in `ReBind+0x42`. In the new build the caller offset moved from `+0x829` to `+0x835`, which
   is the size of the style-box guard: that patch moved the fault from ReBind into FillStyleBox but did not
   remove it.

## Hypotheses eliminated
| Hypothesis | Evidence | Verdict |
|---|---|---|
| (a) tab close or parked windows terminate the office | No terminate listener call in the death run; run 42446055820 closes every tab (frames=0) and the office stays alive; the earlier DocumentTabs=false probe 42407121704 still crashed | eliminated |
| (b) test closes the last document, so the office quits | Same as above: closing every document does not quit the office (upstream terminates on an empty desktop only for command-line requests, `DispatchWatcher`) | eliminated |
| Clean quit through another path (extension `terminate()`) | Only the macOS move and the update installer call it; no notifyTermination | eliminated |
| Style-box patch fixes the C1 crash | Same chain still crashes in 5 of 7 runs on the build containing it | eliminated |

## Fix (needs a full build)
`hst-toolbar-no-update-while-removing-controllers.patch` (framework/inc/uielement/toolbarmanager.hxx,
framework/source/uielement/toolbarmanager.cxx; no other patch touches these files). It adds
`m_bRemovingControllers`: set for the duration of `RemoveControllers()` (ScopeGuard), and
`AsyncUpdateControllersHdl` returns while it is set. Nothing is lost: the toolbar is then being refilled
(FillToolbar updates its new controllers) or disposed. This covers both variants: the half-disposed box
(FillStyleBox) and the fully disposed controller (ReBind).
- Pristine 26.8.1.1 base, 8 context lines.
- `fresh-apply2.sh /home/wt-smoke-help …/tree-fix2`: all 244 series patches applied, `--check` shows 0 not
  applied. `tests.unit.test_apply_patches_check` OK.
- Not compiled here (Windows/LO build only).

## Test and monitoring changes (same branch)
- `tests/runtime/check-windows-smoke.py`: records the office life cycle (terminate listener, document events,
  liveness after each tab close, the test's own terminate) and the launcher exit code. Written to
  `office-lifecycle.txt` and to the failing check's detail. The checks themselves are unchanged.
- `scripts/windows/print-office-crashes.ps1`: for a fault caught by the office's own handler, prints the
  original fault context (registers, code around the fault, call sites) and every thread's stack.
- Interpreting exit codes: 255 with no dump means a crash inside the handler; 0 with a WER event means a
  handled crash.

## Commits (origin/s0/integration..fix/windows-smoke-help-root)
5773c73, 18667c0 (test life cycle), 9a58cde, cba8197 (crash report), 1fe79ee (patch + series + test label),
78ba70f (patch wording).

## Next steps
1. Merge the branch into s0/integration and run a full Windows build.
2. Dispatch windows-smoke on that build (`install_paths=true`), and rerun `commands` 3-4 times: the
   crash rate on this build is 6 of 7 runs.

## Unresolved questions
- The exit-255 run has no dump, so its faulting thread is inferred (same position and same trigger:
  documents changed over UNO). The new patch should be judged on the repeat runs.
- Why the timer is pending far more often since C1 (prior report: the HST icon themes) is still not proven.
  The patch removes the race regardless of the trigger.
- Users who close documents from the UI on the main thread do not get the SolarMutex release. Automation
  clients do, and so might in-office code that yields during a close. No crash outside UNO automation has
  been seen.

Status: DONE_WITH_CONCERNS
Summary: Product crash, not tabs and not a test bug. ToolBarManager's async update timer runs on the main
thread while a UNO request thread is disposing the toolbar's controllers with the SolarMutex released, and
the half-disposed style box controller faults (both proven from dump registers and thread stacks). A new
framework patch is appended to the series and verified to apply on a fresh tree.
Concerns/Blockers: Needs a full Windows build to verify (not dispatched, per the constraints); until then
`smoke (commands)` stays red on build 42429097550, as it should.
