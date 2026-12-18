# Quality workflow green again: fullstack-developer report

Date: 2026-11-11 (Asia/Saigon)
Branch: `fix/quality-green` (worktree `/home/wt-quality`, based on origin/main 54b53ec), one commit `5457e8b`
Draft PR: https://github.com/haduyson/hst-office/pull/2 (not merged)
**Green Quality run: 42998176581** (pull_request event, head 5457e8b). The log reports "Quality: 162 commands executed, 0 failures" and "Authored Python: 15 files checked, 0 failures".

## Root causes (from job 130391670955, run 42981163784 at 54b53ec)

The run had three failures:

1. `check-authored-lines.py`: six files were over 199 lines.
2. `test_check_ribbon_scaling_judging` (errors=2) and `test_r1_auto_watermark` (errors=16) both failed with `ModuleNotFoundError: No module named 'numpy'`. The job installs `requirements-templates.lock`, and that lock had no numpy.
3. The line "neither msiinfo (msitools) nor msilib is available" was **not a failure**. It is stdout from the passing test `test_check_msi_coexist.test_empty_or_unreadable_msi_fails`, which expects `main()` to return 1 for a missing MSI. The errors=16 and errors=2 counts come from numpy, not msiinfo. So msitools was not installed and no skip was added.

## Changes

- **numpy**: `numpy==2.2.6` is added to `requirements-templates.txt` and, with hashes, to `requirements-templates.lock`. This is the same pin as `tests/runtime/r1auto/requirements.txt`. The entry is hand-spliced from `uv pip compile --generate-hashes`, and no other pins changed. I checked it with `pip --require-hashes` in a clean venv. The THIRD_PARTY_NOTICES row now lists NumPy (BSD-3-Clause). The tests now run instead of being skipped, which matches their intent of exercising real numpy logic.
- **Splits** (every file is now at most 197 lines):
  - `scripts/build-extensions.py` (116 lines) keeps a new `scripts/extension_package_files.py` (121): entry times, notices, release.json, description.xml stamp and templates. The duplicated write-hst-version loader is now one `_versions()` helper. Names the tests use (`entry_time`, `FIXED_TIME`, `ENTRY_TIME_SPAN`, `release_json`) are re-exported. A `sys.path` insert keeps `python -I` working.
  - `scripts/check-workflows.py` (182) keeps a new `scripts/workflow_build_rules.py` (127) holding the macOS, Windows and Linux build rules, the signing job rule, the release rule and `dispatch_inputs()`.
  - `scripts/perf/startup-timing.py` (177) keeps a new `scripts/perf/startup_evidence.py` (43): png_size, profile_facts and screenshot.
  - `scripts/perf/startup_window_samplers.py` (140) keeps a new `scripts/perf/startup_window_sampler_x11.py` (95), which is loaded lazily on Linux.
  - `tests/runtime/r1auto/open_routes.py` (196) keeps three new modules: `open_routes_fixtures.py`, `open_routes_system.py` (default profile, recovery scrub, registry) and `open_routes_watch.py` (painted, watch, unblock, now functions that take `out`).
  - `tests/runtime/r1auto/open_routes_windows.py` (180) keeps a new `open_routes_explorer.py` (164) with ShellExecuteEx and the Explorer driver.
- `scripts/release/macos-commit-paths.sh` now also allows `scripts/workflow_build_rules.py`, so splitting the checker does not narrow the "CI definitions and their checker" rule. The new test `tests/unit/test_macos_commit_paths_checker.py` covers it. I did not touch `test_check_workflows.py` (346 lines): editing it would bring that legacy file under the line gate.
- No workflow file changed, so the dispatch inputs and triggers are the same. `patches/`, extension runtime code and the build are untouched.

## Verification

- Behaviour stays the same:
  - The `.oxt` built by the old and new `build-extensions.py` has the same sha256 in normal mode (d44872d4…) and with `--update-test-mode` (1083bb16…).
  - An AST comparison of every old and new definition shows only the intended changes: moved imports, `watch`/`unblock` taking `out`, the `_versions()` dedupe, and the `dispatch_inputs()` helper.
  - The new modules pass `ruff --select F,E9`.
- Local results:
  - `python3 -m unittest discover -s tests/unit`: 1175 tests OK (skipped=10).
  - `python3 scripts/check-workflows.py`: ok, 20 workflows.
  - `scripts/check-authored-lines.py`: 0 failures.
  - `bash scripts/ci-quality.sh`: 162 commands, 0 failures.
  - The two numpy tests pass under numpy 2.2.6 in a venv.
- CI: run 42998176581 succeeded.

Status: DONE_WITH_CONCERNS
Summary: Quality is green on fix/quality-green (run 42998176581, draft PR #2). The fixes are behaviour-preserving splits of six oversized files and a hash-pinned numpy in the quality lock. The msiinfo message was expected test output, not a failure.
Concerns/Blockers: (1) Quality has no workflow_dispatch, and check-workflows.py requires its triggers to be exactly push and pull_request, so I opened draft PR #2 to run it. Close it or keep it for review as you prefer. (2) The windows-only r1auto and perf modules could not run here. Equivalence rests on the AST comparison and import checks. A real r1-auto-windows or startup-timing dispatch would confirm it at runtime. (3) The macos-commit-paths allowlist was widened by exactly one file, the checker's new rules module. Please confirm that is acceptable.
