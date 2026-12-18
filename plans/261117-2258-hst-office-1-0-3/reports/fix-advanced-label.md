# Fix: literal "_" in Find and Replace labels (fix-103-advanced)

Branch `fix/find-replace-advanced-label-1.0.3` (base rc/1.0.3 582a7e91), head **49422c95**. Status: green on Linux.

## Cause (proved)
- The Writer expander title and Go To prompts come from the hidden list `hstgotoprompts` in findreplacedialog.ui
  (`HstFindTabs::Prompt()` → `get_text(n)`). VclBuilder runs mnemonic conversion (`_`→`~`) only on label properties,
  not on list items, so `set_label("_Nâng cao")` reached vcl, whose access-key marker is `~`. Result: `_Nâng cao`
  (vi), `_Advanced` / `Enter page _number:` (en) on every vcl backend (Windows, macOS, svp, qt). gtk3 native was not
  affected (gtk takes `_` itself).
- Same patch, second instance: the tab titles `_Find`, `Re_place`, `_Go To` (use-underline). `VclBuilder::applyTabChildProperties`
  sets tab text unconverted, so they showed the `_` in English (vi strings have no key, so vi looked fine).
- Released 1.0.2 has both (a00b7622 is an ancestor of v1.0.2 / 25a1c42b).

## Fix
- `hstfindtabs.hxx` (in hst-dlg-find-replace.patch): `Prompt()` returns `get_text(n).replaceFirst("_", "~")`;
  access keys kept (vi Alt+N on Nâng cao, en Alt+N on "Enter page ~number:"); each backend maps `~` itself.
- Tab titles: msgid `Find` / `Replace` / `Go To`, no use-underline (dialog tabs carry no access key upstream);
  vi msgids updated in the patch's .po hunk and l10n/vi-overrides.jsonl (msgstr unchanged).
- hst-app-names-en-us.patch: findreplacedialog.ui hunk header -588 → -585 (3 lines fewer), keeps offset 0.

## Verification
- Runtime check `tests/runtime/check-find-replace-labels.py` (vi + en-US; accessible names of all shown labels per tab,
  Go To prompt per place). `DialogHarness` takes optional `ui=`.
  - RED on q261120-065016-22ea AppImage (rc/1.0.3 + backstage): 19 failures (`_Nâng cao`, `_Advanced`, `_Find`, `Re_place`, `_Go To`, `Enter page _number:`...).
  - GREEN on q261120-090503-2331 (49422c95, full Linux package build): all checks passed. vi tab titles still Tìm/Thay thế/Đi Tới.
  - Regression: `check-dialogs-writer.py find find-others` on the new build: all passed.
- Series applied with `--fuzz=0` on a sparse tree from the 26.8.3.1 core+translations tarballs: log identical to base
  (no new fuzz/offset; the 2 pre-existing failures hst-version/hst-extensions are the same on base, they need generated files).
- gla11y-fresh-tree.sh: all modules fatal=0, ribbon checks 0 problems.
- Unit tests touching overrides/patches (139, incl. test_check_access_keys): OK.
- Windows not run: cause is vcl-generic, reproduced on Linux svp.

## Jobs
- q261120-085124-1089 (148a098a, `--modules svx`, built OK; overlay unusable since svx is in libmergedlo).
- q261120-090503-2331 (49422c95, full Linux): done.
