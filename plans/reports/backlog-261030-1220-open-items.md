# Backlog open items: report (2026-10-30)

Commits on `main` (all pushed): f6bdabe, 67851c8, cc8ade3, 66cda5b, 2841643, 6b341fa, 7ff8e84, f6c18de, cd894a2.
`bash scripts/ci-quality.sh`: 24 commands, 0 failures. Screenshots: `tests/output/screenshots-backlog/`.

## 1. ND 30 wizard (cc8ade3)
- Dialog redone (`wizard_nd30.py`): 600×362 AppFont units. Labels sit in their own column, and long hints wrap onto a second line ("Kính gửi\n(mỗi nơi một dòng)", "Quyền hạn ký\n(TM., KT., Q., TL., TUQ.)"). The date is prefilled with today's date. The checkbox wraps if a translation is longer. Errors show in red under the preview, and **Chèn văn bản** stays disabled until they are fixed.
- Live preview: new `nd30_preview.py` draws a monospace page (header columns side by side, rules, body, signature block). It redraws on every field or type change through new text/item listeners in `dialogs.py`. The font is Liberation Mono/Consolas/Menlo, which have precomposed Vietnamese (DejaVu Sans Mono rendered the diacritics badly).
- ND30 fixes in the generator:
  - Multi-recipient "Kính gửi" dashes now align under the colon (Phụ lục I §II.9b). Before, every line was centred.
  - A typed "Về việc"/"V/v" is no longer doubled after "V/v".
  - Other rules checked against the spec (fonts, sizes, caps, rules, margins, page numbers) were already correct.
- Defaults have no old administrative units. Unit-test samples were updated to the two-level structure.
- Evidence: `nd30-wizard-empty.png`, `nd30-wizard-filled.png`, **`nd30-wizard-filled-danang.png`** (marketing shot with Đà Nẵng / SKHCN data, checked: no tỉnh/huyện/Quảng Nam), and `work/guide-shots/nd30-result.png` (inserted document). Unit tests: `tests/unit/test_nd30.py` (+5 tests).

## 2. Welcome dialog (66cda5b, 7ff8e84)
- Always Vietnamese: `load_locale("vi")` in `welcome_job.py`, and the menu path in `dispatch.py`. The UI agent's uncommitted edit for this had vanished from the tree, so I reimplemented it the same way; `check-vi-intro.py` still finds its marker string.
- Content:
  - logo and greeting, with the badge **MIỄN PHÍ VĨNH VIỄN** in the owner's new dark green with white text;
  - Văn bản / Bảng tính / Trình chiếu with the HST app icons;
  - 4 key features;
  - the F1 tip;
  - HASON TECH solutions as two columns of names (tagline in the tooltip);
  - contact line and the hasontech.vn link with `utm_medium=welcome`;
  - "Không hiển thị lại".
- `build-extensions.py` now copies `hst-office-logo.png` and the writer/sheets/slides 64 px icons into the package `icons/`.
- Evidence: `welcome-dialog-vi.png`, and `welcome-dialog-en.png` (en-US UI, still Vietnamese). The runtime scenario `scenarios_welcome.py` was updated to the new content.

## 3. F1 / Help (cd894a2), level A
- Guide: 18 pages plus `style.css` and 17 compressed screenshots of the real HST Office UI in Vietnamese, in `extensions/hst-vietnamese-tools/help/`.
  - Codex (gpt-6-astra, xhigh) wrote the pages in **7 min**. Brief, facts, labels, screenshot list, notes and full log are in `docs/user-guide/`.
  - I reviewed the text against the real labels (the result matches the post-override labels, e.g. "Lưu thành…").
  - No GitHub or upstream names appear. The only links are mailto and hasontech.vn with `utm_medium=help`.
- **Size added: the .oxt grows from 66 KB to 699 KB (+0.63 MB compressed, ~0.75 MB unpacked).**
- Wiring needs a C++ change: `patches/libreoffice/hst-offline-help.patch` (dry-run applies cleanly after the current series).
  - `HelpRootURL` becomes `vnd.sun.star.expand:$BUNDLED_EXTENSIONS/hst-vietnamese-tools/help/index.html`.
  - `impl_showOnlineHelp` (sfxhelp.cxx) and the tip-of-the-day link expand it with `comphelper::getExpandedUri`, then open it in the system browser.
  - Verified at runtime that the macro expands to the installed file.
- Checks:
  - `scripts/check-extensions.py` now rejects remote links and GitHub/upstream names in packaged `.html` (self-test case added).
  - New `tests/unit/test_user_guide.py`: no forbidden names, only UTM'd hasontech links, local links and images resolve.
  - `tests/runtime/check-defaults.py` expects the new value and checks that it expands to an existing file.
- Evidence: `help-index.png`, `help-nd30.png`, `help-dinh-dang-office.png`, `help-index-mobile.png`.
- **UI agent must:** add `hst-offline-help.patch` to `patches/libreoffice/series` after `hst-debrand.patch`, then rebuild `officecfg`, `sfx2` and `cui` (libmergedlo), plus the `hst-vietnamese-tools` ExtensionPackage. Optionally update the hst-debrand.patch header text, which still says "temporary target is the HST page on hasontech.vn".

## 4. Tip-of-the-day images (67851c8)
- English or upstream images found, all now Vietnamese/HST:
  - English UI words: expand_formula_bar, formdocuments, fraction, hybrid_pdf, masterdocument, printnote, remove_hyperlink, statusbar, sum_sheets, toolbarmode;
  - fraction also showed the upstream Calc icon, and remove_hyperlink showed www.libreoffice.org;
  - the bulb overlays `tipoftheday_{w,c,i,d}` showed upstream app icons, in all 10 PNG themes and the 10 SVG themes.
- Kept as is: icon_sets.png and marchingants.gif, which have no words.
- No tips were removed.
- Generator: `scripts/l10n/build-tip-images.py`. It edits the upstream SVGs, puts in HST icons and renders with rsvg-convert. Output goes to `l10n/vi-tipoftheday/`.
- `scripts/l10n/apply-overrides.py`, which every build path already calls, now also copies these images into the tree. Tested on a scratch tree: 100 files, idempotent.
- Evidence: `tips-upstream-english.png` vs `tips-vietnamese-hst.png`. Visible in the product after the next build.

## 5. Translation pass (2841643, 6b341fa, f6c18de)
- 86 new rows in `l10n/vi-overrides.jsonl`, each with a reason; checked with `check-translations --strict` and msgfmt on a copy of the tree. Fixes:
  - Save As "Lưu mới" → "Lưu thành…", and "Cất" → "Lưu";
  - "Chiếu ảnh/ảnh chiếu" → "Trình chiếu/trang chiếu", and "Insert Slide" was "Chế độ chèn";
  - Pivot Table was "Bộ lọc";
  - "Insert Columns" was "Chèn dòng";
  - Comment/Undo terms unified;
  - typos "GIãn/GIá", "Tranh tính", "Vản bản", "Định đạng";
  - a wrong Print-dialog tooltip;
  - Paragraph dialog labels;
  - the Start Center line.
- 3 AI overlay rows fixed with `apply-review.py`.
- The convert dialog showed "độ tin cậy high" in English; it now uses the UI language.
- Glossary: `docs/L10N_GLOSSARY.md` (core terms, fixes and the reviewer list) plus 13 new terms in `data/l10n/vi-glossary.json`.
- **Rebuild needed:** `merge-vi.py --apply` and `apply-overrides.py`, then the UI build.

## 6. Website snippet (f6bdabe, 7ff8e84)
- `docs/website/download-buttons.html`, a self-contained block with three cards:
  - Windows `.msi`;
  - macOS arm64 and x86_64 `.dmg`;
  - Linux `.deb.tar.gz`.
- The tag and version are `data-` attributes, with href fallbacks for pages without script. It also has the SHA256SUMS hint, SmartScreen and Gatekeeper notes, and the green badge.
- `docs/website/README.md` explains the per-release update.
- File names come from `ci-build.sh`, `trial-build.sh` and the beta release notes.
- Evidence: `website-download-buttons.png`.

## Notes / for the controller
- The shared :97 display caused trouble. Other agents' windows overlap, and an untitled document of mine was closed by something outside my process. I worked around it by capturing only windows owned by my own soffice (`_NET_WM_PID`), giving documents unique names, and driving the ND30 dialog through an in-process macro (clipboard paste crashed soffice once).
- Runtime suite `check-extensions.py` (bundled mode, disposable install): 89/92 PASS. The 3 failures also fail with the HEAD extension, so they are not regressions from this work:
  - "HST toolbar registered": the toolbar was removed deliberately and the test is stale;
  - "unknown command is not handled";
  - Calc phase crash ("bridge disposed").
- HST templates (README: "18 mẫu") are **not installed** in the product. Template Manager has none, so the guide does not mention them.
- The GTK Save dialog and the table AutoFormat style names ("Box List Blue"…) appear in English; they are not in the guide.
- Legacy `branding/help/index.html` still has a GitHub link. It is not shipped and not reused; the owner of `branding/` can delete it.

## Unresolved questions
1. Glossary decisions for a native reviewer (`docs/L10N_GLOSSARY.md` § "Cần người duyệt"): Bookmark, Clipboard, Certificate, Layout tab, the "Tập tin" vs "Tệp" menu, Chart.
2. Should the HST templates ship (Template Manager)? The README claims 18.
