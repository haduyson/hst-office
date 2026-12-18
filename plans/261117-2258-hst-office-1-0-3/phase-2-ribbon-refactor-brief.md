# Phase 2 brief: refactor the ribbon to the locked v3 design

You are the phase-2 worker for HST Office 1.0.3, a LibreOffice-based office suite. Work autonomously until done or truly blocked. Timezone Asia/Saigon. Write reports in Vietnamese with full diacritics; keep code, commits and comments in English (conventional commits, no AI references, no plan/phase IDs in code or commits).

## Goal
The ribbon of Writer, Sheets, Slides and Draw (every main tab and every contextual tab) matches the owner-locked v3 design exactly. No command from 1.0.2 is lost or added.

## Design authority (read fully before editing)
Folder `/data/hst-agents/ribbon-103-redesign/claude-final/`:
- `de-xuat-chot-v3.md`: the decisions, screen sizes, elastic banner and rules;
- `mockup-chot-v3.html`: the layout of every tab, with a width selector. It is the source of truth for the placement, order, size and row of each item;
- `chot-v3-kiem-hinh-hoc.json` and `check_geometry.py`: the geometry checks and how they are measured;
- `review-v3/`: reference PNGs per app and width.

Earlier versions (`mockup.html`, `mockup-chot.html`, `-v2`) are superseded. Ignore them.

## Owner rules (mandatory, never break)
- Every item in a group is aligned on BOTH its top edge and its bottom edge.
- All items in a group are the same size. The only exception is Bảng tạm: Dán (large) plus one column of 3 small icons.
- A group of 4 items is laid out 2+2, never 3+1. No lone small column, and no one-button column.
- If a tab still has more than 40% free space after its groups switch to large buttons, its large buttons widen up to 96 px, all to the same width.
- The "Bảng tin HST" banner is NEVER hidden:
  - it is at least 360 px wide and at most 960 px;
  - it fills the space left over once the buttons are at full size;
  - on narrow windows, groups collapse first, so that the banner keeps its 360 px.
- Other v3 decisions:
  - "Đổi chữ hoa thường" (existing `.uno:ChangeCaseRotateCase` menu button) goes right after "Giảm cỡ chữ" in Writer, Slides and Draw;
  - KeyTips show only "Alt+Q, gõ tên lệnh";
  - "Sao chép định dạng" is icon only, and so are "Thuộc tính" and "Dạng chữ";
  - Slides › Chèn › Trang chiếu is 2 large buttons;
  - Writer Kiểu is a vertical list;
  - "Cước chú" is renamed "Ghi chú";
  - HASON TECH uses the real logo (`branding/icon-themes/hasontech-mark.svg` in the repo) and has no group title.
  
  Apply all the per-app details listed in the design docs.
- Keyboard shortcuts and accelerators stay as in 1.0.2.
- The core version is never shown to the user.
- Fix backlog bug #11 as part of this work (`/home/office/plans/261116-1554-backlog-1-0-3/plan.md`, row 11):
  - the group labels are cut at the bottom at 1920×1080 on Windows;
  - the ribbon height must come from its content plus the label;
  - the Kiểu gallery preview must fit its cell.

- Also fix backlog bug #9 (same backlog, row 9; owner merged it into this phase on 18/11):
  - after any action on a contextual tab (e.g. "Định dạng ảnh"), the ribbon jumps back to "Trang đầu";
  - it must stay on the contextual tab while the object is still selected, as in MS Office;
  - check the image, table, shape and chart contextual tabs in all 4 apps.

## Earlier attempt (reference only)
A Codex worker started this phase and was stopped by the owner, who does not trust its output. Its uncommitted diff, scripts and draft report are in `/data/hst-agents/ribbon-103-impl/codex-wip/`, and a partial tree is in `/data/hst-agents/ribbon-103-impl/tree`. You may read them for ideas, but treat them as unverified: do not apply the diff wholesale. Decide each change yourself against the design.

## Where
- Worktree `/home/wt-103-ribbon`, branch `feat/ribbon-1.0.3`. It is based on the core-upgrade branch `feat/lo-26.8.3.1` at b2dafdb6 (LibreOffice 26.8.3.1, 438 patches, all applying with fuzz 0).
- Commit and push this branch as you go. NEVER push main, never force-push, never touch `/home/office` except to write your report.
- If git metadata turns out to be read-only for you, use a separate `--git-dir` under `/data/hst-agents/ribbon-103-impl/` as the previous worker did (see `reports/phase-1-core-upgrade.md`). Record it in your report.
- The 26.8.3.1 extracted tree is at `/data/hst-upstream/libreoffice-26.8.3.1` (read-only). Build a patched scratch tree only under `/data/hst-agents/ribbon-103-impl/`; at most one, and keep it under 25 GB.
- Phase 1 may still push small fixes to `feat/lo-26.8.3.1` (its Linux/Windows builds are running now). Before your final push, merge or rebase onto the latest `origin/feat/lo-26.8.3.1` (no force-push: use a merge if the branch is already pushed).

## How the ribbon is implemented
- Notebookbar `.ui` files plus the `hst-ribbon-*`, `hst-*banner*`, `hst-ribbon-collapse-ladder`, `hst-ribbon-equal-height`, `hst-ribbon-adaptive-scaling` and `hst-ribbon-keytips-office` patches in `patches/libreoffice/series`.
- Change the existing patches in place where the intent is the same. Add new patches only for really new behaviour, placed in a sensible series position.
- Tools you can use: `scripts/ribbon/` (parity, keytips, tooltip inventory) and `tests/runtime/ribbon_*`, `check-ribbon-*`, `banner_everywhere_cases.py`.
- `tests/runtime/ribbon_mockup_rules.py` still encodes the OLD banner rule (260 to 360 px). Update the rules and their unit tests to v3: banner 360 to 960, the elastic fill, the 96 px widening and the group rules. Then use them as the acceptance check.
- Command parity is mandatory: the same 82 tabs (38 main, 44 contextual) and 2,086 command items as 1.0.2. Prove it with the parity tools and include the diff in the report.

## Rules
- Never build on this server. Build only via `bash /home/wt-build-infra/scripts/build-queue.sh submit|wait|status|compare` (see `--help`). The SHA is pinned at submit, so push first.
- Always run `scripts/patches/gla11y-fresh-tree.sh` before submitting any build with `.ui` changes.
- VM103 (Linux) is online now. HST4 (Windows build) and HST5 (Windows test) come back around 08:30. Do not wait for them idly; queue the Windows job and keep working on Linux.
- HST5 console rule: hold `C:\hst-test\console-lock.txt` (agent name and start time; wait if it exists and is less than 2 h old; delete it when done). Never touch USB tokens.
- Never copy whole build trees around. Delete scratch when done.
- No secrets in logs or reports.

## Verification (done means)
1. `apply-patches.sh --check` passes with fuzz 0 on 26.8.3.1, and gla11y is clean.
2. Linux and Windows builds are green via the queue. Then trigger macOS: `gh workflow run desktop-macos.yml --repo haduyson/hst-office --ref feat/ribbon-1.0.3 -f mode=full`, and get it green on both architectures.
3. The real app is screenshotted for every main tab of the 4 apps, at least at the widths 1280, 1366, 1470, 1536, 1920 and 2560 (Linux build; Windows on HST5 at 1920×1080, 100% and 125%). Measure with the updated rules:
   - 0 top or bottom misalignment;
   - 0 mixed sizes (Bảng tạm excepted);
   - 0 3+1 groups;
   - 0 lone columns;
   - the banner between 360 and 960 px and never hidden;
   - group labels never cut.

   Put a side-by-side of app and mockup per app at 1920 into the evidence folder `/data/hst-agents/ribbon-103-impl/evidence/`.
4. The contextual tabs (image, table, shape, chart, and so on) open and follow the same rules.
5. Command parity and keytip/accelerator parity show no loss compared to 1.0.2.
6. Unit tests in `tests/unit` that touch the ribbon pass.

## Report
Write `/home/office/plans/261117-2258-hst-office-1-0-3/reports/phase-2-ribbon-refactor.md` (Vietnamese, at most 150 lines). Update it as you go, so that a restart can resume from it. Include:
- the patches changed or added, and why;
- the build ids;
- the measurement table per app and width;
- the parity results;
- any place where the real toolkit cannot match the mockup exactly, with the closest solution chosen;
- open issues.

If something cannot follow a rule exactly, do NOT guess. Record it under Concerns with screenshots, so that the owner can decide.

End the report with:
```
Status: DONE | DONE_WITH_CONCERNS | BLOCKED
Summary: …
Concerns/Blockers: …
```
Do not start phase 3 or 4. Files other workers own (do not edit): the updater code (branch `fix/updater-1.0.3`), core bug fixes (`fix/core-bugs-1.0.3`: gtk3 file picker, avmedia, sc insert row, mail merge, welcome dialog, RTF import, OLE message, macro dialog title), and feature engines (`feat/features-engine-1.0.3`: AI, Sheets tables, booklet, `banners-online.json` schema).
