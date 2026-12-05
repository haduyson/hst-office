# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Sheets page numbers on or off where the user works (hst-sheets-page-number-toggle.patch).

Page Layout > Page Setup ends with the "Số trang" switch (.uno:HstPageNumbers, checked while the sheet's page style
prints its footer), and the PDF options offer "In số trang" for one export without changing the document. Offline
checks of the patch text, the ribbon data, the KeyTip and the feature search words; the behaviour is tested by
CppunitTest_sc_pdf_export and tests/runtime/check-sheets-page-numbers.py."""
import json
import os
import re
import unittest

from _paths import ROOT
from patch_sections import added, po_entries, sections

PATCH = "hst-sheets-page-number-toggle.patch"
CALC_UI = "sc/uiconfig/scalc/ui/notebookbar.ui"
PDF_UI = "filter/uiconfig/ui/pdfgeneralpage.ui"
SC_PO = "translations/source/vi/sc/messages.po"
FILTER_PO = "translations/source/vi/filter/messages.po"
UI_PO = "translations/source/vi/officecfg/registry/data/org/openoffice/Office/UI.po"


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


class SheetsPageNumberTogglePatch(unittest.TestCase):
    def test_last_in_series_after_new_workbook_default(self):
        names = [n.strip() for n in read("patches", "libreoffice", "series").splitlines()
                 if n.strip() and not n.startswith("#")]
        self.assertGreater(names.index(PATCH), names.index("hst-sheets-new-workbook-no-header-footer.patch"))
        self.assertGreater(names.index(PATCH), names.index("hst-ribbon-v3-ui.patch"))

    def test_default_stays_off(self):
        # the patch does not switch the footer of a new workbook on: the default style keeps ATTR_PAGE_ON false
        self.assertNotIn("ATTR_PAGE_ON, true", added(PATCH, "sc/source/core/data/stlpool.cxx"))

    def test_ribbon_button(self):
        ui = added(PATCH, CALC_UI)
        self.assertIn('<property name="action-name">.uno:HstPageNumbers</property>', ui)
        self.assertIn('<property name="icon-name">cmd/lc_insertpagenumberfield.png</property>', ui)
        self.assertIn('context="TabbedCalc|btnLayoutHstPageNumbers">Page Numbers</property>', ui)
        self.assertIn('name="hst-ribbon-description"', ui)
        self.assertIn("kinds=MMMMMMMM", ui)
        later = json.loads(read("data", "ribbon", "ribbon-v3-later.json"))
        # since hst-sheets-page-numbers-ribbon-placement.patch: right after Đầu trang và chân trang
        self.assertEqual([{"k": "HstPageNumbers", "kind": "M", "t": "Số trang"}],
                         later["apps"]["sheets"]["items_after"]["LayoutLabel"]["gdLayoutPage"]["EditHeaderAndFooter"])

    def test_pdf_option_never_stored_in_profile(self):
        dialog = added(PATCH, "filter/source/pdf/impdialog.cxx")
        self.assertIn('"HstPageNumbers"_ustr', dialog)
        self.assertNotIn("WriteBool( u\"HstPageNumbers\"", dialog)
        self.assertIn('id="pagenumbers"', added(PATCH, PDF_UI))

    def test_vietnamese_strings(self):
        sc_po = added(PATCH, SC_PO)
        self.assertIn('msgctxt "TabbedCalc|btnLayoutHstPageNumbers"\nmsgid "Page Numbers"\nmsgstr "Số trang"', sc_po)
        self.assertEqual(("Page Numbers", "Số trang"), po_entries(sc_po)["STR_UNDO_HST_PAGE_NUMBERS"])
        self.assertEqual(("Print page _numbers", "In số trang (_N)"),
                         po_entries(added(PATCH, FILTER_PO))["pdfgeneralpage|pagenumbers"])
        self.assertIn('msgid "Page Numbers"\nmsgstr "Số trang"', added(PATCH, UI_PO))
        for text in (sc_po, added(PATCH, FILTER_PO), added(PATCH, UI_PO)):
            for msgstr in re.findall(r'^msgstr "(.*)"$', text, re.M):
                self.assertTrue(msgstr, "every new string is translated")

    def test_keytip_and_feature_search(self):
        self.assertIn('{ "HstPageNumbers", "NU" }', added(PATCH, "sfx2/source/notebookbar/HstKeyTipTable.hxx"))
        search = read("extensions", "hst-vietnamese-tools", "FeatureSearch.xcu")
        node = search[search.index("<value>.uno:HstPageNumbers</value>"):]
        words = node[:node.index("</node>")]
        for word in ("số trang", "page number", "in số trang"):
            self.assertIn(word, words)

    def test_touched_files(self):
        self.assertTrue({CALC_UI, PDF_UI, "sc/source/ui/docshell/hstpagenumbers.cxx",
                         "sc/source/ui/view/printfun.cxx", "filter/source/pdf/pdfexport.cxx",
                         "sc/qa/extras/scpdfexport.cxx"} <= set(sections(PATCH)))


if __name__ == "__main__":
    unittest.main()
