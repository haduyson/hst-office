# Verification of three Codex jobs (c1, c3, c2): 2026-11-07

All three branches are committed and pushed. Each was checked with real runs against a `cp -a` copy of the beta.5-era `rc-inst/instdir`. The GUI checks ran on my own Xvfb `:171` at 2400x1200. Nothing was pushed to main, and `/home/office` was not modified apart from this report.

| Job | Branch | Verdict | Commits |
|---|---|---|---|
| c1 stale tests | `codex/c1-stale-tests` | **Accepted.** The diff is unchanged and committed. | 7ada4fa, 744d31c, 0d3212b, e81452e, d3f2bed |
| c3 branding | `codex/c3-branding` | **Accepted.** | 4ad8427, 1306822 |
| c2 template mm | `codex/c2-template-mm` | **Fixed by me.** Codex made no fix. | 538ffe4, a2e30fb, 66b6ed1 |

## c1: stale runtime tests (accepted)

**Review.** None of the changes weakens a check. Several make the checks stricter:
- **feature-search:** the Home button is now clicked in all three apps. Before, only Writer was clicked, and Slides only grepped `notebookbar.ui`.
- **nd30-entry:** the test now records "Home tab offers the ND 30 button" before clicking it.
- **Extensions registration:** still checks the 11 URLs in order. It now also asserts both submenu titles.
- **Templates, register books:** they must *not* have a `Print_Area`. Other sheets still need one, and every sheet needs `Print_Titles`.
- **Banner fallback:** the test picks the `aios` item that it actually replaced, instead of `catalogue[0]`.
- **vi-intro:** the tagline is updated to the current string.

**Runtime results** (new code, beta.5 instdir copy):

| Test | Result |
|---|---|
| check-vi-intro (GUI) | 13/13 PASS |
| check-feature-search | all PASS, vi + en; the button opens the popup in Writer, Sheets and Slides |
| check-nd30-entry | 17/17 PASS. Screenshot checked: the red frame sits on "Văn bản hành chính" in the Công cụ group. |
| check-extensions `--mode bundled` | 108 checks, 1 fail. Both registration checks PASS. The fail is in the `welcome` group (`CloseVetoException: Document is busy with a clipboard query`); `--only welcome` rerun gives 25/25. The scenario is untouched, so this is a timing flake. |
| check-templates (84) | 85/85 PASS, including the 5 registers |
| check-ribbon-banner `--apps writer` | 48 pass, 1 fail. All 5 `[fallback]` checks PASS. The fail is `slot keeps 360:104` (slot is 125 px), the cosmetic issue already known from the RC. |

- **Product bugs:** none.
- **Harness note:** an `.oxt` zipped with directory entries breaks `scenarios_registration` (`IsADirectoryError`). Build it with `zip -D`, or use `build-extensions.py`.

## c3: branding allowlist (accepted)

**Review of the new patterns.**
- The root legal files (`LICENSE`, `LICENSE.html`, `license.xml`, `NOTICE*`, `CREDITS.txt`, `THIRDPARTYLICENSEREADME.html`), the root `license/**` folder and lowercase `**/license.{txt,html,xml}` are all licence or credit texts.
- The four regex entries are anchored with `^…$` and match only:
  - the fixed `* This file is part of the LibreOffice project.` comment line (or `#` in `.desktop` and `.properties` files);
  - the exact toolbar, statusbar and manifest `<!DOCTYPE …>` lines.
- Any other text on those lines, and any UI label, is still reported.
- The old `**/help/index.html` + `LibreOffice` exception is removed. That is stricter: it hid every line in the help page that named LibreOffice.

**Scan of the instdir copy.** 2,552 files scanned: 2,974 hits before the change and 1,740 after. Assets OK. Exit code 1 both times, which is expected. The change only removes hits; it adds none. I read every one of the 1,234 removed lines in the installed file:
- 659 XML header comment lines;
- 422 toolbar, 14 statusbar and 65 manifest DOCTYPE lines;
- 10 `#` header lines in `.desktop` and `.properties` files;
- 64 lines in root `LICENSE`, `LICENSE.html` and `NOTICE`.

None of them is UI.

**Unit suite.** Codex's run had 165 failures and 59 errors. Those were caused by its sandbox, not by real breakage. Here the full suite gives `Ran 735 tests … OK (skipped=4)` on c3, and the same on c2. The diff touches no unit-test code, so a separate clean origin/main run was not needed. The brand tests pass: test-check-branding 13/13 and test-brand-assets OK. Doc links OK.

**What the remaining 1,740 hits are:**
- **About 870: XML namespace and config identifiers.** These are `xmlns="http://openoffice.org/2001/…"`, `org.openoffice.Office.*` and `vnd.openofficeorg.extension`. They sit in `soffice.cfg` menubar, toolbar and popup XML (about 659) and in `share/registry/*.xcd` (about 191), plus the HST extension's `.xcu` files.
- **About 620: bundled third-party dictionary extensions (`share/extensions/dict-*`).** Their README, CHANGELOG and `description.xml` files name OpenOffice.org or LibreOffice as the host, which is truthful third-party attribution. Their `description.xml` and `dictionaries.xcu` also use the same namespace URIs.
- **96 `.mo` headers** (`Report-Msgid-Bugs-To`, `X-Generator`).
- **32 vi msgstr.** These name legacy formats and compatibility options ("OpenOffice.org 1.0 …", "Dùng giãn dòng của OpenOffice.org 1.1"), plus `libreoffice-profile.zip` and the MPL licence dialog. There are also 3 `RID_COLOR_SCHEME_LIBREOFFICE_*` message contexts.
- **36 widget IDs in `soffice.cfg` `.ui` files,** for example `libreofficethemeslb`. They are not shown.
- **5 URLs in `.ui` files:**
  - `aboutdialog.ui` has `btnWebsite` set to libreoffice.org. `hst-about.patch` replaces it at runtime with hasontech.vn.
  - `widgettestdialog.ui`;
  - the crash report URL.
- **54 lines in ScriptForge `.po` files.**
- **Single hits:** `program/fundamentalrc` (the `libreoffice.jar` path), `program/versionrc` and `share/glade/libreoffice-catalog.xml`.
  - In `program/versionrc`, `ExtensionUpdateURL=https://updateexte.libreoffice.org/…` is set. The README says HST Office does not check extensions online. I did not verify that this URL is unused at runtime. It is worth a look by the update owner, but I am not reporting it as a bug.

## c2: template layout deviations (fixed)

Baseline `check-template-layout` on f2e6cbd reproduced all three issues. All three are now fixed with no tolerance changed, and `nd30_party.py` and `nd30_page.py` were not touched.

1. **Body top 20.61 mm.** This is on the first page of the document issued with a quyết định or thông tư (`thong-tu-ban-hanh`, `quyet-dinh-gian-tiep`; ODT, wizard and DOCX alike).
   - **Cause (a generator problem):** `nd30_portable.portable_blocks` puts the page break on a 1 pt `SectionStart` paragraph, because the DOC filter drops page breaks carried by tables. That line is 1.15 pt tall and pushed the header table down 0.41 mm. Page 1 has its header at 20.20 mm; the attached page had it at 20.61 mm.
   - **Fix:** a fixed 0.1 pt line height on that paragraph. `nd30_portable.py` is shared by the template generator and the wizard.
   - **Result:** 20.24 mm in ODT, wizard and DOCX.
   - **Multipage:** both types PASS for 1, 2, 3 and 5 pages plus the sweep, in ODT, DOCX and DOC copies, and the page-number restart is still checked.
2. **Công văn bottom 282.73 mm.**
   - **Cause (the measurement was wrong):** `template_layout_measure.measure` counted every word as body. The 282.73 mm word is the first-page contact line "[Địa chỉ cơ quan, tổ chức; thư điện tử; …]". The generator writes it in `style:footer-first`, inside a 10 mm band in the bottom margin, as decided in a541bdc (ND30 Annex I, I.III.4). Without it, the body ends at 272.99 mm. `templates_multipage_measure` already excludes this line.
   - **Fix (test only):**
     - The case gets its expected footer text from `portable_blocks(build_layout(...))`.
     - Page-1 words below the 277 mm body end are removed from the body only if they read *exactly* that text.
     - The footer must then sit inside the band [277, 287] mm (± TOL).
     - Any other text below 277 mm still fails the bottom check.
   - **Result:** PDF footer at 278.4–282.7 mm, DOCX at 286.99 mm; both inside the band.
3. **danh-muc-ho-so ODT copy moved 1.3 mm** (and the 2-page case gained a page).
   - **Cause (a generator problem):** every ruled cell drew all four lines. Writer laid the double line between rows out as one line while rows were added through the API, and as two after reloading. A fresh render of the .ott and the reloaded copy agree; the in-memory filled document was 0.26 mm (one 0.75 pt line) shorter per row. Reproduced with a standalone UNO script.
   - **Fix:** only the first row of a ruled table draws its top line; the other rows draw left, right and bottom (`writer_styles.Styles.cell`, `writer.py`). The four ruled forms (danh-muc-ho-so, muc-luc-ho-so, muc-luc-van-ban, dau-den) all have repeating header rows, except dau-den, which is a single-page stamp.
   - **Result:** the original and the ODT copy are identical (`(1)` row at 76.82 mm in both).

`docs/TEMPLATES.md` is updated for the 0.1 pt carrier paragraph and the single line between rows.

**Tests run on c2:**

| Test | Result |
|---|---|
| Unit suite | 735 OK |
| `scripts/check-templates.py --rebuild-check` | 84 PASS, byte-identical rebuild |
| check-templates-multipage (cong-van, quyet-dinh-gian-tiep, thong-tu-ban-hanh, danh-muc-ho-so, muc-luc-ho-so, muc-luc-van-ban; template + wizard, all page counts) | 0 failing cases (the 4 danh-muc-ho-so failures before) |
| check-templates (runtime, 84) | 79 PASS. The 5 register failures ("XLSX print ranges lost") are the stale check that c1 fixes; c2 does not contain c1. |
| check-template-layout | The three target deviations are gone. The other failures, still present, are listed below. |

**Remaining failures in check-template-layout** (both were fixed later; see "c2 follow-up" below). All existed on f2e6cbd before my change, and none is in the three items above:
- **Party (`dang-*`) types: 74 failures.** Body top 24.46 mm on the last page. The signature table starts that page, and its 12 pt space-before was moved into the cell paragraphs by `portable_blocks`, so Writer keeps it at the top of the page.
  - Fixing it means changing where table spacing goes for all types, or deciding that a signature block may open a page lower. That is a design call for the template owner.
- **`muc-luc-van-ban-ott`: "expected several pages, got 1".** The paragraph filler of the layout test does not grow a ruled form. This is a gap in the test; the multipage check, which fills by rows, passes.

**Product bugs found:** two template layout defects, both fixed above: the 0.4 mm header offset on attached documents and the ruled-form drift after reopening. Nothing is needed from the owner of `nd30_party.py` or `nd30_page.py`.

## c2 follow-up: coordinator decisions (2026-11-07 afternoon)

New commits on `codex/c2-template-mm`: **91fe61b**, **b6b0967**, pushed.

**1. Party signature at the top of a page: fixed in the product, but not with the setting that was asked for.**
- I tried `AddParaTableSpacingAtStart=false` first: in `settings.xml` of every .ott and set on the wizard's document. I measured it and rejected it:
  - In the wizard, LibreOffice then drops the space above the first paragraph of **every table cell**, not only at the top of a page.
  - Page 1 moved for every type. The Số/date row went up 2.4 mm, the signature went up 8.5 mm, and 140 number/date checks failed with a 0.34 mm baseline difference.
  - In the .ott files the setting had no effect: the Party failures were unchanged.
  - It fails the "page 1 unchanged" criterion, so the DOCX mapping question no longer applies.
- **Second attempt, also rejected:** moving the 12 pt onto the body paragraph before the table. Paragraphs typed after it copy the style, so each new paragraph got +12 pt (seen in the filled templates: +4.2 mm per paragraph).
- **What I committed:** `nd30_portable.portable_blocks` now places the space above a borderless table that follows a paragraph on its own empty `TableGap` paragraph:
  - the gap has a 0.1 pt line and 11.9 pt after, so 12 pt in total;
  - when the signature moves on, the gap stays at the foot of the previous page;
  - this is shared by the template generator and the wizard;
  - the layout filler skips the gap paragraph;
  - the unit test is updated, and `docs/TEMPLATES.md` too.
- **Results:**
  - The layout check passes in full: Party failures 74 → 0.
  - Page 1 is unchanged in **398 of 398** non-form cases (PDF and DOCX); the largest shift is 0.000 mm.
  - The 3 ruled forms differ on page 1 only because of item 2 (they now fill rows).
- **Templates were regenerated:** 54 of 68 .ott files changed bytes. `scripts/check-templates.py --rebuild-check` passes 84/84 and the rebuild is byte-identical.

**2. Ruled forms grow by rows in the layout check.** Office forms of the van-thu group (danh-muc-ho-so, muc-luc-ho-so, muc-luc-van-ban) now get 70 table rows through the multi-page check's `Filler`.
- Continuation pages start with the repeated ruled header row, so their first glyph sits at 20.94 mm, below the 0.75 pt rule and the 0.5 mm padding.
- The measurement now takes the highest horizontal rule on the page (read with `pdftocairo -svg`) as the page's top. That gives 20.14 mm. No tolerance was changed.
- muc-luc-van-ban now runs to 11 pages and passes.
- Side finding: PyMuPDF is not installed on this machine. `rules_on_page_one` and `line_extent` silently return nothing, so the motto-rule check in the layout test has not been running here.

**3. `program/versionrc` ExtensionUpdateURL.**
- The URL is read by `dp_misc::getExtensionDefaultUpdateURL` → `getDefaultUpdateInfos` → `getOnlineUpdateInfos` (`desktop/source/deployment/misc/dp_update.cxx`).
- That code is reached in two ways:
  - the Extension Manager's "Check for Updates": `hst-extensions.patch` makes `ExtensionCmdQueue::checkForUpdates` a no-op;
  - the online update checker (`updateprotocol.cxx` → `isUpdateAvailable`): `libupdchk` is not built.
- `hst-no-libreoffice-runtime-names.patch` (9972f3f, which is in 5e49d28 = beta.5) empties the value.
- The rc-inst copy I scanned was built before that patch, which is why its hit shows a URL; the patched source in `upstream/libreoffice/instsetoo_native/CustomTarget_setup.mk` has `ExtensionUpdateURL=` (empty).
- Not a product bug; nothing changed.

**Tests on b6b0967** (fresh instdir copy):

| Test | Result |
|---|---|
| check-template-layout | **PASS**, 0 failures |
| check-templates-multipage, all types, template + wizard, 1/2/3/5 pages + sweeps, ODT/DOCX/DOC copies | **655 PASS, 0 failing** |
| check-templates (runtime) | 79 PASS; the 5 register failures are the stale check fixed on c1 |
| Unit suite | 735 OK |
| Rebuild check | 84 PASS, byte-identical |

## c2 follow-up 2: header rules measured with poppler, no silent skips

The coordinator accepted the gap paragraph. New commit **c2ad91a** on `codex/c2-template-mm`, pushed after b6b0967.

**The checks now run with poppler only.**
- `template_layout_measure` no longer uses PyMuPDF:
  - `horizontal_lines` reads the stroked lines from `pdftocairo -svg`;
  - `text_lines` builds lines from `pdftotext -bbox` words and splits them into columns. pdftotext's own lines join the agency and national-title columns into one line.
- `check_rules` now checks every ruled line of the page-1 header block, with the expected lines taken from the renderer's layout:
  - under the motto and under "ĐẢNG CỘNG SẢN VIỆT NAM": a rule as long as the line (±0.5 mm);
  - under the agency: 1/3 to 1/2 of its longest line, which is the line the generator measures;
  - every rule must be centred under its line (±0.5 mm).
- The checks were run against deliberately wrong expectations, and each of them failed as it should.

**No silent skips.**
- If pdftotext, pdftocairo or fc-match is missing, the check exits 2 (BLOCKED). I tested this with an empty PATH.
- An expected ruled line or rule that is not found is a failure.
- The number/date check used to pass silently when it found no row.
  - It now looks on every page, because a copy's own header comes after the body.
  - It fails when the type should have a number/date row and none is found.
  - The stamp, the envelope and the Party copy template are excluded: they have no such row. The Party copy template's number and date are numbered list items.

**Full run** (all 202 cases; 282 header rules measured; number/date measured in 164 cases): **PASS, 0 failures**. The rule checks found no defect. The only failures on the way came from wrong expectations in the test for the stamp, the envelope and the copy templates, fixed as above.

**Not covered.** Rules under titles and summaries (`titleFraction`) are not checked: their length is computed from a different text than the line they sit under.

**Audit of other runtime checks for the same silent-skip pattern.** Not changed; listed for the owners.

| Location | What happens when something is missing |
|---|---|
| `tests/runtime/check-pdf-viewer.py:243` | Missing PKI tools print "SKIP signing" and turn signing off; the run can still pass. |
| `tests/runtime/signature_verify.py:160` with `check-digital-signature.py:429` | No `pyhanko` gives `pyhanko_valid=None`, which is accepted (`is not False`), so the independent pyHanko verification is silently skipped. A missing `pdfsig` fails, which is correct. |
| `tests/runtime/check-digital-signature.py:473` | Missing PKI tools exit 77 (SKIP). This is hard only if the runner treats 77 as a failure. |
| `tests/runtime/check-usb-token-setup.py:154` | Same as above: exit 77. |
| `tests/runtime/usb_token_macos_cli.py:75` | Without lxml/cryptography a stub `signature_verify` module is used. Documented; the macOS `--verify` path. |
| `tests/runtime/usb_token_macos_harness.py:224` | Without `cliclick` the PIN keyboard fallback is not tried. |

Already hard (no change needed): `check-templates.py` and `check-templates-multipage.py` raise BLOCKED (exit 2) when soffice or poppler is missing.

## c2 follow-up 3: rules under titles, summaries and subtitles

New commit **2f4decd** on `codex/c2-template-mm`, pushed after c2ad91a.

**What the check does now.**
- **Expected lines and lengths.** The ruled title, summary and subtitle paragraphs, with their expected lengths, come from `build_layout` + `portable_blocks` for each case:
  - the template text for an .ott case;
  - the case's own fields for a wizard case.
- **The length is the generator's own.** `nd30_heading` sizes each rule with `nd30_metrics.rule_for`, from the text it measures; under a subtitle that is the summary. `build_layout` carries the result as `rule_mm`. Nothing is duplicated in the test.
- **Search.** Each ruled paragraph is looked for in document order, on any page. This includes the title of an attached document; the quyết định gián tiếp subtitle, for example, is on page 8.
- **Checks on each rule.**
  - The length measured in the PDF must be within ±0.5 mm of `rule_mm`.
  - The rule must be centred (±0.5 mm) under the longest line of its paragraph.
  - A title or rule that is expected and not found fails.
- **Proof that it can fail.** It reports +2 mm when the expected lengths are deliberately wrong, and "not found" for a missing title.

**Full run.** 202 cases across every type, template and wizard: 111 title, summary and subtitle rules plus 282 header rules measured. **PASS, 0 failures.** The checks found no product defect.

The signature-check skips have gone to the stream that is fixing the digital-signature suite.

## Cleanup

- Xvfb `:171` stopped; no soffice left running from my copies.
- The instdir copies and all outputs are deleted (`scratchpad/v1`, `v2`, `v3`, and `tests/output/verify-templates` in the worktrees).
- Codex's `REPORT-*.md` files are left untracked in each worktree, not committed.

## Unresolved questions

None.

Status: DONE
- c1: accepted. Six tests verified at runtime, pushed d3f2bed.
- c3: accepted. 2,974 → 1,740 hits explained; the unit failures were from the sandbox (735 OK here). The versionrc URL is not read in the shipped build. Pushed 1306822.
- c2: fixed. The layout check passes in full with every check active; the header, title, summary and subtitle rules are measured with poppler and nothing is skipped. Party 74 → 0 with the accepted gap paragraph, multipage 655/0. Pushed 2f4decd.
