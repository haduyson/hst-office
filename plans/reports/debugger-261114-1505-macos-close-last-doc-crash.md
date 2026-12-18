# macOS: closing the last document over UNO crashes in AquaSalMenu::setDefaultMenu

Branch `fix/macos-close-last-doc-crash` (from `rc/1.0.2-batch5` 4846cf97), commits 629b2ecb (check) and f2b16b9f (fix).

## Outcome

This bug comes from upstream LibreOffice and is not a batch5 regression. Baseline run 43574225817, against the 1.0.1 build 43060602039, crashes identically at `setDefaultMenu+128`. The root cause is proven: the application's main menu (`SalNSMainMenu`) was deallocated while still in use. A 1-line patch fixes it by keeping the main menu alive for the life of the application.

## Evidence chain (probe run 43575942236 on build 43559065576, branch version of the probe)

1. A new check, `tests/runtime/check-close-last-doc.py`, reproduces the crash on its first case. The office runs headless, a Writer document is created over UNO and then closed with `close(True)`. The result is Signal 11 in `setDefaultMenu`, `DisposedException` on the Python side, and office exit -6.
2. The static disassembly (`lldb disassemble --name AquaSalMenu::setDefaultMenu`) shows `unsetMainMenu()` inlined:
   `+100 mainMenu -> x20; +116 [NSApp setMainMenu:nil]; +124 [x20 numberOfItems]`. The crash return address +128 is exactly the `numberOfItems` sent right after `setMainMenu:nil`.
3. With `NSZombieEnabled=YES`, the run prints `-[SalNSMainMenu numberOfItems]: message sent to deallocated instance 0x6000002bf6c0`.
4. In the source (`vcl/osx/salmenu.cxx`, pristine upstream; none of our patches touch it), `initAppMenu` creates the main menu with `[[[SalNSMainMenu alloc] initWithTitle:] autorelease]`, so NSApp holds the only reference. Each menubar `AquaSalMenu` aliases it (`mpMenu = [NSApp mainMenu]`) without retaining it. `unsetMainMenu()` sets the main menu to nil before it removes the items. In headless mode no drawn menu bar holds the menu, so it is freed there. The call path is: the last document's menubar is destroyed (`~AquaSalMenu`, `pCurrentMenuBar == this`), which calls `setDefaultMenu()` on the UNO thread; that call runs on the main thread through `OSX_SALDATA_RUNINMAIN` inside `AquaSalYieldMutex::doAcquire`, which matches the reported stack.

## Hypotheses ruled out

- **A batch5 patch (banner, backstage, window modes, Start Center, menubar):** ruled out because the 1.0.1 build crashes the same way, and `grep` finds no patch that modifies `vcl/osx/salmenu.cxx`.
- **A dangling fallback menu item (`maFallbackMenu`, ShutdownIcon):** ruled out because the crash happens at +124/128, before the fallback loop (+212 and later), and the zombie is a `SalNSMainMenu`, not an `NSMenuItem`.
- **A dangling `AquaSalMenu` or a null `GetSalData()`:** ruled out because `setDefaultMenu` is static and the faulting instruction is the `objc_msgSend` to the menu.

## Fix

The new patch `patches/libreoffice/hst-macos-main-menu-lifetime.patch` is appended to the series. It removes the `autorelease` on the main menu in `initAppMenu`, with a comment explaining why. This is the only `setMainMenu:` with a new object (checked by grep in vcl/osx, sfx2 and desktop), so a single main menu exists for the whole process. Keeping it fixes every alias at once: the menubar `mpMenu`, `setDefaultMenu` and `unsetMainMenu`. The cost is one object that is never freed, at process exit. `fresh-apply2.sh` ends with 0, and the patched tree shows the change at `vcl/osx/salmenu.cxx:138`.

## Regression checks

- **Runtime check:** `tests/runtime/check-close-last-doc.py` creates a Writer, Calc, Writer, Writer-dispose and Impress document, each as the only document, closes it over UNO, then queries the Desktop.
- **Probe workflow:** `.github/workflows/macos-save-replace-probe.yml` gets two new steps. "Check closing the last document" runs with `always()`. When it fails, "Diagnose the close crash" captures the zombie run and the disassembly.
- **Unit test:** `tests/unit/test_macos_main_menu_lifetime.py` checks the patch, its place in the series and the probe wiring. The full `tests/unit` suite passes (2114 tests, OK).
- **No Cppunit test:** headless macOS menu ownership cannot run in our CppunitTests, because build-queue has no macOS and the CI runs no vcl macOS unit tests.

## Verification on a fixed macOS build

The combined run is desktop run 43577101637, on `ci/macos-b5-f2b16b9`, which is exactly f2b16b9f (batch5 4846cf97 plus this fix). The arm64 build succeeded. The x86_64 build failed at Collect dmg with dmgbuild "hdiutil: couldn't eject disk34 - Resource busy". That is a runner flake, and the integrator reran the job.

| Check | Before (build 43559065576, probe run 43575942236) | After (build 43577101637, probe run 43588420572) |
|---|---|---|
| save-replace probe | Signal 11 in `setDefaultMenu` at the first `make_docx` close | 11 checks, 0 failed |
| check-close-last-doc | FAIL on the first case (Writer close), office exit -6 | 5 cases, 0 failed, 0 frames left, office exit 0 |
| app-launchers probe, run 43588423004 | not run | success |

I did not build Linux or Windows: the change is in vcl/osx only, and fresh-apply already proves the series applies.

## Merge

The integrator merged the branch into `rc/1.0.2-batch5` as 1e5afece. In the follow-up commit 82016720 the integrator changed the probe step: `pkill ... || true` became `if pgrep ...; then pkill ...; sleep 2; fi`, because check-workflows refuses `|| true`. r1-auto-macos run 43595338825 failed only at its signature-record step, because the rc dmg is unsigned by design; that is unrelated to this fix. Its old-profile job passed.

## Open questions

- Why does the GUI mode not crash? The likely reason is that AppKit's displayed menu bar keeps its own reference to the main menu, but this is not proven. The fix covers both modes either way.
