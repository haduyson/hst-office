# Phase 4g brief: ribbon customization + "Sử dụng gần đây" tab (HST-owned module)

You are the phase-4g worker for HST Office 1.0.3, a LibreOffice-based office suite. Work autonomously until done or truly blocked.
- Working directory `/home/office`, timezone Asia/Saigon, locale C.UTF-8.
- Write reports in Vietnamese with full diacritics.
- Code, comments and commits are in English: conventional commits, no AI references, no plan or phase IDs.

First read `/data/hst-agents/common-rules-103.md` (shared rules: build queue, GitHub Linux builds, HST5 console lock, thin-hook rule, clean-room rule) and `/home/office/README.md`.

## Owner decision (18/11/2026 15:05)
Both features ship in 1.0.3.

They must be built as HST's own, reusable module, kept apart from LibreOffice, because HST plans to become independent of the LibreOffice code base later. Mandatory consequences:
- **Thin-hook rule:**
  - only minimal hooks in LibreOffice files;
  - all logic goes in NEW HST files with `SPDX-License-Identifier: LicenseRef-HST-Proprietary`;
  - report hook lines vs HST-owned lines.
- **Toolkit-neutral core.** Put the data model in a core that does not include VCL, sfx2, svx or UNO headers. That covers:
  - the ribbon customization model, its JSON schema and its merge with the default layout;
  - the usage history store and its ranking.

  Use only the C++ standard library, plus `rtl`/`sal` strings if needed. A thin adapter layer connects that core to LibreOffice (notebookbar, dispatch, profile paths). Suggested layout:
  - `hst/ribbon/core/` for the reusable, LibreOffice-free core;
  - `hst/ribbon/lo/` for the adapters.

  If the build system makes a top-level `hst/` module awkward, use a new gbuild module directory. Explain the choice in the report.
- **No LibreOffice code copied.** The features are HST's own designs. LibreOffice's "Customize notebookbar" dialog may be used as a hook point, but do not reuse its implementation.

## Feature A: customize the ribbon
Scope, matching the owner-approved levels 1 and 2:
1. **Custom tabs and groups.** The user creates their own tab(s), named e.g. "Của tôi", with groups. They add any command from the app's command list, reorder the commands, and rename tabs and groups.
2. **Built-in tabs.** The user can hide or show commands and groups in the built-in tabs and change their order.
3. **"Đặt lại mặc định"** for one tab, or for everything.
4. **Export and import** the configuration as a file, so a school or office can share one ribbon across many machines.

Behaviour rules:
- The user picks only commands and their order. Positions, sizes and rows are always computed by the v3 packer and layout, so every owner rule keeps holding. The rules are in `/data/hst-agents/ribbon-103-redesign/claude-final/de-xuat-chot-v3.md` and `tests/runtime/ribbon_mockup_rules.py`:
  - top and bottom edges aligned;
  - one size per group;
  - 4 items laid out 2+2, never 3+1;
  - no lone column;
  - the banner is never hidden and stays 360–960 px;
  - collapse ladder.
- Entry points:
  - right-click on the ribbon › "Tùy chỉnh ribbon…";
  - Tùy chọn › HST Office › "Tùy chỉnh ribbon".

  The UI is Vietnamese, with English strings for the English UI.
- KeyTips (Alt+...) for custom and reordered items are generated automatically. Built-in KeyTips stay unchanged where the command remains.
- The configuration is stored per app in the user profile. A broken or unknown config entry must never break the ribbon: skip it and fall back to the default.
- The quick access toolbar (`hst-ribbon-adaptive-qat.patch`) already exists. Keep it working and independent.

## Feature B: tab "Sử dụng gần đây" (Recently used)
- A tab placed right after "Trang đầu" in Writer, Sheets, Slides and Draw.
- It shows the commands this user ran in that app in the last 30 days, ranked by frequency with recency weighting. It counts commands run from the ribbon, menus, keyboard shortcuts and the quick access toolbar.
- The commands are grouped sensibly, for example by their home tab or category, and laid out by the same v3 packer and rules. It shows only as many commands as fit at the current width; the banner rule still holds.
- Exclude noise commands: navigation, cursor moves, typing, Undo/Redo, Save, scroll and zoom ticks, and the like. Document the exclusion list in code.
- When the history is empty (fresh profile), show a friendly empty state, e.g. "Các lệnh bạn dùng sẽ xuất hiện ở đây". The tab never collapses into nothing.
- **Privacy:**
  - the history is stored only locally in the user profile;
  - it is never sent anywhere, including no telemetry;
  - it can be cleared ("Xóa lịch sử") and turned off in Tùy chọn › HST Office;
  - entries older than 30 days are pruned;
  - it has a size cap.
- **Performance:** recording a command must not add noticeable latency (target < 1 ms per dispatch, no disk write per command; batch the writes). Do not refresh the tab layout on every command; refresh it when the tab is shown or on a timer.
- The tab is not shown when the user turned the feature off.

## Where
- **Branch:** `feat/ribbon-custom-1.0.3`. It is based on `feat/ribbon-1.0.3` @ a579b7e9 (v3 ribbon, in progress by another worker, ribbon-103).
- **Worktree:** `/home/wt-103-ribbon-custom`. Commit and push this branch. Never push main, never force-push.
- **Coordination:** the ribbon-103 worker is still changing `hst-ribbon-v3-layout.patch` and the notebookbar .ui files.
  - Put your hooks in NEW patches placed after the v3 ribbon patches in `series`.
  - Avoid editing ribbon-103's patches. If you need a change in them, ask the coordinator (S0) via your report or messages, not by editing.
  - Merge `origin/feat/ribbon-1.0.3` into your branch regularly (no rebase, since your branch is pushed).
- **Scratch:** only under `/data/hst-agents/ribbon-custom-103/`. Use one patched tree at most, under 25 GB. Never copy whole build trees. Extract any pristine copy from `/data/hst-upstream/dl-26.8.3.1/` tarballs; `/data/hst-upstream/libreoffice-26.8.3.1` is partly patched.

## Build and test
- Never build on this server.
- **Test and module builds:** `bash /home/wt-build-infra/scripts/build-queue.sh submit --platform linux --ref <branch> --modules ... --test ...`. VM103 now has 6 slots.
- **Linux package builds:** use GitHub, `gh workflow run desktop-linux.yml --repo haduyson/hst-office --ref feat/ribbon-custom-1.0.3 -f mode=full`. Check the per-branch concurrency line first (common rules).
- **Windows:** use the queue (`--platform windows`). Test on HST5 under the console lock, and re-check that the lock is still yours before every console start.
- Run `scripts/patches/gla11y-fresh-tree.sh` before any build with `.ui` changes.
- **Tests:**
  - CppunitTests for the core model: config parse/merge/fallback, the usage store (prune, cap, ranking, exclusion) and the export/import round trip.
  - Python unit tests for any extension-side UI.
  - A runtime check (AT-SPI on Linux and/or HST5) that the "Sử dụng gần đây" tab appears after Trang đầu and fills after running commands, and that a custom tab appears and follows the v3 rules (run `ribbon_mockup_rules.py` measurements).
- **Command parity:** with default settings, the ribbon must still have the same commands as before. The only addition is the new tab. Prove it with the parity tools.

## Done means
1. Both features work in Writer, Sheets, Slides and Draw on Linux and Windows. Draw currently has a known no-ribbon bug (backlog #20, being fixed on `feat/lo-26.8.3.1`); verify Draw once that fix is merged.
2. The core module builds with no LibreOffice UI headers. Show the include check in the report.
3. The tests are green via the queue, and the v3 rule measurements show no violations with a custom tab and with the recent tab.
4. A fresh profile behaves exactly like the default v3 ribbon plus the recent tab in its empty state.

## Report
Write `/home/office/plans/261117-2258-hst-office-1-0-3/reports/phase-4g-ribbon-customize-recent.md` (Vietnamese, at most 150 lines) and update it as you go. Include:
- the module layout and the hook vs HST-owned line counts;
- the build ids and test results;
- screenshots under `/data/hst-agents/ribbon-custom-103/evidence/`;
- open issues.

End the report with:

```
Status: DONE | DONE_WITH_CONCERNS | BLOCKED
Summary: …
Concerns/Blockers: …
```

Do not guess on product decisions. Put them under Concerns for the owner.
