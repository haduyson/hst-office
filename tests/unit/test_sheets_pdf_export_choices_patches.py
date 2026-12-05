# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Sheets PDF export and page setup choices made after 1.0.5 (offline checks of the patch texts).

The behaviour is tested by CppunitTest_filter_pdf and CppunitTest_sc_pdf_export (named in each patch header);
these checks keep the patches in the series after the patches they build on and pin what they must not change."""
import os
import unittest

from _paths import ROOT
from patch_sections import added, sections

BOOKLET = "hst-sheets-pdf-booklet-selected-sheets.patch"
BOOKMARKS = "hst-sheets-pdf-no-sheet-bookmarks.patch"
PAGE_NUMBERS = "hst-sheets-pdf-page-numbers-this-session.patch"
HF_SPACING = "hst-page-style-header-footer-off-keeps-spacing.patch"
HF_EDIT = "hst-sheets-header-footer-always-editable.patch"
RIBBON = "hst-sheets-page-numbers-ribbon-placement.patch"
CALC_UI = "sc/uiconfig/scalc/ui/notebookbar.ui"
PDF_FILTER = "filter/source/pdf/pdffilter.cxx"


def series():
    with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
        return [n.strip() for n in handle if n.strip() and not n.startswith("#")]


class SheetsPdfExportChoicesPatches(unittest.TestCase):
    def assert_after(self, patch, *earlier):
        names = series()
        self.assertIn(patch, names)
        for name in earlier:
            self.assertGreater(names.index(patch), names.index(name), f"{patch} after {name}")

    def test_booklet_selected_sheets(self):
        self.assert_after(BOOKLET, "hst-sheets-direct-pdf-selected-sheets.patch", "hst-pdf-export-booklet.patch",
                          "hst-backstage-booklet-update.patch")
        code = added(BOOKLET, PDF_FILTER)
        # only filter data that asks for the booklet alone counts as a direct export: the options dialog keeps its range
        self.assertIn('rProp.Name == "Booklet" || rProp.Name == "BookletKeepPageSize"', code)
        self.assertIn("bSelectionOnly", code)
        self.assertIn("testCalcExportBookletExportsSelectedSheets", added(BOOKLET, "filter/qa/pdf.cxx"))
        self.assertEqual({PDF_FILTER, "filter/qa/pdf.cxx"}, set(sections(BOOKLET)))

    def test_no_sheet_bookmarks_by_default(self):
        self.assert_after(BOOKMARKS, BOOKLET)
        dialog = added(BOOKMARKS, "filter/source/pdf/impdialog.cxx")
        # the profile's ExportBookmarks belongs to text documents: a spreadsheet never writes it
        self.assertIn('if ( mbIsSpreadsheet )\n        HstSheetsBookmarksThisSession() = mbExportBookmarksUserSelection;\n'
                      '    else\n        maConfigItem.WriteBool( u"ExportBookmarks"_ustr, mbExportBookmarks );', dialog)
        self.assertIn("HstSheetsBookmarksThisSession().value_or( false )", dialog)
        export = added(BOOKMARKS, "filter/source/pdf/pdfexport.cxx")
        self.assertIn("!bExportBookmarksGiven && !bPDFUACompliance", export)
        self.assertIn("com.sun.star.sheet.SpreadsheetDocument", export)
        self.assertIn("if (!bHstSpreadsheet)", added(BOOKMARKS, PDF_FILTER))
        qa = added(BOOKMARKS, "filter/qa/pdf.cxx")
        for name in ("testCalcPdfMakesNoSheetBookmarks", "testWriterPdfKeepsHeadingBookmarks"):
            self.assertIn(name, qa)

    def test_direct_export_keeps_page_numbers_choice(self):
        self.assert_after(PAGE_NUMBERS, BOOKMARKS, "hst-sheets-page-number-toggle.patch")
        dialog = added(PAGE_NUMBERS, "filter/source/pdf/impdialog.cxx")
        self.assertIn("HstSheetsPageNumbersThisSession().value_or( mbHstPageNumbersOfStyle )", dialog)
        self.assertIn("HstSheetsPageNumbersThisSession().reset();", dialog)
        # kept for the session only: never in the profile's PDF options
        self.assertNotIn("WriteBool", dialog)
        code = added(PAGE_NUMBERS, PDF_FILTER)
        self.assertIn('makePropertyValue(u"HstPageNumbers"_ustr, *oPageNumbers)', code)
        tip = added(PAGE_NUMBERS, "translations/source/vi/filter/messages.po")
        self.assertIn("nút Xuất PDF giữ lựa chọn này", tip)
        self.assertIn("Export Directly as PDF keeps your choice", added(PAGE_NUMBERS, "filter/uiconfig/ui/pdfgeneralpage.ui"))

    def test_header_footer_off_keeps_spacing(self):
        self.assert_after(HF_SPACING, "hst-sheets-new-workbook-no-header-footer.patch", "hst-dlg-header-footer.patch")
        code = added(HF_SPACING, "svx/source/dialog/hdft.cxx")
        # the footer's spacing is the upper space of its set, the header's the lower one
        self.assertIn("m_nId == SID_ATTR_PAGE_HEADERSET ? rUL.GetLower() : rUL.GetUpper()", code)
        self.assertIn("if ( nDist > 0 && nHeight > 0 )", code)
        self.assertIn("if ( bHstDefaultSpacing )", code)
        self.assertEqual({"svx/source/dialog/hdft.cxx"}, set(sections(HF_SPACING)))

    def test_header_footer_always_editable(self):
        self.assert_after(HF_EDIT, HF_SPACING, "hst-sheets-page-number-toggle.patch")
        removed_state = [line for line in sections(HF_EDIT)["sc/source/ui/docshell/docsh4.cxx"]
                         if line.startswith("-") and "rSet.DisableItem( nWhich );" in line]
        self.assertTrue(removed_state, "SID_HFEDIT is no longer disabled with both parts off")
        docsh = added(HF_EDIT, "sc/source/ui/docshell/docsh4.cxx")
        self.assertIn("sc::pagenumbers::SwitchOnEditedHeaderFooter", docsh)
        self.assertIn("PageStyleModified( pStyleSheet->GetName(), false );", docsh)
        helper = added(HF_EDIT, "sc/source/ui/docshell/hstpagenumbers.cxx")
        # only a non-empty text whose content (words, fields) changed switches a part on: the dialog's own pool
        # makes ScPageHFItem::operator== unequal for an untouched text, so it must not decide
        self.assertNotIn("*pNew == rStyleSet.Get(nText)", helper)
        self.assertIn("/*bWithFormatting=*/false, /*bNotEmptyOnly=*/true", helper)
        self.assertIn("pField->GetClassId()", helper)
        # OK without a change leaves the style and the modified state alone
        self.assertIn("sc::pagenumbers::IsHeaderFooterTextChanged(", docsh)
        self.assertNotIn("\n                                SetDocumentModified();\n                                xRequest->Done();",
                         docsh)
        qa = added(HF_EDIT, "sc/qa/extras/scpdfexport.cxx")
        for case in ("// 1. OK without a change", "// 2. The header typed", "// 3. The footer typed",
                     "CPPUNIT_ASSERT(!(lcl_dialogOutput(rFooter) == rFooter));"):
            self.assertIn(case, qa)
        self.assertIn("SC_DLLPUBLIC bool SwitchOnEditedHeaderFooter",
                      added(HF_EDIT, "sc/source/ui/inc/hstpagenumbers.hxx"))

    def test_page_numbers_after_header_footer_and_in_print_preview(self):
        self.assert_after(RIBBON, HF_EDIT, "hst-sheets-page-number-toggle.patch", "hst-ribbon-v3-ui.patch")
        import json
        import sys
        sys.path.insert(0, os.path.join(ROOT, "scripts", "patches"))
        import ribbon_v3_tree_check as check
        with open(check.DATA, encoding="utf-8") as handle:
            data = json.load(handle)
        with open(check.LATER, encoding="utf-8") as handle:
            data = check.later_design(data, json.load(handle))
        sheets = next(app for app in data["apps"] if app["id"] == "sheets")
        groups = {(tab["id"], group["id"]): [item["k"] for item in group["items"]]
                  for tab in sheets["tabs"] for group in tab["groups"]}
        for key in (("LayoutLabel", "gdLayoutPage"), ("PrintLabel", "gdPrintPage")):
            keys = groups[key]
            self.assertEqual(keys.index("EditHeaderAndFooter") + 1, keys.index("HstPageNumbers"), key)
            self.assertEqual(1, keys.count("HstPageNumbers"))
        ui = added(RIBBON, CALC_UI)
        self.assertIn('id="btnPrintHstPageNumbers"', ui)
        self.assertIn("kinds=MMMMM", ui)
        self.assertIn("SID_HST_PAGE_NUMBERS", added(RIBBON, "sc/sdi/prevwsh.sdi"))
        self.assertIn("sc::pagenumbers::Execute( *pDocShell, pPreview->GetTab(), rReq );",
                      added(RIBBON, "sc/source/ui/view/prevwsh.cxx"))
        self.assertIn('msgctxt "TabbedCalc|btnPrintHstPageNumbers"\nmsgid "Page Numbers"\nmsgstr "Số trang"',
                      added(RIBBON, "translations/source/vi/sc/messages.po"))
        with open(os.path.join(ROOT, "scripts", "patches", "check-ribbon-v3-parity.py"), encoding="utf-8") as handle:
            self.assertIn(RIBBON, handle.read())

    def test_items_after_rejects_a_missing_anchor(self):
        import sys
        sys.path.insert(0, os.path.join(ROOT, "scripts", "patches"))
        import ribbon_v3_tree_check as check
        data = {"apps": [{"id": "a", "tabs": [{"id": "T", "groups": [{"id": "G", "items": [{"k": "X"}]}]}]}]}
        later = {"apps": {"a": {"items_after": {"T": {"G": {"Y": [{"k": "Z"}]}}}}}}
        with self.assertRaises(ValueError):
            check.later_design(data, later)
        later = {"apps": {"a": {"items_after": {"T": {"G": {"X": [{"k": "Z"}]}}}}}}
        self.assertEqual(["X", "Z"], [i["k"] for i in check.later_design(data, later)["apps"][0]["tabs"][0]["groups"][0]["items"]])


if __name__ == "__main__":
    unittest.main()
