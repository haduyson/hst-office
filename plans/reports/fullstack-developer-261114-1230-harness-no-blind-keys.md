# Harness: no blind keys (fix/harness-no-blind-keys)

Status: DONE. Pushed at `bcebaebd` (the first pass was `a2a99d9d`) (based on origin/rc/1.0.2-batch5). Only tests changed, so no build was submitted.

## Incident context
HST5 was powered off at 11:20 by a shutdown from kiemtra's session. That matches keys landing on the empty desktop: Alt+F4 opens "Shut Down Windows" and Enter confirms it. Before this fix, the harness sent SendInput to whatever window had focus. `close_dialog` was the main risk: when endExecute failed it pressed Escape into the foreground window.

## Audit: key and click senders that did not verify their target (before the fix)
| Site (origin/rc/1.0.2-batch5) | What it sent | Fix |
|---|---|---|
| tests/runtime/windows_gui.py:77 `foreground()` | VK_MENU (Alt) into any foreground window | Gated: Alt is pressed only when an HST window is already in front |
| tests/runtime/windows_gui.py:148-161 `key_press`/`keys` | SendInput keys to the foreground window | Gated before every key |
| tests/runtime/windows_gui.py:404-411 `close_dialog` | Escape into the foreground window after endExecute failed | WM_CLOSE to the dialog's own HWND, then endExecute, never a key |
| tests/runtime/windows_gui.py:132,138,420 `click`/`drag`/`activate` | Clicks at a screen point, whatever window was there | The window under the point must be ours |
| tests/runtime/windows_smoke_ui.py:39-46 `close_dialog` | `SendKeys::SendWait('{ESC}')` to the foreground window | Delegates to the WM_CLOSE close_dialog |
| tests/runtime/screen_grab_gdi.py:105-113 `chord` | Unverified SendInput chord | Removed; the caller uses gated `wg.chord(..., target=hwnd)` |
| tests/runtime/check-windows-tab-switch-flash.py:119 | Ctrl+Alt+. through the old chord | Now `wg.chord(..., target=hwnd, front=False)` |
| tests/runtime/check-windows-options-pages.py:136-141 | Escape fallback | Now `wg.close_hwnd` (WM_CLOSE) |
| tests/runtime/check-windows-transparent-rects.py:104 | Escape to close Text Import | Now `wg.close_hwnd(window[0])` |
| tests/runtime/check-windows-nd30-type-hover.py:101,106 | Down and Escape | Now `target=hwnd, front=False` |
| tests/runtime/check-windows-startup-prompts.py:163-167 | Tab, Space, Escape after `activate` | Not edited (the file is 230 lines). It is still gated, because `keys()` with no target requires an HST foreground window |
| tests/runtime/r1auto/native.py:34,38-53 `win_event`/`keyboard` (Windows) | SendInput keys and Unicode text | Each key-down is gated; Alt+F4 and Windows keys are refused; key-ups are always sent so no key stays held |
| tests/runtime/r1auto/native.py:78-86 `pointer click` | Click at any point | Point gated |
| tests/runtime/r1auto/windows_focus.py:46, open_routes_windows.py:90-100 | Alt press before SetForegroundWindow | `guard.bring_to_front` (no key unless an HST window is in front) |
| tests/runtime/citations_dialogs_win32.py:126-157 | WM_KEYDOWN posted to a given HWND (targeted, not the foreground window) | Now also requires that HWND to be ours |

The following were checked and are not a risk:
- X11/xdotool drivers (check-vba-editor, check-nd30-search, vietnamese_utilities_*, citations_dialogs_x11) run on Linux only.
- WScript.Shell in windows-own-session-task.ps1, citations-dialogs-own-session.ps1 and scripts/windows/check-app-*.ps1 runs commands or creates shortcuts. It sends no keys.
- pywinauto in r1auto (explorer, print, tree, install) reads UIA trees and clicks Explorer menus, with no keys.
- tests/realwin/* (branch test/real-windows) only posts WM_CLOSE to office HWNDs (session_windows.py:90).
- No script calls shutdown, Stop-Computer or Restart-Computer.

## Design: one input gate
`tests/runtime/windows_gui_guard.py` is pure logic over a small api object, so it can be unit-tested with fakes. Its rules:
- **Refused windows:** a window is refused when any of these holds:
  - it is HWND 0;
  - it is the desktop or shell window;
  - its class is in SHELL_CLASSES (Progman, WorkerW, Shell_TrayWnd, #32770, task switcher and others);
  - its class does not start with SAL;
  - its process image is not `soffice.bin`.
- **Re-check before each key:** `check_foreground(target)` re-reads the foreground window immediately before each key. It raises `BlockedInput`, and nothing is sent, when that window is refused or belongs to a different process than `target`.
- **Clicks:** `check_point(x, y)` applies the same rules to the top-level window under a click.
- **Forbidden chords:** `check_chord` always refuses Alt+F4, the Windows keys, Apps and Sleep.
- **Foreground:** `bring_to_front` tries a plain SetForegroundWindow first, then AttachThreadInput. It presses Alt only if an HST window is already in front.
- **Closing:** `close_window` posts WM_CLOSE only to a window that passes the rules.

## Module and API changes (for rebasing)
The `windows_gui` facade keeps every name callers used before, plus `user32`. The new modules are:
- `windows_gui_win32`: office_windows, find_window, hwnd_of, window_rect, client_origin, and the Win32 api.
- `windows_gui_guard`: BlockedInput, is_ours, refusal, check_foreground, check_point, check_chord, bring_to_front, close_window, wait_gone.
- `windows_gui_input`: VK, keys, key_press, chord, click, drag, mouse_move, foreground, activate, screenshot.
- `windows_gui_dialogs`: dialogs, window_title, dialog_hwnd, close_hwnd, close_dialog, dismiss_startup.
- `windows_gui_office`: WinOffice.
- `windows_gui_a11y`: walk, showing, find_named, texts, press.

Behaviour changes that other agents' checks may hit:
- `wg.keys(*names, target=None, front=True)`, `wg.key_press(vk, target=None, front=True)` and the new `wg.chord(*vks, target=None, front=True)` raise `wg.BlockedInput` instead of sending when the foreground window is not ours. With `target`, the window is brought to the front once (unless `front=False`) and must be in the same process.
- `wg.close_dialog(window)` posts WM_CLOSE to the dialog HWND (up to two attempts), falls back to endExecute, and never sends keys. It returns "wm_close", "endExecute" or "open".
- New `wg.close_hwnd(hwnd)`, `wg.dialog_hwnd(window)`, `wg.is_ours(hwnd)`.
- `wg.foreground(hwnd)` and `wg.activate(hwnd)` return False for a window that is not ours, without doing anything.
- `screen_grab_gdi.chord` was removed.
- In a disconnected own-session task the foreground window is 0, so keys are now refused (BlockedInput). Before, SendInput went nowhere in that case. Checks that need real keys still need a connected desktop.

## Verification
- **Unit tests:** `tests/unit/test_windows_harness_input_guard.py` has 16 tests using fakes (`windows_input_fakes.py`), and all pass. They show:
  - no key and no click reaches the desktop, taskbar, WorkerW, the Shut Down dialog, Explorer or a foreign SAL window;
  - the foreground is re-checked between keys (Enter is not sent after the dialog closed);
  - Alt+F4 is refused even into an office window;
  - close_dialog posts WM_CLOSE with no SendInput;
  - the r1auto native keyboard and click paths are gated.
- **Related unit tests:** the r1_auto, tab-switch, ui-mode and authored-lines tests pass. The authored-lines gate reports 19 files checked and 0 failures.
- **HST4 run:** kiemtra's own-session task (never the Admin session), install `D:\hst-test\batch5\inst`, port 23971. `check-windows-ui-mode-tabs` gave EXIT=0 with 7 checks and 0 failed. The start-up dialog was closed by the new close_dialog.
- **HST4 probe:** same session, port 23972.
  - Tip of the Day, Paragraph and Page dialogs were all closed with `wm_close`, and every dispatch returned.
  - The start-up "Thiết lập trang: Kiểu dáng trang mặc định" (page style) dialog was also closed, and the office kept working afterwards. It is the dialog type that endExecute crashes.
  - The desktop and taskbar were refused, `foreground(shell)` returned False, and Alt+F4 was refused.
  - In the first probe run Paragraph needed the endExecute fallback, which led to the second WM_CLOSE attempt.
- **Cleanup:** the probe left one soffice.bin (its own profile, port 23972) behind, and I stopped it. No harness-keys processes are left on HST4. Files are in `C:\hst-test\harness-keys`.

## Follow-up: input and stop tied to the harness's own office (`bcebaebd`)
- **What changed:**
  - New `tests/runtime/windows_gui_processes.py`. It finds the soffice.bin processes whose `-env:UserInstallation` is the office's own profile URL, by querying Win32_Process through PowerShell. The match is exact: a profile `.../p` never matches `.../p2`. It also provides `terminate(url)`, which asks first, then forces `taskkill` on whatever remains. PIDs are looked up again before each step, so a reused PID of another process is never hit. `ProfileOwner(url).owns(pid)` caches PIDs and looks them up again when it sees an unknown PID, so it follows a first-start restart.
  - `windows_gui_guard.register_owner/unregister_owner`. While an owner is registered, a soffice.bin window it does not own is refused like any foreign window. This applies to keys with or without `target`, to clicks, to WM_CLOSE and to the Alt unlock.
  - `WinOffice.start` registers its owner. `WinOffice.stop` unregisters it, then ends the profile's leftover soffice.bin (recorded in `office.leftover`). New `WinOffice.bin_pids_of_profile()`.
- **Unit tests:** `tests/unit/test_windows_harness_office_ownership.py` has 8 tests, and all pass. They cover:
  - exact profile matching;
  - terminate killing only our PIDs, politely first and then by force;
  - the owner following a restart;
  - keys, clicks and WM_CLOSE refused for another office on the same desktop;
  - `stop()` ending our restarted soffice.bin while another agent's office and the owner's office stay untouched.

  The earlier 16 tests still pass, and the line gate reports 21 files checked and 0 failures.
- **HST4 run** (own-session task):
  - Probe: own soffice.bin was [22476], out of [14264 (Admin's), 17088 (another agent's), 22476]. After stop, our profile had no soffice.bin left, no owner was registered, and 14264 and 17088 were untouched.
  - `check-windows-ui-mode-tabs` gave EXIT=0, 7 checks and 0 failed. No harness-keys processes were left afterwards.

## Unresolved questions
- None. Both earlier questions (the leftover soffice.bin after a restart, and input tied to our own office) are resolved by the follow-up. The restart path itself was not reproduced on HST4 this time, because the launcher stayed alive. It is covered by the unit tests, and an earlier probe showed that such a leftover keeps the profile in its command line.
