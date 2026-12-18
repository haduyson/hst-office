# Engine notes: Sheets mock-up compared with spec-mockup.html (Writer)

Written for the agents building `hinh-mau-slides.html` and `hinh-mau-draw.html`, so the three pages stay aligned.
The sources are in `src-sheets/`. `build.py` writes `hinh-mau-sheets.html`. Run it with
`python3 -I src-sheets/build.py`. It uses `node` and the colibre_svg folder under `/data/hst-upstream`.

## What stays exactly the same as the Writer page
- The first line (`<!doctype html><html><head>…<body>`), the Google Fonts link, and every CSS rule from lines 5–266. `build.py` copies them from `spec-mockup.html` instead of retyping them.
- The `BANNERS` line (line 336), copied byte for byte.
- Geometry: tab row 35, body 3+106+3, group padding 4, separator 1, large icon 24 in a 32 px slot, small icon 16, rows 24 with a 2 px gap, font box 128, size box 46, gallery tiles 96 px (6/4/3), fold button 98 px high, compact band 80 px (35+45), banner 260 px up to 1440 then linear to 360 px at 1920, compact banner 260×75, tooltip below the command area after 450 ms.
- Column specs: `big`, `grid` (even 3-row grid), `rows2`, `rows3`, `gal`. `twoLines()`, `groupHTML()`, the fold popup, overlay, backstage, and banner rotation are unchanged.

## What changed (engine.js)
1. **Icons, per command.** `ICONS` holds the icons the Writer page already embeds; it is reused first, so shared commands look identical. Any other icon is read from `colibre_svg/cmd/lc_*.svg` and `sc_*.svg`, following `colibre/links.txt`. If Colibre has none, the HST glyph is used (`icon-themes-src/hst/glyphs/**`, read with `git show origin/rc/1.0.2-batch5`). The aliases are in `build.py` `ALIAS`. Gallery pictures are `tr-*` (sd/cmd/transition-*.svg), `lay-*` (sd/res/layout_*.svg) and `res-*` (sd/res/*.svg).
2. **Shortcuts follow the owner rule.** `SHORTCUTS[app][uno]` is built from `data/ribbon/shortcuts-office-parity.json`, using only rows whose `status` is `match` or `changed`. A row's first UNO command wins. `deviation` rows are never shown. Nothing is typed by hand, except `Alt+Q` on the feature search box, which the Writer page also shows.
3. **Descriptions** come from `tooltip-descriptions.json` (`descriptions[uno].vi`). A command's own `d:` is used only where the product data has no description (the `newdoc` line of each app).
4. **Refill after the ladder** (`solve()`): after the steps that make the groups fit, it walks the taken steps back, newest first, and undoes any step that still fits. The product does the same (hst-ribbon-ladder-refill). There is still one group per step and a fixed order. Without refill, usage dropped to about 83–90 %.
5. **`COLLAPSE_W = 20`.** The space for the groups is `W − banner zone − 4 − 20`, so the last caption never runs under the ˄ button.
6. **`rowItems()` additions.** `'numfmt'` is a 128 px combo box. `'+id'` is a small button that shows its label inside a format row (for example Ngắt dòng, Gộp và căn giữa).
7. **Gallery variants** (`GALLERIES` in data.js): `cell` (Sheets cell styles), `theme` (colour swatches), `icon` (picture tile with a short name; the full name goes in `title`/`aria-label`).
8. **Several windows on one page.** The render globals `CMD/TABS/APP` are set by `ctx()` before every render, tooltip, or click, because the main window and the "after" strip can show different apps.
9. **The `auto(id, name, icon, bigs, smalls, {keep, launch, bare})` builder** creates L/M/S/C for the simple groups. `defaultSteps()` is the product default (M, then S, then C, each right to left). Home and Insert use hand-written `steps`.
10. **Text the user sees** never says "ribbon" or "dải lệnh" (the aria and title texts say "thanh công cụ") and never names the reference suite.

## Drafts for Slides and Draw (not finished, use them if they help)
`src-sheets/data.js` also contains `SLIDES_TABS`/`SLIDES_CMD` and `DRAW_TABS`/`DRAW_CMD`, built from the patched `sd/uiconfig/{simpress,sdraw}/ui/notebookbar.ui` (in `/data/hst-agents/integrator-102/fresh`) and the homefit035 screenshots. At 1366/1485/1920 with this engine, the Home tab measured:
- Slides: "Bố trí" (layout gallery, 6/4/3) is the only C at 1366, at about 92 %. Nothing is folded at 1485 or 1920.
- Draw: nothing is folded at any width; about 99 % at 1366.

Points worth checking: the product calls AssignLayout "Bố trí trang chiếu" while the owner says "Bố cục". Several upstream Vietnamese names for transitions and layouts are poor or empty: Cover = "Cỏ ba lá", Checkers = "Chúc mừng", Centered Text = "Text gióng hàng giữa".

## Update 16/11/2026 (Slides and Draw pages; the Sheets page is unchanged)
Owner rule: at 1366, 1485 and 1920 px, which buttons show a label must match the measured reference. Fit-driven ladders cannot guarantee that, so both pages add **width tiers**:
- Each tab may carry `tiers = {1366: {...}, 1485: {...}, 1920: {...}}` (group id -> level). `solve()` starts every group at the level of the widest tier not above the window width (below 1366 it starts from the 1366 tier), then applies the usual steps only if the groups still do not fit, then the refill. The refill only undoes steps taken in this call, so it never rises above the tier level.
- The gallery of the tab (Bố cục in Slides, Kiểu hình in Draw) is left out of the tiers, so it is the only group that sizes to the room left (6/4/3 tiles, then its button).
- Draw's `solveAt(tab, W)` passes `W` to `solve()`, so the "Mọi thẻ" table uses the tier of each column; the table also checks every non-gallery group against its tier.
- KeyTips now come from the reference capture (`office-keytips-reference.json`, presentation app) by control name, not from `keytips-office-parity.json` (which only had part of the letters). Group fold buttons carry the reference group letter (`gk`), launchers the reference letter (FN, PG, O).
- Shortcuts show every reference row of `shortcuts-office-parity.json` (match, changed and deviation); a row belongs to its first UNO command.

## Icon grid fix (16/11/2026, Sheets, Slides and Draw)
- `.hw-sb:not(.icon) .m{padding:0 4px 0 3px}`: a labelled small button now puts its 16 px icon at x = 4 inside the button, the same as an icon-only one (before: 5 vs 4). This applies to the Sheets, Slides and Draw pages only; spec-mockup.html (Writer) is not edited and still has the 1 px offset.
- Slides and Draw: a column next to a `rows2` block uses the new `col2` spec (two rows, `space-evenly`, same icon top y as the rows2 rows).
- `check-icon-grid.py <absolute page paths…>` checks every tab at 1366/1485/1920 and exits 1 with a list on any defect. Sheets, Slides and Draw: 0 defects.
