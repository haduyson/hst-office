# Custom title bar (G19): paused, moved to 1.0.3

Status: WIP pushed to `feat/custom-titlebar` (worktree `/home/wt-custom-titlebar`). It is not for batch5, and nothing was sent to the integrator.

The plan with its risk list and the handover is in [plan.md](../261114-1150-custom-titlebar/plan.md).

## What exists

- `patches/libreoffice/hst-custom-titlebar.patch` is last in `series`. It contains the full Windows 10/11 implementation:
  - `WM_NCCALCSIZE`, plus `WM_NCHITTEST` hit testing that keeps drag, double-click, Aero Snap, Snap Layouts and the system menu native.
  - Caption buttons that vcl draws itself.
  - `WM_GETTITLEBARINFOEX` for UI Automation.
  - Window states that do not drift across restarts.
  - A 48 px merged row that leaves the tab row height and the banner untouched.
  - The opt-out under Tùy chọn ▸ HST Office ▸ Xem ▸ Giao diện ▸ "Dùng thanh tiêu đề của hệ điều hành", which applies live.
- Linux and macOS keep the OS title bar.
- Tests: `tests/unit/test_custom_titlebar.py` passes. `tests/runtime/check-custom-titlebar.ps1` is written but has never been run.
- README bullet and help section `giao-dien.html#thanh-tieu-de`.

## Evidence

- Fresh-apply exits 0.
- gla11y: 0 fatal, 0 broken ribbon rules.
- The full unit suite passes, apart from one flaky tempdir cleanup error that did not come back on rerun.
- clang syntax check of the Linux-compiled files against slot 2 is clean, except for generated headers that predate the patch.

## Not verified

- No build finished. The Linux `--modules` job and the Windows job were both cancelled.
- The Windows code has never been compiled.
- No HST4/HST5 runs: the only remote action was a read-only probe.
- No Windows 10 run.
