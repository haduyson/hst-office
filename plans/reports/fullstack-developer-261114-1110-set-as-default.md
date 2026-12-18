# Set As Default ("Đặt làm mặc định") — report

Branch `feat/set-as-default`, rebased on rc/1.0.2-batch5 a3719613 (which includes fix/page-setup-dialog), tip 3c4c77cf.
The patch is `patches/libreoffice/hst-set-as-default.patch`, appended to `series`. It is pushed and not merged.
train/1.0.2-002 passed on Linux and Windows at dcc18c57, and the tip has been re-added to the train because of a
small cleanup in `UpdateDefaultTemplate` (see Verification).

## Result
Five dialogs now have a "Đặt làm mặc định" button: Writer Phông chữ, Đoạn văn and Thiết lập trang, and Sheets
Định dạng ô and Thiết lập trang. The button asks "Chỉ tài liệu này / Mọi tài liệu mới (A)", with "Mọi tài liệu mới"
preselected as the owner's spec shows (the reference word processor preselects "This document only"). The choice
persists across restarts for every new document: Ctrl+N, Start Center "Văn bản"/"Bảng tính", the launchers and the
"+" tab all open `private:factory/...`, which uses the registered default template.

Windows HST4 (train/1.0.2-002 MSI, admin-extracted to D:\hst-test, kiemtra's own session, UITest actions, no
posted keys): **23/23 checks pass**. The run sets Justified + 1.5 lines, a 14 pt font for this document only,
centered cells, a 3 cm left margin in Writer and a 2 cm left margin in Sheets, then restarts. After the restart, a
new Writer document is Justified with 1.5 lines and a 3 cm left margin, and is not 14 pt. A new spreadsheet has A1
centered and a 2 cm left margin. Log and screenshots of every dialog and its question:
`plans/reports/set-as-default-shots/windows-hst4/`. Reference suite shots (en-US Word on HST4):
`plans/reports/set-as-default-shots/reference/`.

## What existed before
- LibreOffice has no per-dialog Set As Default. It has Templates ▸ Set as default template, Options ▸ Basic Fonts
  (font only), and a "Standard" button in style dialogs, which resets to the parent style.
- HST ships no default template. Writer's defaults (Times New Roman 12, A4) come from officecfg and InitNew
  (hst-defaults.patch). This change leaves them intact: a new document without the managed template still uses them.

## Design
- **sfx2** (`tabdlg.hxx/.cxx`, new `hstdefaults.hxx/.cxx`, `hstdefaultscopedialog.ui`): `SfxTabDialogController`
  welds an optional `hstsetdefault` button, which is hidden in the .ui. A dialog shows it with `HstShowSetDefault`
  and answers two virtuals, `HstDefaultQuestion` and `HstApplyDefault`. The values used are the input set plus every
  page's `FillItemSet`, read without `Ok()`, because Sheets' `Ok()` applies print titles. After confirming, the
  dialog ends like OK.
- **All new documents**: `sfx2::hst::UpdateDefaultTemplate` loads the module's current default template without a
  frame. That is the user's own template if they set one (their file is never written) or the earlier managed one;
  with neither, it uses a fresh InitNew document. It applies the change, stores the result through a .tmp file to
  `<profile>/user/hst/default-templates/swriter.ott` (or `scalc.ots`), replaces the old file and registers it with
  `SetStandardTemplate`. The file is outside the template folders, so new documents carry no template link and never
  show the "template changed, update styles?" question. It never writes into the installation.
- **This document**: Writer changes the Default Paragraph Style (Word's Normal) through `SwDoc::ChgFormat`, and the
  Default Page Style through `ItemSetToPageDesc` + `ChgPageDesc`. Both are undoable. Sheets changes the Default cell
  or page style through `ScUndoModifyStyle`, which also gives undo, row heights and repaint.
- **What each dialog copies** (an explicit list per dialog):
  - Font: font, size, style, language, colour, effects. Not highlighting, shading, borders, hidden text.
  - Paragraph: alignment, indents, spacing, line spacing, widows/orphans, keep, hyphenation, tabs. Not breaks,
    numbering or outline level.
  - Page: paper, orientation, margins, gutter.
  - Format Cells: font and alignment. Not number formats (they are keys of one document's formatter), borders,
    fill or protection.
  - Sheets page: paper, margins, centering, scaling, page order, grid, headings.
- **Access keys** (`STR_HST_SET_DEFAULT*`): Alt+D, as in the reference, for Paragraph and both Page Setups. The
  Writer Font dialog uses Alt+A, because its Font tab already gives D to Hidden and H to Help, and the
  reference's own key for Hidden (H) collides with Help. Format Cells has no key: every letter of the label is taken
  on its Number, Alignment and Font tabs by keys that match the spreadsheet reference, and the reference has no such
  button there.
- **Not in Slides**: the reference presentation app has no such button.

## Changes (one patch, 34 files)
- New: `include/sfx2/hstdefaults.hxx`, `sfx2/source/dialog/hstdefaults.cxx` (179 lines),
  `sfx2/uiconfig/ui/hstdefaultscopedialog.ui`, `sw/source/uibase/{inc,app}/hstsetasdefault.*`,
  `sc/source/ui/{inc,docshell}/hstsetasdefault.*`, `sc/qa/unit/uicalc/hstsetasdefault.cxx` +
  `sc/CppunitTest_sc_hst_set_as_default.mk`.
- Touched (additive): `tabdlg.*`, `strings.hrc`, sw `chardlg/pardlg/tmpdlg` (+ headers), sc `attrdlg/styledlg`
  (+ headers), 5 dialog .ui files (one hidden button each), makefiles, `uiwriter9.cxx`,
  `translations/source/vi/sfx2/messages.po` (12 new entries).
- Repo: `tests/runtime/check-set-as-default.py`, `tests/runtime/windows-office-window-shots.ps1` (PrintWindow).

## Verification
- fresh-apply on the rebased series ends with `0`. gla11y: no new fatals; the fatal list is identical to the batch5
  baseline, which already has many tool-environment fatals.
- clang -fsyntax-only against the slot headers passes for every touched C++ file.
- Linux module build q261114-124707-7a85 (before the rebase) compiled and linked everything. Writer
  `testHstSetAsDefaultThisDocument` passed. The new-documents test failed only on a missing `dispose()` in the test,
  now fixed. `CppunitTest_sc_uicalc2` already crashes on this tree at the unrelated testTdf124818 (earlier jobs show
  the same crash), so the Calc tests moved to their own target.
- **Cppunit, both pass** (q261114-184620-88b4 at 3c4c77cf):
  - CppunitTest_sw_uiwriter9 (testHstSetAsDefaultThisDocument, testHstSetAsDefaultNewDocuments). The template file
    is written, a second default updates it, and "this document only" leaves it alone.
  - CppunitTest_sc_hst_set_as_default (Cells, Cells again after an undo, CellsNewDocuments, Page).
  - The intermediate crashes came from the tests themselves: item sets built on a document's pool were used or
    destroyed after `dispose()` of that document. Each set is now scoped to its document.
- Cleanup, found while debugging: `UpdateDefaultTemplate` no longer calls `DoClose()` itself. Releasing the
  `SfxObjectShellLock` closes the frameless document, as sw's own frameless loads do, and that still happens before
  the template file is replaced.
- **Linux runtime** (train/1.0.2-002 .deb, extracted privately, headless svp): check-set-as-default.py 23/23 pass,
  with the same scenario as on Windows.

## Remaining gaps (estimates)
1. The re-added train for tip 3c4c77cf has not finished yet. It differs from the verified train only by the
   lock-based close and the tests.
2. The question is not re-asked when a document that was opened from .docx already has "Converted" page styles:
   only the Default Page Style changes, and the dialog's OK still changes the page style in use (as designed).
3. A template made from InitNew fixes the document language at the time it is made, so a later change of the
   default language in Options does not reach new documents. To fix, refresh the language on load or store no
   language (about 0.5 day if wanted).
4. To reset defaults, users use Mẫu ▸ Đặt lại mặc định (Templates ▸ Reset Default) or delete the profile file. A
   help page for F1 is not written (about 1 h).

## Unresolved questions
- Keep "Mọi tài liệu mới" preselected (owner spec), or match the reference default "Chỉ tài liệu này"?
- Format Cells has no access key (every letter of the label is taken there). Is that acceptable, or should it use
  a key that is not in the label, e.g. "(Q)"?
