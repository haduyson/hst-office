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


if __name__ == "__main__":
    unittest.main()
