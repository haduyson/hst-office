# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""#CALC! for the other empty arrays and for nested arrays of the LAMBDA helpers
(hst-sheets-calc-error-empty-nested-arrays.patch).

Offline checks of the patch text: every changed error goes through the scope of the first #CALC! values
(sc::hst::EmptyResultError / ExcelResults), so an .ods without the HST mark keeps LibreOffice's errors, and the
CppUnit test covers each case. The results themselves: CppunitTest_sc_hst_excel_parity."""
import os
import unittest

from _paths import ROOT
from patch_sections import added, removed

PATCH = "hst-sheets-calc-error-empty-nested-arrays.patch"
INTERPR1 = "sc/source/core/tool/interpr1.cxx"
INTERPR5 = "sc/source/core/tool/interpr5.cxx"
TEST = "sc/qa/unit/uicalc/hstexcelparity.cxx"


class SheetsCalcErrorPatch(unittest.TestCase):
    def test_in_series_after_the_first_calc_error(self):
        with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
            names = [n.strip() for n in handle if n.strip() and not n.startswith("#")]
        self.assertIn(PATCH, names)
        self.assertGreater(names.index(PATCH), names.index("hst-sheets-excel-parity.patch"))
        self.assertGreater(names.index(PATCH), names.index("hst-sheets-lambda-functions.patch"))

    def test_empty_arrays_use_the_scoped_error(self):
        code = added(PATCH, INTERPR1)
        # DROP of every row and of every column; TAKE, TOCOL/TOROW and UNIQUE without a result
        self.assertEqual(code.count("sc::hst::EmptyResultError(mrDoc, FormulaError::IllegalArgument)"), 2)
        self.assertEqual(code.count("sc::hst::EmptyResultError(mrDoc, FormulaError::NotAvailable)"), 3)
        self.assertEqual(removed(PATCH, INTERPR1).count("PushNA();"), 3)
        self.assertEqual(removed(PATCH, INTERPR1).count("PushIllegalArgument();"), 2)

    def test_nested_arrays_in_every_lambda_helper(self):
        code = added(PATCH, INTERPR5)
        self.assertIn("!sc::hst::ExcelResults(rDoc)", code)  # scope: older .ods keep #VALUE! elements
        self.assertIn("return nCols != 1 || nRows != 1;", code)
        # BYCOL, BYROW, MAKEARRAY, MAP, SCAN: one #CALC! for the formula
        self.assertEqual(code.count("if (lcl_HstNestedArrayResult(mrDoc, "), 5)
        self.assertEqual(code.count("PushError(FormulaError::Calculation); // HST: nested arrays, #CALC!"), 5)

    def test_cppunit_covers_each_case(self):
        test = added(PATCH, TEST)
        for formula in ("DROP(A1:A5,5)", "TAKE(A1:A5,0)", "TOCOL(B1:B2,2)", "UNIQUE(C1:C2,,TRUE)",
                        "BYROW(", "BYCOL(", "MAP(", "MAKEARRAY(", "SCAN("):
            self.assertIn(formula, test)
        self.assertIn("LogicalTextMode::LegacyOds", test)


if __name__ == "__main__":
    unittest.main()
