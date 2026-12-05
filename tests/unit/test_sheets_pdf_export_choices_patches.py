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


if __name__ == "__main__":
    unittest.main()
