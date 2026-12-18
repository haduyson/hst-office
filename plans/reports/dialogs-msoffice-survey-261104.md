# Survey: HST Office everyday dialogs vs Microsoft Office (beta.5 planning)

Date: 2026-11-04 · Tree: `upstream/libreoffice` (LibreOffice 26.8.1.1 + HST patches), built `instdir`, gtk3, vi_VN.UTF-8, private Xvfb `:78` and a fresh profile. This was a read-only survey: no sources changed, no build run.

Screenshots: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/approve/dialogs/<name>.png`. There are 103 PNGs. A tabbed dialog has one PNG per tab: `<name>.png` is the first tab and `<name>-tabN.png` is tab N. The capture scripts are in `.../scratchpad/dlgsurvey/` (`shots.py`, `run_writer.py`, `run_calc_impress.py`, `akeys.py`). They can be reused as a before/after regression harness.

## 0. Answer to "how big is redoing the inner dialogs really?"

| Scope | Hours | What you get |
|---|---|---|
| **A: l10n and config only** (beta.5-safe) | **54 h** | MS Vietnamese terminology for titles, tabs and labels; access keys; the CJK clutter removed; 4 l10n bugs fixed. Tab structure stays as it is. |
| **A+B+C: MS-close structure** (recommended target) | **274.5 h** (54 a + 162.5 b + 58 c) | Tab sets and order like MS on the 10 highest-traffic dialogs, plus the missing everyday options (Merge cells, Accounting, Row/Cell tabs, MS wrap styles…). |
| Not recommended (different paradigm) | ~200 h more | Word-style "Define New Bullet/Number/Multilevel" dialogs, Print backstage, direct-format conditional formatting, Recommended Charts, art page borders, sort by colour. |

The earlier estimate (25–30 dialogs × 1–2 h ≈ 40–60 h) holds **only for scope A**. A real MS-like tab structure costs about 5× more, because in this tree **tab sets are defined in C++, not in .ui** (see §1).

Counts by highest class needed: **12 dialogs are class (a), 10 are (b) and 10 are (c)**. Save As uses the GTK file chooser and is out of scope.

## 1. Architecture facts that set the cost

1. **The tab list of every tabbed dialog is defined in C++.** The `.ui` container (`characterproperties.ui`, `paradialog.ui`, `formatcellsdialog.ui`…) has an *empty* `GtkNotebook` (`tab-pos=left`). Tabs are added by `AddTabPage("id", TabResId(RID_TAB_*), …)` in `sw/source/ui/chrdlg/{chardlg,pardlg}.cxx`, `sw/source/ui/fmtui/tmpdlg.cxx`, `sw/source/ui/table/tabledlg.cxx`, `sw/source/ui/frmdlg/frmdlg.cxx`, `sw/source/ui/misc/num.cxx`, `sc/source/ui/attrdlg/attrdlg.cxx`, `sc/source/ui/styleui/styledlg.cxx`, `sc/source/ui/dbgui/{sortdlg,validate}.cxx`, `sd/source/ui/dlg/dlgpage.cxx` and `filter/source/pdf/impdialog.cxx`. Reordering, hiding or merging tabs is therefore class (b) at minimum. It is never .ui-only.
2. **Tab labels are shared.** They live in `include/vcl/tabs.hrc` (`RID_TAB_FONT`, `RID_TAB_BORDER`, `RID_TAB_BACKGROUND`…) and are translated in `translations/source/vi/vcl/messages.po`. One override relabels that tab in *every* dialog. Where MS uses different words for the same page (Excel "Tô màu" vs Word "Tô bóng" for `RID_TAB_BACKGROUND`), a new `TabData` entry plus a C++ change is needed (class b, about 1 h each).
3. **Most class-(a) work needs no upstream patch at all.** Titles, labels and access keys go through `l10n/vi-overrides.jsonl`, applied by `scripts/l10n/apply-overrides.py` and checked by `scripts/l10n/check-access-keys.py`. That script fails when an upstream msgid changes, so rebase drift is detected automatically. Only control *reordering*, or making a hard-coded label translatable, needs a `.ui` patch.
4. **Pages are shared between dialogs.** `borderpage.ui` is in 8 dialogs, `pageformatpage.ui` in 3, `charnamepage.ui`/`effectspage.ui` in Font and Format Cells, and `areatabpage.ui`/`transparencytabpage.ui` in 6. One change fixes several dialogs, but also has to be checked in all of them.
5. **IDs that any .ui change must keep.** These are widget ids looked up by `m_xBuilder->weld_*("id")` in `cui/source/tabpages/*.cxx`, `sw/source/ui/**`, `sc/source/ui/**` and `sd/source/ui/**`. Page ids must also stay, because C++ jumps to them by name: `"page"`, `"columns"`, `"area"`, `"header"`, `"footer"` from `basesh.cxx` (FN_FORMAT_PAGE_*_DLG); `"font"`, `"fonteffects"`, `"position"` from `.uno:FontDialog Page=`; `"numbers"`… from sc. Upstream UITests (`*/qa/uitest`) and LOK/JSDialog also address widgets by id. Moving a widget inside a page is safe as long as its id and type stay the same.
6. **CJK clutter in the Vietnamese UI is a config issue.** `instdir/share/registry/cjk.xcd` is installed and turns on `Office.Common/I18N/CJK/*`. That puts an "Asian" font column in Font, and adds the "Bố trí châu Á"/"Trình bày chữ châu Á" tabs to Font, Paragraph and Format Cells. MS Office shows none of this unless an East Asian editing language is installed. The fix is to ship an HST xcd that sets those flags to `false`, or to drop `cjk.xcd` from the package: about 2 h, and the single highest-value change. CJK users can turn it back on in Options › Languages.

## 2. Per-dialog survey

Legend: **obj** = number of `<object class=` in the dialog's .ui files (container plus its pages; shared pages are counted in each dialog). **AK** = `use-underline` labels in the pages: labels with a vi mnemonic / labels with an en mnemonic, and the number of duplicate keys within one .ui. Hours are given as `a / b / c`.

MS sources: support.microsoft.com articles verified in this session are marked ✔. Structure details not stated in those articles come from the Office 2021/M365 Windows UI and are marked (UI). Microsoft's Vietnamese terms are **not verified** (the vi-vn support pages could not be fetched) and are marked (vi?).

### Writer

**W1 Font (Ký tự)** — `.uno:FontDialog` · `sw/uiconfig/swriter/ui/characterproperties.ui` + `cui/uiconfig/ui/{charnamepage,effectspage,positionpage,twolinespage}.ui` + highlighting and `borderpage.ui` · **obj 296** · AK: charnamepage 0/0 (6 labels, none with a key); effects 13/13; position 1/0.
Screenshots: `w01-font.png`, tabs 2–6.
- MS ✔ [Change the spaces between text](https://support.microsoft.com/en-us/word/change-the-spaces-between-text-in-word): tabs **Font | Advanced**. The Font tab holds font, style, size, colour, underline and effects (strikethrough, superscript, subscript, small caps, all caps, hidden). Advanced holds Scale, Spacing, Position, Kerning and OpenType. There is a Set As Default button. (UI)
- Gaps:
  - **Tabs:** HST has 6 tabs (Phông, Hiệu ứng phông, Vị trí, Bố trí châu Á, Nền, Viền) against MS's 2.
  - **Split controls:** colour, underline and effects sit on their own tab, and superscript/subscript sit on "Vị trí" (MS puts them on the Font tab).
  - **Extra:** Asian font column and Asian layout tab (CJK, see §1.6); Highlighting and Borders tabs.
  - **Missing:** Set As Default.
  - **Terminology:** the dialog title is "Ký tự" where MS uses "Phông chữ" (vi?); "Phông" should be "Phông chữ"; "Vị trí" should be "Nâng cao".
  - **Access keys:** the font name, style and size labels have none.
- Class **b**: merging Name+Effects into one "Phông chữ" page needs a new page .ui and C++ glue in `cui/source/tabpages/chardlg.cxx`, because two SfxTabPage item sets become one. Format Cells (S1) gets the same fix.
- Hours **2 / 18 / 0 = 20**. Scope a: CJK off (counted in §3 X1), relabel the title and tabs, add access keys.
- Risk: medium-high. `chardlg.cxx` changes upstream often. Keep page ids `font`, `fonteffects` and `position`, which `.uno:FontDialog Page=` uses.

**W2 Paragraph (Đoạn văn)** — `.uno:ParagraphDialog` · `paradialog.ui` + `cui/{paraindentspacing,paragalignpage,textflowpage,asiantypography,paratabspage,borderpage,areatabpage,transparencytabpage}.ui`, `sw/{outlinenumberingpage,dropcapspage}.ui` · **obj 531** · AK: indents 6/7; align 16/16; textflow 18/21 with 1 duplicate; tabs 10/12.
Screenshots: `w02-paragraph.png`, tabs 2–9.
- MS ✔ [Adjust indents and spacing](https://support.microsoft.com/en-us/word/adjust-indents-and-spacing), ✔ [Keep text together](https://support.microsoft.com/en-us/office/keep-text-together-in-word-af94e5b8-3a5a-4cb0-9c53-dea56b43d96d): tabs **Indents and Spacing** (General: Alignment, Outline level; Indentation: Left, Right, Special (First line/Hanging) + By, Mirror; Spacing: Before, After, Line spacing + At, Don't add space…) and **Line and Page Breaks** (Widow/Orphan, Keep with next, Keep lines together, Page break before, Suppress line numbers, Don't hyphenate). Buttons: Tabs…, Set As Default.
- Gaps:
  - **Tabs:** HST has 10 tabs, and Alignment is a tab of its own.
  - **Indentation:** HST has "Dòng đầu" plus "Tự động" instead of the MS "Special" dropdown.
  - **Text flow tab:** it starts with hyphenation, while MS starts with pagination.
  - **Extra:** Asian typography (CJK), Outline & List, Drop caps, Borders, Area and Transparency.
  - **Terminology:** "Luồng văn bản" should be "Ngắt dòng và ngắt trang" (vi?); "Trước/Sau văn bản" should be "Trái/Phải".
- Class **c**: moving Alignment into the Indents page means merging two page classes (b, 8 h). The tab order and hiding Drop caps/Area behind a "More…" option is in `pardlg.cxx` (b, 4 h). The Special First-line/Hanging control needs mapping logic in `cui/source/tabpages/paragrph.cxx` (c, 8 h).
- Hours **2 / 12 / 8 = 22**.
- Risk: high. Three source files, the most-used dialog, and page ids `indents`, `alignment`, `textflow`, `tabs`.

**W3 Bullets & Numbering** — `.uno:BulletsAndNumberingDialog` · `sw/bulletsandnumbering.ui` + `cui/{pickbulletpage,picknumberingpage,pickoutlinepage,pickgraphicpage,numberingpositionpage,numberingoptionspage}.ui`, `sw/outlinepositionpage.ui` · **obj 233** · AK: options 2/2 (15 labels without a key); position 1/1.
Screenshots: `w03-bullets-numbering.png`, tabs 2–6.
- MS ✔ [Define new bullets, numbers, and multilevel lists](https://support.microsoft.com/en-us/office/define-new-bullets-numbers-and-multilevel-lists-6c06ef65-27ad-4893-80c9-0b944cb81f5f): Word has **no tabbed dialog**. It has ribbon galleries plus *Define New Bullet / Number Format / Multilevel List*.
- Gaps:
  - **Structure:** the paradigm differs. HST's tabs (Không thứ tự, Có thứ tự, Phác thảo, Ảnh, Vị trí, Tùy chỉnh) are in fact the galleries.
  - **Terminology:** should become "Dấu đầu dòng / Đánh số / Danh sách nhiều cấp" (vi?).
  - **Access keys:** few.
- Class **a**: relabel through overrides of the `RID_TAB_UNOORDERED/ORDERED/OUTLINE` strings.
- Hours **1.5 / 0 / 0**. Full Word parity would mean new dialogs, about 40 h, and is not recommended.
- Risk: low.

**W4 Borders & Shading (Viền)** — `.uno:BorderDialog` · `SfxSingleTabDialogController` (`sw/source/ui/frmdlg/uiborder.cxx`) + `cui/borderpage.ui` · **obj 62** · AK: 13/14.
Screenshot: `w04-borders.png`.
- MS ✔ [Add a border to a page](https://support.microsoft.com/en-us/word/training/add-a-border-to-a-page), ✔ [Add a border to some text](https://support.microsoft.com/en-us/word/add-a-border-to-some-text-in-word): tabs **Borders | Page Border | Shading**, with Setting/Style/Color/Width, Apply to and Options.
- Gaps:
  - **Tabs:** HST has a single page (line arrangement, padding, shadow).
  - **Shading:** lives in a separate dialog (`.uno:BackgroundDialog`).
  - **Page border:** lives in Page Style › Viền.
  - **Missing:** "Apply to" (Text/Paragraph) and Art borders (not supported; skip).
- Class **b**: a new 3-page `SfxTabDialogController` in `uiborder.cxx`. It reuses `borderpage` + the area page + the page border (page style item set).
- Hours **1 / 13 / 0 = 14**.
- Risk: medium. The code is new HST code with no upstream conflicts, but item-set plumbing for three targets is needed.

**W5 Page Setup (Page Style: Kiểu dáng trang)** — `.uno:PageDialog` / `.uno:PageSettingDialog` · `sw/templatedialog8.ui` + `sfx2/managestylepage.ui`, `cui/pageformatpage.ui`, `svx/headfootformatpage.ui`, `sw/{columnpage,footnoteareapage,textgridpage}.ui`… · **obj 461** · AK: pageformat 14/16.
Screenshots: `w05-page-style.png`, tabs 2–10.
- MS ✔ [Change margins](https://support.microsoft.com/en-us/office/change-margins-da21a474-99d8-4e54-b12d-a8a14ea7ce02): **Margins | Paper | Layout**, opened from the Layout launcher. (UI) Margins has Top/Bottom/Left/Right, Gutter, Orientation and Multiple pages. Paper has size and source. Layout has section start, header/footer different odd/even and first page, vertical alignment, Line Numbers and Borders.
- Gaps:
  - **Tabs:** HST has 10, and the first one, "Chung", is a style organizer that is meaningless to MS users.
  - **"Trang" tab:** it combines paper, margins and layout, but its content is close to MS.
  - **Header/footer options:** first-page and odd/even are on the Đầu trang/Chân trang tabs, worded inversely ("Nội dung giống nhau…" against MS "Khác nhau…").
  - **Extra:** Area, Transparency, Footnote and Text-grid tabs.
  - **Terminology:** the title should be "Thiết lập trang" (vi?).
- Class **b**: split "Trang" into Lề / Giấy / Bố trí (new .ui pages plus glue on `SvxPageDescPage`), and reorder/hide tabs in `tmpdlg.cxx`. For scope a: point the ribbon's "Page Setup" at `.uno:PageSettingDialog` (opens on "Trang") and retitle.
- Hours **2 / 14 / 0 = 16**.
- Risk: medium-high. `pageformatpage.ui` is shared with Calc and Impress; page ids `page`, `columns`, `area`, `header`, `footer` must stay.

**W6 Insert Table (Chèn bảng)** — `.uno:InsertTable` · `sw/inserttable.ui` · **obj 52** · AK: 7/9.
Screenshot: `w06-insert-table.png`.
- MS (UI): Number of columns and rows; AutoFit behaviour (Fixed column width, AutoFit to contents, AutoFit to window); Remember dimensions.
- Gaps:
  - **Bug:** the **table style names are English** ("Default Style", "Academic", "Box List Blue"…).
  - **Missing:** AutoFit options and Remember dimensions.
  - **Extra:** Name, Heading, Don't split.
- Class **c**: AutoFit after insert needs new sw logic.
- Hours **2 / 0 / 6 = 8**. The 2 h a-part is translating the style names (check whether they are in `sw/inc/strings.hrc` `STR_TABSTYLE_*` or need a patch).
- Risk: low.

**W7 Table Properties (Thuộc tính bảng)** — `.uno:TableDialog` · `sw/tableproperties.ui` + `sw/{formattablepage,tabletextflowpage,tablecolumnpage}.ui`, `cui/{borderpage,areatabpage}.ui` · **obj 246** · AK: formattable 14/14 with **4 duplicates**; textflow 13/13.
Screenshots: `w07-table-properties.png`, tabs 2–5.
- MS ✔ [Set or change table properties](https://support.microsoft.com/en-us/office/set-or-change-table-properties-3237de89-b287-4379-8e0c-86d94873b2e0): **Table | Row | Column | Cell | Alt Text**. Row has height, allow break across pages and repeat as header row. Cell has width, vertical alignment and Options (margins).
- Gaps:
  - **Missing tabs:** no Row tab (row height is a separate dialog; break/repeat settings are under "Luồng văn bản"). No Cell tab (vertical alignment is in text flow, cell margins are in Viền › Đệm). No Alt Text.
  - **Labels:** "Thuộc tính" appears twice as a heading.
  - **Access keys:** 4 duplicates.
- Class **c**: restructure into Table/Row/Column/Cell (b, 22.5 h, new pages in `tabledlg.cxx`); alt text for tables (c, 8 h, a new model property and ODF/OOXML round-trip).
- Hours **1.5 / 22.5 / 8 = 32**.
- Risk: high (largest restructure).

**W8 Image + Wrap (Ảnh)** — `.uno:GraphicDialog` · `sw/picturedialog.ui` + `sw/{frmtypepage,frmaddpage,wrappage,frmurlpage,picturepage}.ui`, `cui/{croppage,borderpage,areatabpage,transparencytabpage,eventassignpage}.ui` · **obj 511** · AK: frmtype 21/21 with **6 duplicates**; wrap 13/13.
Screenshots: `w08-image.png`, tabs 2–10.
- MS ✔ [Wrap text around pictures](https://support.microsoft.com/en-us/office/wrap-text-around-pictures-and-shapes-in-word) (UI): the Layout dialog has **Position | Text Wrapping | Size**, plus the Format Picture pane. Wrapping styles: In line with text, Square, Tight, Through, Top and Bottom, Behind text, In front of text.
- Gaps:
  - **Tabs:** HST has 10. Position and size are one tab, where MS has two.
  - **Wrap names and model differ:** HST has Tắt cuộn văn bản / Trước / Sau / Song song / Xuyên qua / Tối ưu, plus "Ở nền".
  - **Alt text:** under "Tùy chọn".
- Class **b**: a MS 7-style wrap list that maps to surround + anchor + background (C++ in `sw/source/ui/frmdlg/wrap.cxx`, 8 h); split position and size (10 h).
- Hours **2 / 18 / 0 = 20**.
- Risk: medium.

**W9 Header/Footer** — Page Style tabs `svx/headfootformatpage.ui` · **obj 31** · AK: 11/12.
Screenshot: `w05-page-style-tab5.png`.
- MS: a contextual ribbon tab "Header & Footer" (UI), not a dialog.
- Gaps: "Nội dung giống nhau trang trái/phải" is the inverse of MS "Trang chẵn lẻ khác nhau". The contextual ribbon tab is ribbon work, outside this survey.
- Class **b**: inverting the checkbox semantics needs C++ in `svx/source/dialog/hdft.cxx`.
- Hours **1 / 4 / 0 = 5**.
- Risk: low-medium.

**W10 Tabs** — Paragraph › "Tab" page, `cui/paratabspage.ui` · **obj 53** · AK: 10/12.
Screenshot: `w02-paragraph-tab6.png`.
- MS (UI): a separate **Tabs** dialog (from Paragraph › Tabs…) with Default tab stops, Alignment (with Bar) and Leader 1–4.
- Gaps: no Bar tab (not supported); default tab stops live in Options; no standalone command.
- Class **c**: a standalone command that opens the Paragraph dialog on `tabs` (b, 2 h); a default-tab-stop field (c, 2 h).
- Hours **1 / 2 / 2 = 5**.

**W11 Columns (Cột)** — `.uno:FormatColumns` · `sw/{columndialog,columnpage}.ui` · **obj 90** · AK: 9/9; container 0/3.
Screenshot: `w10-columns.png`.
- MS (UI): presets One/Two/Three/Left/Right; Number; Line between; Width and spacing; Equal width; Apply to; Start new column.
- Gaps: close to MS. The separator line is a full style section. "Start new column" is missing (8 h, skip).
- Class **a**. Hours **2 / 0 / 0**.

**W12 Insert Page Number** — `.uno:PageNumberWizard` · `sw/pagenumberdlg.ui` · **obj 31** · AK: **0/3** (8 labels without a key).
Screenshot: `w11-page-number.png`.
- MS (UI): the Page Number gallery (Top/Bottom/Margins/Current) plus *Format Page Numbers* (format, chapter, Continue/Start at).
- Gaps: HST covers position and alignment well, but has no Start at / Continue from previous section, and no access keys.
- Class **c**: Start-at needs a page-number offset on the first paragraph.
- Hours **1 / 0 / 6 = 7**.

**W13 Find & Replace** — `.uno:SearchDialog` · `svx/findreplacedialog.ui` · **obj 108** · AK: 25/33 with **5 duplicates**.
Screenshot: `w12-find-replace.png`.
- MS ✔ [Find and replace text](https://support.microsoft.com/en-us/word/training/find-and-replace-text-in-word): tabs **Find | Replace | Go To**, with More>> (match case, whole words, wildcards, Format, Special).
- Gaps: no tabs (one panel plus an expander). Go To is a separate dialog. 5 duplicate access keys. Several labels have no key.
- Class **b**: a tabbed shell that embeds `.uno:GotoPage` (16 h, optional).
- Hours **2 / 16 / 0 = 18**.
- Risk: the svx dialog is shared by all apps.

**W14 Print (In)** — `.uno:Print` · `vcl/printdialog.ui` · **obj 139** · AK: 10/12.
Screenshots: `w13-print.png`, tabs 2–3.
- MS: the Backstage Print view (UI).
- Gaps:
  - **Tab name:** the second tab is titled "HST Office Writer". It should read "Tùy chọn khác" or similar, and needs an override of the app-name string.
  - **Layout:** otherwise similar (preview on the left, settings on the right).
- Class **a**. Hours **1.5**. Backstage would be about 60 h and is not recommended.

**W15 Save As / Export PDF** — `.uno:ExportToPDF` · `filter/pdfoptionsdialog.ui` + 6 pages · **obj 298** · AK: general 23/24.
Screenshots: `w14-export-pdf.png`, tabs 2–6, and `w18-save-as.png` (GTK chooser).
- MS ✔ [Save or convert to PDF](https://support.microsoft.com/en-us/office/save-or-convert-to-pdf-or-xps-in-word): Save As with type PDF, plus a small Options dialog.
- Gaps: HST is richer. Keep it; relabel only.
- Class **a**. Hours **1**.

**W16 Word Count (Đếm từ)** — `.uno:WordCountDialog` · `sw/wordcount.ui` · **obj 28**.
Screenshot: `w15-word-count.png`.
- MS (UI): Pages, Words, Characters (no spaces), Characters (with spaces), Paragraphs, Lines, plus an include-textboxes checkbox.
- Gaps:
  - **Bug:** "Characters including spaces" and "…excluding spaces" are **both translated "Ký tự chứa dấu trắng:"**.
  - **Missing:** Pages and Paragraphs rows. The data exists in `SwDocStat`.
- Class **c**. Hours **0.5 / 0 / 4 = 4.5**.

**W17 Insert Hyperlink** — `.uno:HyperlinkDialog` · `cui/hyperlinkdlg.ui` + `cui/hyperlink{internet,mail,doc,newdoc}page.ui` · **obj 159** · AK: 5/5, 6/6, 6/6, 8/8.
Screenshot: `w16-hyperlink.png`.
- MS ✔ [Create or edit a hyperlink](https://support.microsoft.com/en-us/word/create-or-edit-a-hyperlink): Link to **Existing File or Web Page | Place in This Document | Create New Document | E-mail Address**, Text to display, ScreenTip.
- Gaps:
  - **Bug:** the **Help / Apply / Cancel buttons are English**. The labels in `hyperlinkdlg.ui` lack `translatable="yes"`, so the fix is a .ui patch.
  - **Order and names:** they differ (Internet, Thư, Tài liệu, Tài liệu mới).
- Class **b**: reorder the icon pages in `cui/source/dialogs/cuihyperdlg.cxx`.
- Hours **1.5 / 2.5 / 0 = 4**.

**W18 Special Character (Ký tự đặc biệt)** — `.uno:InsertSymbol` · `cui/specialcharacters.ui` · **obj 46** · AK: 1/4.
Screenshot: `w17-special-character.png`.
- MS ✔ [Insert a symbol](https://support.microsoft.com/en-us/office/insert-a-symbol-in-word-2a061ae9-5a6c-4407-b618-8dc3c9fd4f44): tabs **Symbols | Special Characters**, with Shortcut Key and AutoCorrect.
- Gaps: no Special Characters tab (em dash, nbsp, ©…). Few access keys.
- Class **c**: a new list page.
- Hours **1 / 0 / 8 = 9**.

### Sheets

**S1 Format Cells (Định dạng ô)** — `.uno:FormatCellDialog` · `sc/formatcellsdialog.ui` + `cui/{numberingformatpage,charnamepage,effectspage,cellalignment,asiantypography,borderpage,areatabpage}.ui`, `sc/cellprotectionpage.ui` · **obj 395** · AK: numfmt 7/11; align 11/11; protect 4/4.
Screenshots: `s01-format-cells.png`, tabs 2–8.
- MS ✔ [Format Cells settings](https://support.microsoft.com/en-us/help/922069/information-about-the-settings-in-the-format-cells-dialog-box-in-excel): **Number | Alignment | Font | Border | Fill | Protection**. The Number categories are General, Number, Currency, Accounting, Date, Time, Percentage, Fraction, Scientific, Text, Special, Custom. Alignment includes Wrap, Shrink and **Merge cells**.
- Gaps:
  - **Tabs:** HST has 8 (Số, Phông, Hiệu ứng phông, Căn chỉnh, Trình bày chữ châu Á, Viền, Nền, Bảo vệ ô), in a different order.
  - **Untranslated:** the "General" format code and list item.
  - **Missing:** an Accounting category, Special, and the Merge cells checkbox.
  - **Labels:** "Nền" should be "Tô màu" (vi?), which needs its own TabData.
  - **Number tab:** has a "Miền địa phương" locale box.
- Class **c**:
  - b: reorder in `attrdlg.cxx`; separate the Fill label; hide Asian.
  - c: Merge cells on the Alignment page (4 h); an Accounting category (6 h).
  - The Font+Effects merge is shared with W1 and is not counted again.
- Hours **3 / 4 / 10 = 17**.

**S2 Sort (Sắp xếp)** — `.uno:DataSort` · `sc/{sortdialog,sortcriteriapage,sortkey,sortoptionspage}.ui` · **obj 70** · AK: criteria 0/0; options 1/1 (10 labels without a key).
Screenshots: `s02-sort.png`, tab 2.
- MS (UI): a single dialog with a level grid (Column / Sort On / Order), Add/Delete/Copy Level, Options…, and "My data has headers".
- Gaps:
  - **Structure:** HST has two tabs and fixed key blocks.
  - **Terminology:** "Phạm vi chứa nhãn cột" should be "Dữ liệu có tiêu đề" (vi?).
  - **Missing:** sort by colour.
- Class **b**: a grid layout (16 h, optional).
- Hours **1.5 / 16 / 0 = 17.5**.

**S3 AutoFilter / Standard / Advanced Filter** — `.uno:DataFilterAutoFilter` (dropdown), `sc/filterdropdown.ui` (obj 44), `sc/standardfilterdialog.ui` (obj 115), `sc/advancedfilterdialog.ui` (obj 45) · **obj 204**.
Screenshots: `s04-autofilter.png`, `s03-standard-filter.png`, `s04b-advanced-filter.png`.
- MS ✔ [Filter data in a range or table](https://support.microsoft.com/en-us/office/filter-data-in-a-range-or-table-01832226-31b5-4568-8806-38c37dcc180e), [Advanced criteria](https://support.microsoft.com/en-us/office/filter-by-using-advanced-criteria-4c9222fe-8529-4cd7-a898-3f16fdff19fe). The dropdown has sort, by colour, number/text filters, search and a checklist.
- Gaps: the dropdown is already very close. Only terms differ ("Lọc theo điều kiện" should be "Bộ lọc Số/Văn bản" (vi?)).
- Class **a**. Hours **2**.

**S4 Conditional Formatting** — `.uno:ConditionalFormatDialog` / `…ManagerDialog` · `sc/{conditionalformatdialog,conditionalentry,condformatmanager}.ui` · **obj 94** · AK: 2/7.
Screenshots: `s05-conditional-format.png`, `s05b-conditional-format-manager.png`.
- MS ✔ [Use conditional formatting](https://support.microsoft.com/en-us/office/use-conditional-formatting-to-highlight-information-fed60dfa-1d3f-4e13-9ecb-f1951ff89d7f): New Formatting Rule (6 rule types plus Format…) and a Rules Manager (Rule, Format, Applies to, Stop If True).
- Gaps:
  - **Formatting model:** HST applies *cell styles* instead of a direct format (architectural; 40 h, not recommended).
  - **Rule types:** differ from MS's.
  - **Manager columns:** differ.
- Class **b**: regroup the condition types into MS's 6 rule types (8 h).
- Hours **2 / 8 / 0 = 10**.

**S5 Validity → Data Validation** — `.uno:Validation` · `sc/{validationdialog,validationcriteriapage,validationhelptabpage,erroralerttabpage}.ui` · **obj 70** · AK: 8/8 with 1 duplicate; 3/3; 4/4.
Screenshots: `s06-validity.png`, tabs 2–3.
- MS ✔ [Apply data validation](https://support.microsoft.com/en-us/excel/get-started/apply-data-validation-to-cells): **Settings | Input Message | Error Alert** — the same structure as HST.
- Gaps: terminology only. The title "Tính hợp lệ" should be "Xác thực dữ liệu" (vi?), and "Tiêu chí" should be "Thiết đặt".
- Class **a**. Hours **1**.

**S6 Insert / Delete Cells** — `sc/insertcells.ui` (obj 24) and `sc/deletecells.ui` (obj 18) · **obj 42** · AK: 4/7 each.
Screenshots: `s07-insert-cells.png`, `s07b-delete-cells.png`.
- MS ✔ [Insert or delete cells](https://support.microsoft.com/en-us/office/insert-or-delete-cells-rows-and-columns-6f38c7b8-d7a8-4d8f-8bb8-cb1d4c1d96cb): the same 4 options.
- Class **a**. Hours **0.5**.

**S7 Page Setup (sheet) (Kiểu dáng trang)** — `.uno:PageFormatDialog` · `sc/pagetemplatedialog.ui` + `cui/pageformatpage.ui`, `svx/headfootformatpage.ui`, `sc/sheetprintpage.ui`… · **obj 287** · AK: sheetprint 15/15.
Screenshots: `s08-page-style-sheet.png`, tabs 2–8.
- MS ✔ [Page Setup](https://support.microsoft.com/en-us/excel/page-setup): **Page | Margins | Header/Footer | Sheet**. Page holds orientation, **scaling Fit to** and paper. Sheet holds print area, **print titles**, gridlines and page order.
- Gaps:
  - **Tabs:** HST has 7, starting with "Chung"; margins sit inside "Trang"; header and footer are 2 tabs.
  - **Misplaced:** scaling is on "Trang tính".
  - **Missing:** print titles (they live in Sheet › Print Ranges).
  - **Title:** "Kiểu dáng trang: Mặc định".
- Class **c**: reorder/merge in `styledlg.cxx` and move scaling (b); print-titles fields (c).
- Hours **1.5 / 8.5 / 4 = 14**.

**S8 Chart Wizard** — `.uno:InsertObjectChart` · `chart2/{tp_ChartType,tp_RangeChooser,tp_DataSource,wizelementspage}.ui` · **obj 182** · AK: 6/7.
Screenshot: `s09-chart-wizard.png`.
- MS ✔ [Create a chart](https://support.microsoft.com/en-us/office/create-a-chart-from-start-to-finish-0baf399e-dd61-4e18-8a73-b3fd5d5680c2): Insert Chart with **Recommended Charts | All Charts**.
- Gaps: the paradigm differs (a 4-step wizard). Terminology is inconsistent: "Kiểu Đồ thị" against "biểu đồ".
- Class **a**. Hours **1.5**. Recommended charts would be about 40 h and is not recommended.

**S9 Name Manager (Quản lý tên)** — `.uno:DefineName` · `sc/{managenamesdialog,definename}.ui` · **obj 88** · AK: 5/10.
Screenshots: `s10-name-manager.png`, `s10b-define-name.png`.
- MS ✔ [Use the Name Manager](https://support.microsoft.com/en-us/excel/use-the-name-manager-in-excel): columns Name, Value, Refers To, Scope, Comment; buttons New/Edit/Delete/Filter.
- Gaps: HST edits inline and has no Value or Comment column. "Phạm vi hoặc biểu thức công thức" should be "Tham chiếu tới" (vi?).
- Class **c**: a Value column (b); Comment (c).
- Hours **1 / 2 / 2 = 5**.

**S10 Insert Function (Trợ lý hàm)** — `.uno:FunctionDialog` · `formula/{formuladialog,functionpage,structpage,parameter}.ui` · **obj 107** · AK: 3/6.
Screenshot: `s11-insert-function.png`.
- MS (UI): Insert Function (search, category, list), then Function Arguments.
- Gaps: HST combines both in one wizard. The title should be "Chèn hàm" (vi?), and the category names need MS wording ("Toán & Lượng giác", "Tra cứu & Tham chiếu"…).
- Class **a**. Hours **1.5**.

### Slides

**P1 Slide Properties (Thuộc tính trang)** — `.uno:PageSetup` · `sd/sdraw/drawpagedialog.ui` + `cui/{pageformatpage,areatabpage,transparencytabpage}.ui` · **obj 152** · AK: container 0/4.
Screenshots: `p01-slide-properties.png`, tabs 2–4.
- MS ✔ [Change slide size](https://support.microsoft.com/en-us/powerpoint/change-the-size-of-your-powerpoint-slides) and [Format Background](https://support.microsoft.com/en-us/office/add-or-change-the-background-color-of-slides) (pane).
- Gaps: the title says "trang" instead of "trang chiếu". Paper tray, margins and "Số trang chiếu" are print-oriented extras.
- Class **b**: hide the printer fields for Impress in `dlgpage.cxx`.
- Hours **1 / 2 / 0 = 3**.

**P2 Transitions (sidebar)** — `sd/simpress/slidetransitionspanel.ui` · **obj 54** · AK: 0/0.
Screenshot: `p02-transitions-sidebar.png`.
- MS (UI): the Transitions ribbon tab (gallery, Effect Options, Sound, Duration, Apply To All, Advance Slide).
- Gaps: the content matches. MS has a ribbon tab where HST has a sidebar; that is ribbon work.
- Class **a**. Hours **1**.

**P3 Animation (sidebar) + Effect Options** — `sd/simpress/{customanimationspanel,customanimationproperties,customanimationeffecttab,customanimationtimingtab,customanimationtexttab}.ui` · **obj 157** · AK: panel 1/5.
Screenshot: `p03-animation-sidebar.png`.
- MS (UI): the Animations tab plus Animation Pane. The Effect Options dialog has **Effect | Timing | Text Animation**, which is *identical* to HST's tabs.
- Gaps: "Thời hạn" (animation) and "Thời lượng" (transition) should be unified.
- Class **a**. Hours **1.5**.

**P4 Slide Show Settings (Thiết lập trình chiếu)** — `.uno:PresentationDialog` · `sd/simpress/presentationdialog.ui` (**already patched by `hst-debrand.patch`**) · **obj 80** · AK: 13/17.
Screenshot: `p04-slideshow-settings.png`.
- MS ✔ [Create a self-running presentation](https://support.microsoft.com/en-us/office/create-a-self-running-presentation-57fc41ae-f36a-4fb5-94a3-52d5bc466037): Show type, Show options, Show slides, Advance slides, Multiple monitors.
- Gaps:
  - **Terminology bug:** the dialog mixes "**ảnh chiếu**" and "trang chiếu" ("Mọi ảnh chiếu", "đổi ảnh chiếu").
  - **Group order:** differs from MS.
- Class **a**: a .ui reorder, folded into the existing debrand patch.
- Hours **2.5**.

## 3. Summary

### Hours by class (recommended MS-close scope)

| | a (l10n / config / small .ui) | b (.ui + C++ tab wiring) | c (new C++ logic) | Total |
|---|---|---|---|---|
| Writer (18) | 26.5 | 122 | 42 | 190.5 |
| Sheets (10) | 15.5 | 38.5 | 16 | 70 |
| Slides (4) | 6 | 2 | 0 | 8 |
| Cross-cutting: X1 CJK off (config xcd) 2 h; X2 reuse the screenshot harness as a regression check 4 h | 6 | 0 | 0 | 6 |
| **Total** | **54** | **162.5** | **58** | **274.5** |

Writer's b column includes Find & Replace's optional 16 h. Without it, the total is 258.5 h.

### Recommended order by user impact

1. **beta.5, class a, about 54 h. All of it is safe in beta.5**, because it is overrides/config plus four tiny .ui patches.
   1. X1 CJK off (removes Asian clutter from Font, Paragraph and Format Cells).
   2. l10n bug fixes:
      - Word Count duplicate label;
      - Hyperlink English buttons (.ui translatable);
      - Insert Table English style names;
      - Slide Show "ảnh chiếu";
      - Format Cells "General";
      - Print tab "HST Office Writer".
   3. Titles to MS terms: Font "Phông chữ", Page Setup "Thiết lập trang", Validity "Xác thực dữ liệu", Function Wizard "Chèn hàm", Slide Properties "…trang chiếu".
   4. Access-key pass with `check-access-keys.py` on: Find & Replace (5 duplicates), Table Properties (4), Image (6), Page Number (0 keys), Sort, Special Character.
   5. Ribbon "Page Setup" → `.uno:PageSettingDialog`.
2. **Post-beta.5, class b by impact**:
   1. W1/S1 Font+Effects merge (one job, both dialogs): 18 h.
   2. S1 Format Cells tab order and Fill: 4 h.
   3. W2 Paragraph: 12 h.
   4. W5 Page Setup split: 14 h.
   5. S7 sheet Page Setup: 8.5 h.
   6. W8 Image wrap styles: 18 h.
   7. W7 Table Properties Row/Cell: 22.5 h.
   8. W4 Borders & Shading: 13 h.
   9. W17 Hyperlink order: 2.5 h.
   10. Then the optional Find tabs, Sort grid and conditional formatting regrouping.
3. **Class c (feature gaps), by request frequency**:
   1. Excel Merge cells checkbox and Accounting category: 10 h.
   2. Paragraph Special indent: 8 h.
   3. Table alt text: 8 h.
   4. Special Characters tab: 8 h.
   5. AutoFit on Insert Table: 6 h.
   6. Page-number Start at: 6 h.
   7. Word Count pages/paragraphs: 4 h.
   8. Sheet print titles: 4 h.
   9. The rest.

### Rebase risk summary

- **Class a:** near zero. `apply-overrides.py` fails loudly when upstream msgids change.
- **Class b/c:** about 14 new or changed upstream C++/.ui files across `cui`, `sw`, `sc`, `sd` and `svx`. These are the most churned dialog sources upstream. Estimate 0.5–1 h of rebase work per touched dialog per LibreOffice major release. Prefer adding new HST pages and dialogs (new files, little conflict) over editing upstream pages in place, and keep every `weld_*` id and page id listed in §1.5.

## Unresolved questions

1. Microsoft's Vietnamese terms (vi?) are unverified: the vi-vn support pages could not be fetched. They need confirming against MS Office vi-VN or the Microsoft terminology collection before the overrides are written.
2. Is dropping CJK by default acceptable for HST's market (Chinese/Japanese input users)? Alternative: keep CJK on only when a CJK keyboard or locale is detected (upstream logic), and stop shipping `cjk.xcd` defaults.
3. Insert Table style names: is the source string translatable (an l10n row) or hard-coded (a patch)? This was not traced.
4. Should Find & Replace gain MS-style tabs (16 h), or is the sidebar/Navigator "Go To" enough?
5. Header/footer and transitions/animations are ribbon-contextual in MS. Should they go to the ribbon track (hst-ribbon-*) rather than to the dialogs?
