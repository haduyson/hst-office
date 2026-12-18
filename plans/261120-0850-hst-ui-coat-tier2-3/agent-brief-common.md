# Quy tắc chung cho tác tử lớp áo (S0, 20/11/2026 19:30) — English below for agents

Owner decisions: 1.0.3 WAITS for all three coat tiers (20/11 16:20). All defaults D1–D13 approved (owner-decisions.md). Dialog list approved (dialog-list.md). Owner wants every new screenshot sent immediately, so produce before/after sheets early.

## Read first (plan dir /home/office/plans/261120-0850-hst-ui-coat-tier2-3/)
plan.md, your phase file, parallelization.md (file ownership), owner-decisions.md, reports/phase-01.md (tokens, DrawRoundRect, FrameCoat switches, build convention, hst_frame_shots.py, frame "before" baseline in /data/hst-agents/coat-p01/review/), reports/layout-rulebook.md + reports/phase-10.md for dialog batches.

## Branch / patch
- Base branches: frame phases → feat/hst-ui-coat-tokens @894407fc; dialog batches → feat/hst-ui-coat-dialog-spacing @e6f6821f (merge feat/hst-ui-coat-tokens into your branch if you need layout:: tokens).
- Exactly one new patch per phase: patches/libreoffice/hst-ui-coat-<name>.patch. Never edit series, translations/**/*.po, l10n/vi-overrides.jsonl, solenv/sanitizers/ui/*.suppr on your feat/ branch. For queue builds use the throwaway branch build/<phase> = your head + ONE commit adding the needed series lines (phase-01 convention). Never merge build/ branches.
- Only files your phase owns (parallelization.md). Shared makefiles: one line each, phase 15 reconciles.
- Worktree: /home/wt/<your-phase-name> (never /home/wt-*). Push, then `git worktree remove` when you finish.

## Builds and disk
- Only `bash /home/wt-build-infra/scripts/build-queue.sh submit ...` at priority 0; never build on this server. Windows builders: hst3/hst4/hst5 (queue picks). Use unit-test/no-package jobs when you don't need a package.
- /data must stay ≥17 GB free (7 agents build at once tonight): pin only your final evidence build, delete your own extracts/scratch, never touch others' pins/folders.

## Test PCs
- `python3 /home/wt-realwin-102/tests/realwin/remote.py`; console lock C:\hst-test\console-lock.txt, ≤20 min per turn, and your runner STOPS if the lock is busy; kiemtra console only; scrubbed env (no URE_BOOTSTRAP/UNO_PATH/PYTHONHOME/PYTHONPATH); no synthetic clicks on HST4; restore scaling; quit the app on the main thread (/data/hst-agents/common-rules-103.md). Test PCs available (owner 20/11 19:45): HST1, HST3, HST4, HST5 — spread your runs across them, each with its own console lock. HST1 has a VNPT-CA USB token: never touch it, never install printers/drivers there; phase 15 performance runs on HST1 have priority. Never touch USB tokens.
- EVERY Linux office launch (soffice/UITest/UNO/shots/probes) MUST go through tests/runtime/no-hst-telemetry.sh (branch test/no-telemetry-launch). 20/11 19:30–20:05 unwrapped runs posted 1.0.3 banner impressions; check your harness scripts now.

## Quality
Red/green tests; gla11y clean, no new suppressions; patch fuzz 0 on the full series + its prerequisites; High Contrast turns the coat off; keyboard, accessible names, Vietnamese text unchanged; nothing slower (measure where cheap). Codex (`/root/.local/bin/codex exec -m gpt-6.2-astra|gpt-6.2-sol`): you review every Codex diff before accepting; Codex and Claude never own the same file. Cross-review your own diff once with Codex Sol.

## Output
- Before/after shots: Windows + Linux, light/dark, 100/125 %, under /data/hst-agents/<phase>/review/, plus ONE side-by-side PNG in reports/ (readable at a glance; crops, not thumbnails). Send me (S0) a short message as soon as the first sheet exists.
- Report reports/phase-NN.md (Vietnamese per common rules); update only your row in plan.md.
- Never print secrets. Stop every process you start. Never touch rc/1.0.3 or main.
- End with: Status / Summary / Concerns.

## Cross-batch margin rule (S0, 20/11 20:00 — binding for batches A/B/C/D)
Rulebook L5 / DialogMargin 12: tabbed dialogs keep the shell border_width 6 and EVERY tab page root gets border_width 12; dialogs without tabs get border_width 12; wizards (chart, function) keep 6 on the shell and their step pages get 12 where the 1366×768 fit allows (fit wins, report exceptions). Pages shared across batches in one dialog (e.g. Sheets Page Setup, chart Format Selection) must follow this so tabs don't jump.

## Build discipline (owner 20/11 19:42 — binding)
Today 139 queue jobs: 30 cancelled, 9 failed. From now: (1) submit only after a complete, locally-tested change set — batch your fixes, don't build after every small edit; (2) no cancel-and-resubmit churn: if a newer fix is ready while a build runs, let the running one finish unless it is proven useless; (3) use test-only/no-package jobs until you need a package for shots; (4) one Windows package build per phase per round, shared by all your Windows shots; (5) wait for completion with a single blocking wait/notification — no polling loops that re-read logs; (6) read only the failing tail of a build log.

## HST4 (owner 20/11 20:25 — binding)
GUI runs on HST4 are allowed in the ADMIN console session (no kiemtra session there) with 3 limits: (1) start only when the console has had no input ≥10 min (interactive-task.ps1 -IdleMinutes 10); (2) 100 % only, never change display scaling (125 % runs go to HST1/HST3/HST5); (3) old rules stay: no synthetic clicks, own HST profile under C:\hst-test, console lock ≤20 min, quit every app after the turn. Owner says HST4 is always idle.

- Cấm build nhánh refactor/hst-l10n-catalog trên khe dùng chung cho tới khi hạ tầng build có bước chặn 0c5316a0 (S0, 20/11 22:05).
