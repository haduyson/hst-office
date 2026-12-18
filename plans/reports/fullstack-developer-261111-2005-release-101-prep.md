# HST Office 1.0.1 release prep (2026-11-11, Asia/Saigon)

Branch `release/1.0.1-final` at `62304ee` is ready and pushed, based on `main` 9da89af. Nothing was merged, tagged, published, deployed or signed, and `release.yml` was not run.

**Blocker:** with the current runs, `release.yml` will fail. Details are in the Blocker section below.

## Blocker: release runs come from two commits

| Platform | Run | Commit | State |
|---|---|---|---|
| Windows | 43000471110 | 9da89af | completed, success, 13:16 UTC (20:16 local) |
| Linux | 42981172695 | 54b53ec | success |
| macOS | 42981303627 | 54b53ec | success (signed dmgs) |

`scripts/release/collect-release-assets.sh` has two rules that rule out every combination of these runs:

- Linux must be built at exactly `commit`.
- macOS may only come from a commit that comes *after* `commit`.

Using `commit=9da89af` rejects Linux and macOS. Using `commit=54b53ec` would need a Windows build at 54b53ec, and run 42981163516 at that commit failed (flex 2.6.5).

The changes from 54b53ec to 9da89af that are outside test, CI and perf files are:

- The Cygwin flex pin in `build-windows.ps1`.
- A refactor of `build-extensions.py` into `extension_package_files.py`. I built the `.oxt` at both commits and got byte-identical files (sha256 d44872d4…).
- numpy added to `requirements-templates.*`, which is only used at build time.
- A NumPy row in `THIRD_PARTY_NOTICES.md`. This file is not packaged (it is only referenced by check-doc-links).

So the Linux and macOS installers built at 54b53ec are, in practice, what 9da89af would build. The release gate still does not accept them.

Options, recorded in checklist section 0:

- **A. Rebuild Linux and macOS at 9da89af.** No tooling change is needed. Recent macOS runs took about 1 h 16 min; recent Linux runs took 3 h 12 min to 4 h 22 min. If started now, they would finish around 01:00–02:00 on 12/11. The commands are in the checklist.
- **B. Change the release tooling** so a platform can come from an earlier commit when the diff does not touch its installer. This loosens a release-integrity gate, so it needs the owner's decision and a review. I did not do it.
- **C. Tag at 54b53ec.** Not possible, because there is no Windows build at that commit.

## Release notes: `docs/releases/v1.0.1.md`

I reconciled the notes against `git log v1.0.0-beta.5..9da89af`.

**Added:**
- Vietnamese UI by default on every OS. The MSI always installs the vi and en-US packs.
- HST Writer, Sheets and Slides shortcuts:
  - Windows: an installer checkbox, ticked by default.
  - macOS: a "Thêm vào Dock" button.
  - Linux: a desktop-shortcut button.
- HST Base hidden, with `.odb` files still opening.
- The HST version shown everywhere.
- Faster start-up (lazy loading and a per-profile bytecode cache on Windows and Linux).
- The full-width splash progress bar.
- Close-crash fixes for the feature-search popup, ribbon layout and PDF viewer print. These are described in user terms; the code fix is in the ribbon toolbox of the sidebar.
- The fix for the hang when opening a document by right-click → Open.
- Windows Skia translucent highlights.
- Signed-PDF thumbnails.
- The PDF toolbar repaint in dark mode.
- Local diagnostics in error reports: ticked by default, with preview, and the content filter described as the code implements it.
- The default-apps question counted per release.
- macOS: move to Applications and relaunch, and launchers that no longer leave a second Dock icon.
- The Start Center command message.
- The Accessibility group with Alt Text.

**Animation gallery:** it is in main (87267eb and 79fd170; `series` lines 230–232). The `codex/c15-slides-animations` tip, 9ca8ba3, is a rewritten copy that was never merged. I kept the item and fixed the tab name to "Hoạt hình".

**Token signing:** I added a known limitation saying USB-token signing was not re-tested on real tokens in this release, and that the new signing changes were only tested with test certificates. There is no promise about 1.0.2.

There are no LibreOffice or Microsoft Office app names in the notes. "Windows SmartScreen / More info → Run anyway" is kept, as on the site.

## Website (`website/office.hasontech.vn`)

- **/diem-moi/#v1.0.1 card:** rewritten to match the final notes, 13 items.
- **Date 11/11/2026 everywhere the checklist lists:**
  - the card `<time>`;
  - dateModified in index.html and diem-moi/index.html;
  - sitemap lastmod;
  - `--date` in the website README;
  - the draft feed `date` fields.
- **Homepage:** already showed "Bản chính thức · v1.0.1" and had no uninstall-first note; I verified both.
- **`.htaccess`:** `/tai/windows|macos-arm|macos-intel|linux` point to `tai/1.0.1/` with the exact final names. `/tai/sha256` points to `tai/SHA256SUMS`.
- **File names checked against the builds:**
  - deb and both dmg names appear in the run logs.
  - The MSI name matches the `desktop-windows.yml` pattern `HSTOffice_${release}_Win_x86-64_*.msi` (from `en-US_vi`). I did not see the actual file name because the artifact download timed out.
- **Website README:** the stale "macOS đang chuẩn bị" line is fixed.

## Guide

I ran `sync-help.py --ref ed3f800 --version 1.0.1`.

The help already covered diagnostics, the install-ID opt-out, Cổ điển and the language button. I fixed these help sources:

- **`help/bat-dau.html`:**
  - The UI is Vietnamese on every machine. It previously said this only applied when the OS was Vietnamese.
  - A new section, "Mở thẳng HST Writer, HST Sheets, HST Slides", covering the shortcuts and the hidden Base.
  - The default-apps question is counted per release.
- **`help/giao-dien.html`:** the Hoạt hình tab now describes the animation gallery.

**These help changes are not in tonight's 9da89af build.** The in-app F1 help will be stale on these two pages; the website has the fix. Do not re-sync with `--ref v1.0.1`, because that would revert the website copy.

## Update feed dry run

I ran `generate-update-manifest.py` on placeholder files with the final names, using `--site-dir` in the scratchpad. Both `latest-2.json` and `latest.json` match `update/1.0.1-draft/` apart from sha256 and size. Nothing was signed and no keys were touched.

Checklist step 4 now has the exact command block: check, generate, diff against the draft, sign, verify, copy SHA256SUMS, then remove the draft.

## Checklist

`/home/office/plans/261107-1049-hst-office-1-0-0/publish-1.0.1-checklist.md` is an untracked file in the main checkout; I edited it in place. Changes:

- Date set to 11/11, and the owner's decision recorded.
- Run ids added, and the blocker described with options A, B and C.
- Done items marked with commit or run evidence.
- The `release.yml` command now uses `--ref release/1.0.1-final`, because the final notes are not on main yet.

## Checks (all on `release/1.0.1-final`)

- `python3 -m unittest discover -s tests/unit`: OK, 1177 tests, 10 skipped.
- `scripts/check-workflows.py`: OK, 20 workflows.
- `scripts/check-doc-links.py`: OK.
- The repo has no website link checker. An ad-hoc internal link and anchor scan of the site found 0 problems in 2107 links (the `/tai/*` rewrite targets were excluded).

## Commits

| Commit | Contents |
|---|---|
| ed3f800 | help sources and release notes |
| e2e845e | website card, dates, guide sync |
| 62304ee | website README |

No `.claude/`, `.codex/`, `docs/feedback/`, `plans/` or `/home/img` files were committed.

## Unresolved questions

1. Which way to resolve the commit mismatch: A (rebuild, finishing after midnight), B (tooling change, owner approval needed) or another route? If publishing moves past midnight, all the 11/11 dates need to change to 12/11.
2. The root `README.md` still says "chưa có bản phát hành" and gives the version as 1.0.0 / beta.5. That was outside this task's scope and is left unchanged; should it be updated with the release?
3. The MSI file name is pattern-verified only. Confirm it from the draft release assets in step 1.

Status: DONE_WITH_CONCERNS
Summary: Notes, website, guide, dates, feed dry run and checklist for 1.0.1 are ready on release/1.0.1-final (62304ee, pushed, not merged); all checks pass.
Concerns/Blockers: release.yml cannot accept the current runs (Windows 9da89af, Linux and macOS 54b53ec). Rebuilding Linux and macOS at 9da89af or approving a tooling change is the owner's call. The help-source fixes are not in tonight's build.

## Follow-up (20:5x): owner chose option A

The owner chose option A at 20:47. Linux 43029969555 and macOS 43029975117 are now rebuilding at 9da89af; I checked that both are on main at 9da89af and in progress. Changes are pushed as `release/1.0.1-final` 9eb64b2:

- **Release date is now 12/11/2026 (2026-11-12) in:**
  - the /diem-moi/ card `<time>`;
  - `dateModified` in index.html and diem-moi/index.html;
  - sitemap lastmod for `/` and `/diem-moi/`;
  - the update-feed `--date` in the website README;
  - both draft feeds.
- **Not changed:** the `huong-dan/` pages keep 2026-11-11, which is the date the guide content was synced. The notes have no date.
- **Root README.md:** now shows 1.0.1 as the official release for Windows, macOS and Linux, with download at office.hasontech.vn/#tai-ve and links to the release notes. The version fields are 1.0.1, and the download file names are the 1.0.1 names. There are no github.com download links.
- **Checklist:**
  - Option A is recorded as decided, and the blocker is struck through.
  - The date is 12/11 everywhere, including the step-4 `--date`.
  - The `release.yml` command (`--ref release/1.0.1-final`) now uses commit=9da89af with Windows 43000471110, Linux 43029969555 and macOS 43029975117.
- **Checks:** unit tests OK (1177 tests, 10 skipped), check-workflows OK, check-doc-links OK, site link scan 0 problems.

Status: DONE
Summary: Option A follow-up is done: the release is dated 12/11, the root README shows 1.0.1, and the checklist has the final release.yml command; pushed as 9eb64b2.
Concerns/Blockers: Run release.yml only after the Linux and macOS rebuilds succeed. The help-source fixes are still not in the 9da89af build.

## Follow-up (21:2x): Smart App Control guidance

Approved by the owner at 21:18. Pushed as `release/1.0.1-final` 815b962.

- **Homepage, download section (`index.html`):** a new collapsible entry `#cai-dat-windows-bi-chan`, "Windows 11 chặn bộ cài (lỗi 1603)". It covers:
  - the symptom: installer stops with error 1603 or "blocked", and the machine is rolled back;
  - the cause: Smart App Control blocks software without a publisher's code-signing certificate, which HST Office doesn't have yet;
  - how to check, with the Vietnamese path and the English path in brackets;
  - that HASON TECH does not recommend turning it off, that the choice is the user's, and that it cannot be turned back on without reinstalling Windows;
  - contact by email, phone and the support group.
- **Existing install note on the homepage:** one sentence now links to that entry.
- **`docs/releases/v1.0.1.md`:** one known-limitation line, linking to the entry and to the contact email.
- **Checks:** unit tests OK, check-workflows OK, check-doc-links OK, site link and anchor scan 0 problems (2108 links).
- **Not changed:** the in-app guide (`huong-dan`) and the /diem-moi/ card. The guide has no install page, so a change there would mean editing the help source and re-syncing.
