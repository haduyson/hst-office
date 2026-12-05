# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Pages with content only in hidden rows or columns (hst-sheets-skip-pages-of-hidden-content.patch), read from the
patch: the emptiness check of a page looks at its visible cells, keeps the cases that can show, and the Page Break
Preview numbers the pages as they print. The behaviour is tested by CppunitTest_sc_hst_print_hidden_content."""
import os
import re
import unittest

from _paths import ROOT

PATCH = os.path.join(ROOT, "patches", "libreoffice", "hst-sheets-skip-pages-of-hidden-content.patch")


def added():
    result, current = {}, None
    with open(PATCH, encoding="utf-8") as handle:
        for line in handle.read().splitlines():
            match = re.match(r"^\+\+\+ b/(\S+)", line)
            if match:
                current = result.setdefault(match.group(1), [])
            elif current is not None and line.startswith("+"):
                current.append(line[1:])
    return {path: "\n".join(lines) for path, lines in result.items()}


class SheetsSkipHiddenPagesPatchTest(unittest.TestCase):
    def setUp(self):
        self.patch = added()

    def test_last_in_series(self):
        with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
            series = [line.strip() for line in handle if line.strip() and not line.startswith("#")]
        self.assertIn("hst-sheets-skip-pages-of-hidden-content.patch", series)

    def test_only_hidden_content_is_left_out(self):
        core = self.patch["sc/source/core/data/documen9.cxx"]
        self.assertIn("bool ScDocument::IsContentOnlyInHiddenCells(", core)
        # what can show keeps the page: merges and notes, then content, borders, background in visible cells
        self.assertIn("HasAttrFlags::Merged | HasAttrFlags::Overlapped", core)
        self.assertIn("IsNotesBlockEmpty(", core)
        self.assertIn("HasAttrFlags::Lines | HasAttrFlags::Shadow", core)
        self.assertIn("pPattern->IsVisible()", core)
        self.assertIn("!IsContentOnlyInHiddenCells(nStartCol, nStartRow, nEndCol, nEndRow, nTab))", core)

    def test_page_break_preview_numbers_printed_pages(self):
        self.assertIn("rData.GetPageNumber(nRowPos, nColPos)", self.patch["sc/source/ui/view/gridwin4.cxx"])
        printfun = self.patch["sc/source/ui/view/printfun.cxx"]
        self.assertIn("rData.SetSkipped(std::move(aSkipped));", printfun)
        # the preview's ScPrintFunc has page data, which turns aTableParam.bSkipEmpty off: the skipped
        # pages follow the print options instead, tested band by band as printing does
        self.assertIn("(pPageData && ScModule::get()->GetPrintOptions().GetSkipEmpty())", printfun)
        self.assertIn("lcl_SetHidden(rDoc, nPrintTab, aBand, nStartCol, *m_aRanges.m_xPageEndX);", printfun)
        test = self.patch["sc/qa/unit/uicalc/hstprinthiddencontent.cxx"]
        self.assertIn('CPPUNIT_ASSERT_EQUAL(u"1 -1"_ustr, previewNumbers());', test)
        self.assertIn('CPPUNIT_ASSERT_EQUAL(u"1 -1 2"_ustr, previewNumbers());', test)
        self.assertIn("nPage += pData[i].CountPrinted();", self.patch["sc/source/ui/docshell/pagedata.cxx"])

    def test_cppunit_test_is_registered(self):
        self.assertIn("CppunitTest_sc_hst_print_hidden_content", self.patch["sc/Module_sc.mk"])
        test = self.patch["sc/qa/unit/uicalc/hstprinthiddencontent.cxx"]
        for name in ("testHiddenRowsOnlyPageIsNotPrinted", "testHiddenColumnsOnlyPageIsNotPrinted",
                     "testWhatShowsKeepsThePage", "testTextOverflowKeepsThePage", "testPrintAreaAndRepeatedRows"):
            self.assertIn(name, test)


if __name__ == "__main__":
    unittest.main()
