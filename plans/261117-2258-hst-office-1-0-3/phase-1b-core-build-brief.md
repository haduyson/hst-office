# Phase 1b brief: build, test and smoke the 26.8.3.1 core upgrade

You continue phase 1 of HST Office 1.0.3. First read the previous report: `/home/office/plans/261117-2258-hst-office-1-0-3/reports/phase-1-core-upgrade.md`. Also read the original brief, `phase-1-core-upgrade-brief.md` in the same plan folder; all its rules still apply. Write reports in Vietnamese with full diacritics.

## State
- The coordinator committed and pushed your work as `1c77b3df` on `feat/lo-26.8.3.1` (worktree `/home/wt-103-core`).
- Git metadata is now writable for you: `/home/office/.git` is added to your sandbox. Commit and push this branch yourself. Never push main, never force-push.
- Evidence so far: `/data/hst-agents/core-upgrade-103/evidence/`, including the 64 baseline test targets.

## Do
1. Submit Linux + Windows builds of the branch head via `bash /home/wt-build-infra/scripts/build-queue.sh submit`. In the same way, submit the 64 CppunitTest targets for both the baseline SHA `25a1c42b` and the branch. Then run `compare`.
2. Fix every build or test failure caused by the upgrade, with minimal, intent-preserving patch changes. Commit, push and resubmit until green, with no new test failures compared to the baseline. Flaky tests: rerun once, and record them.
3. Trigger macOS: `gh workflow run desktop-macos.yml --repo haduyson/hst-office --ref feat/lo-26.8.3.1 -f mode=full`. Watch it with `gh run watch` or poll it, and fix failures.
4. Smoke test the Windows build on HST5 and the Linux build on VM103 or in a container, using the repo's existing smoke/probe tools (`scripts/`, `tests/runtime`, `scripts/probe-runner.py`). Check:
   - Writer/Sheets/Slides/Draw start;
   - docx/xlsx/pptx open and round-trip;
   - the ribbon matches 1.0.2;
   - PDF export works, and PDF signing UI opens;
   - About shows no engine version.

   HST5 console rule: hold `C:\hst-test\console-lock.txt` (agent name + start time; wait if it is present and < 2 h old; delete it when done). Never touch USB tokens.
5. Retry the 2 sandbox-blocked tests if the environment allows. Otherwise run them inside a build-queue test job.
6. Keep updating the report (≤ 150 lines) with the build ids, the compare results, the macOS run URL, the smoke results and the fixes.

## Done means
- Linux, Windows and macOS (both architectures) builds are green.
- The test compare shows no new failures.
- The smoke tests pass.
- The report ends with `Status: DONE | DONE_WITH_CONCERNS | BLOCKED`, `Summary`, `Concerns/Blockers`.

Do not start phase 2 (ribbon). Stop when phase 1 is done.
