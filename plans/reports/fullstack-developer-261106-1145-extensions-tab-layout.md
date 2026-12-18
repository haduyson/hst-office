# Extensions tab, layout A, and the Home tab fit: beta.5 report

Date: 2026-11-06 (Asia/Saigon). Worktree: `/home/wt-exttab`. Everything is pushed to `main`.

## Outcome

- **Extensions tab ("Phần mở rộng") for Writer, Sheets and Slides.** It follows the owner's layout A: groups of large buttons with a 32 px icon, a two-line label, a caption below each group and separators between them. Sheets has the split button "Định dạng ngày tháng": a click applies dd/mm/yyyy, and its ▾ lists four date formats. The buttons are bound to the URLs the utilities agent implemented (`org.hst.office.vi:NumberToWords`, `RemoveDiacritics`, `SplitName`, `SortByGivenName`, `DeleteBlankRows`, `FormatDate`, `FormatDateLong`, `FormatMonthYear`, `FormatDateDash`). All of these commands resolve on the running build.
- **The old text row is gone.** It came from the Addons.xcu `OfficeNotebookBar` entries, which I removed. The trailing "Phần mở rộng ▾" menu and the third-party merge point stay, and so do the banner and the classic HST menu.
- **Ten new HST glyphs** were added in the icon pipeline, for light and dark. "Chuyển mã sang Unicode" uses the owner's pick (variant c): grey legacy byte boxes become a blue "ơ ê". Two buttons reuse existing glyphs through aliases because the meaning is the same: "Văn bản hành chính" uses insertdoc and "Phần trăm" uses numberformatpercent.
- **Home tab (owner's added items 1 and 2):**
  - Writer's Kiểu group stays beside the banner at 1366 and 1485 px. The style gallery shrinks with the window: 1 preview at 1366 px, 2 at 1485, 5 or more at 1920.
  - Sheets' Kiểu group is now two small buttons stacked. It shows at 1485 px.
  - The right-hand block of Home is now the group "Công cụ" in all three apps, with three rows: "Trang đầu ▾", then the HST commands, then "Tìm tính năng" (no "…").
  - "Tìm và thay thế" is an icon after the indent buttons.
  - The "Trang đầu" menu now offers "Tìm tính năng".
- **Still open:** Sheets' Kiểu group still folds into » at 1366 px. See Concerns.

## Commits (on main)

| Commit | What |
|---|---|
| e2280e2 | feat(icons): HST glyphs for the Extensions tab commands |
| 64ddc17 | feat(ribbon): Extensions tab of large buttons in groups (new `hst-ribbon-extensions-tab.patch`, Addons.xcu, tests, help, access-key snapshot) |
| 4f3bf4a | feat(icons): Chuyển mã sang Unicode, the owner's variant (c) |
| d8536ad | feat(ribbon): Home keeps Kiểu beside the banner; Công cụ group (new `hst-ribbon-home-fit.patch`, tests, help, snapshot) |

Committed patches are unchanged. Both new patches are appended at the end of `series`.

## What the patches change

`hst-ribbon-extensions-tab.patch`:
- **sw/sc/sd `notebookbar.ui`:** the authored groups. In Sheets and Slides the add-on merge point gets its own box, so third-party items come after the HST groups.
- **sc `popupmenu/hstformatdate.xml` and `Controller.xcu`:** the split button, using GenericPopupToolbarController with `private:resource/popupmenu/hstformatdate`.
- **vcl ToolBox:** a label with a line break is drawn as centred lines below the image. Only labels that contain a line break are affected.
- **vcl builder:** such an item gets a one-line accessible name.
- **sfx2 SidebarToolBox:** when the icon theme switches between light and dark, an item without a command image reloads the image named in its .ui file.

`hst-ribbon-home-fit.patch`:
- **Home in three `notebookbar.ui` files:** the "Công cụ" grid (caption "Tools", translated as "Công cụ" in vi), Find & Replace in the paragraph group (Sheets: alignment group), "Tìm tính năng" in Menu Home, and the stacked Styles buttons in Sheets.
- **svx gallery:**
  - Its minimum is 1 preview. It grows into the width the ribbon has left, through ToolBox's existing expand path (no new collapse engine).
  - The page buttons are a narrow column.
  - With 1 preview it shows the current style.
  - Long names wrap to 2 lines.
  - The view refills outside size allocation, which fixed an empty view when the ribbon grew.
- **vcl builder:** a .ui label with the same words as the command label, minus the line break or the trailing "…", replaces the command label. This is how "Tìm tính năng" loses its "…".
- **solenv a11y suppressions** for the two new label-less items, which take the command label at runtime.

## Tests

- **Unit tests:**
  - `tests/unit/test_ribbon_extensions_tab.py` asserts every group, caption, two-line label, command URL, icon, the split button and its 4 menu entries, the merge point, and that every icon exists in both HST themes.
  - `tests/unit/test_ribbon_home_tools.py` covers the Công cụ rows, Find & Replace placement, the menu entry, the Sheets stacking and the gallery minimum.
  - I updated `test_hst_menu_visibility`, `test_ui_language_catalog`, the runtime registration fixture and `tests/brand/test-hst-icon-theme.py`.
- **Runtime checks** (Xvfb `:96`, gtk3, vi_VN, on a copy of the built instdir):
  - `check-ribbon-hst-commands.py`, extended via `ribbon_extensions_tab_gui.py`: buttons in order, captions under their buttons, large buttons, the date menu, all tab commands resolve, and at 1366 px no button sits under the banner. **67/67 pass.**
  - `check-ribbon-home-fit.py`, extended via `ribbon_home_tools_gui.py`: Kiểu at 1366/1485 (Writer) and 1485 (Sheets), Find & Replace inside Đoạn văn / Căn chỉnh, the Công cụ rows in order, exactly one "Tìm tính năng", and the menu offers it. **45/45 pass.**
  - `check-ribbon-keytips.py` **45/45 pass**. `check-ribbon-chevron.py` **7/7 pass**; I moved its sweep to 1400–1290 px, because Kiểu no longer folds above 1350 px.
- **Icon pipeline:** `drawing.py --stage 1/2` reproduces the existing masters byte for byte, `verify.py` passes (inventory 78/362 plus 10 Extensions-tab glyphs), `build-hst-icon-theme.py --check` is clean, and the brand tests pass.
- **Patches:** fresh-tarball apply of the whole series exits 0. `apply-patches --check` on the fresh tree exits 0. `check-access-keys.py --strict` exits 0.
- **Snapshot:** for the Home patch I regenerated `l10n/access-keys-snapshot.json` on a clean tree built from the pinned tarballs, the series and main's l10n overlay, because the shared tree carries unpushed l10n changes from other agents. That method reproduces main's snapshot except for one label. The new snapshot adds only "Tools" ×3 and "Tìm tính năng".
- **Quality suite:** 88 commands; everything passes except two checks that fail only on the shared tree's state (see Concerns). GitHub Quality is green for 64ddc17 and for d8536ad.

## Screenshots

All in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/exttab/`:
- `extensions-tab-{writer,sheets,slides}-{light,dark}-{1485,1366}.png`
- `extensions-tab-sheets-{light,dark}-date-menu.png`
- `home-{writer,sheets}-before-light-{1920,1600,1485,1366,1280,1100}.png`
- `home-…-after-light-…`, `home-…-after-dark-…` and `home-…-after-light-200pct-…` at the same six widths
- `convert-icon-variants.png` (the three candidates)
- `icon-preview.png`
- `per-tab-menus.txt`: the survey of the per-tab menu buttons and their contents

## Concerns

1. **Sheets' Kiểu group folds into » at 1366 px.** Only about 35 px is free there, and the group needs about 136 px. Getting that width means narrower Font and Number boxes for every app. That is the 1.0.0 M/S ladder (owner decision 3), so I did not do it here. Writer meets the target at 1366 and 1485 px; Sheets meets it at 1485 px.
2. **The Writer gallery shows 1 preview at 1366 px, not the requested minimum of 2.** Two previews need about 250 px and only about 166 px is free. I chose to keep the group visible over keeping 2 previews. At 1485 px it shows 2.
3. **The shared tree is out of step with main.** Other agents' build-time l10n edits are in it, for example the vi `UI.po` "…" removals (that file was modified at 15:24) and "hst-file-view-tep-tin-vi" reading as "inconsistent". Because of this, `apply-patches --check` (macOS preflight) and `check-access-keys --strict` fail locally against the shared tree. Both pass on a clean tree and in GitHub CI.
4. **`check-style-gallery.py` is timing-sensitive on this busy machine.** Two of six runs screenshotted the window before the ribbon had painted. Its analysis of a painted screenshot passes, with 56 columns.
5. **Previews at 200% are upscaled bitmaps** (100×52 px), so they look slightly soft. This is unchanged from before.
6. **The classic HST menu and feature search show no icons for extension commands.** Only the ribbon uses the new glyphs, which matches "classic menu unchanged".
7. **The shared tree has `hst-ribbon-home-fit.patch` applied before `hst-desktop-keywords.patch`** (another agent's, not yet applied there). The next `apply-patches` should revert home-fit and apply the tail in order.

## Unresolved questions

- Owner: should Sheets get narrower Font/Number boxes in beta.5 so Kiểu shows at 1366 px, or does that wait for 1.0.0?
- Owner: the per-tab menu buttons on the other tabs (survey in `per-tab-menus.txt`): keep them or remove them?

Status: DONE_WITH_CONCERNS
Summary: The Extensions tab (layout A, ten new icons, the date split button) and the Home-tab Công cụ/Kiểu work are on main, with their unit and runtime checks passing. Sheets' Kiểu still folds at 1366 px, and two local quality checks fail only because of the shared build tree's state.
