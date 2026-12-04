# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""hst-calc-open-recalc-speed.patch (offline: reads the patch hunks).

SUMIF/COUNTIF/COUNTIFS... of a formula group calculated in threads take their rows from an index of the criteria
column (sc/source/core/hst/hstequalmatchindex.cxx) instead of scanning the column once per formula. The patch must
stay removable and must not change what the scan decides:
- upstream files only gain lines (a hook before the existing scan, never a change to it);
- the index is used only during a threaded formula group calculation and dropped when it starts and ends;
- every proposed row is decided by ScQueryCellIteratorDirect;
- a CppunitTest compares the threaded results with the scan."""
from pathlib import Path
import unittest

PATCHES = Path(__file__).resolve().parents[2] / "patches/libreoffice"
NAME = "hst-calc-open-recalc-speed.patch"
INDEX = "sc/source/core/hst/hstequalmatchindex.cxx"
HEADER = "sc/source/core/inc/hstequalmatchindex.hxx"
INTERPRETER = "sc/source/core/tool/interpr1.cxx"
FORMULA_CELL = "sc/source/core/data/formulacell.cxx"
TEST = "sc/qa/unit/ucalc_parallelism.cxx"


def changes(name):
    """{path: (removed lines, added lines)} of a unified diff."""
    out, current = {}, None
    for line in (PATCHES / name).read_text(encoding="utf-8").splitlines():
        if line.startswith("+++ b/"):
            current = out.setdefault(line[6:].split("\t")[0], ([], []))
        elif current is None or line.startswith(("@@", "--- ")):
            continue
        elif line.startswith("-"):
            current[0].append(line[1:])
        elif line.startswith("+"):
            current[1].append(line[1:])
    return out


class CalcOpenRecalcSpeedPatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ch = changes(NAME)

    def test_in_series_once(self):
        series = [n for n in (PATCHES / "series").read_text(encoding="utf-8").split() if not n.startswith("#")]
        self.assertEqual(series.count(NAME), 1)

    def test_touched_files(self):
        self.assertEqual(set(self.ch), {"sc/Library_sc.mk", INDEX, HEADER, INTERPRETER, FORMULA_CELL, TEST})

    def test_upstream_files_only_gain_lines(self):
        for path, (removed, _) in self.ch.items():
            self.assertEqual(removed, [], path)

    def test_hooks_fall_back_to_the_scan(self):
        added = "\n".join(self.ch[INTERPRETER][1])
        # SUMIF/AVERAGEIF, COUNTIF, COUNTIFS/SUMIFS...: an "else if" in front of the untouched scan.
        self.assertEqual(added.count("else if (sc::hst::EqualMatchRows xMatchRows = sc::hst::FindEqualMatchRows("), 3)
        self.assertEqual(added.count("mrDoc, mrContext, nTab1, rParam, pMyFormulaCell))"), 3)
        self.assertNotIn("ScQueryCellIteratorDirect", added)

    def test_index_lives_only_during_threaded_group_calculation(self):
        added = [line.strip() for line in self.ch[FORMULA_CELL][1]]
        self.assertEqual(added.count("sc::hst::ClearEqualMatchIndexes();"), 2)
        index = "\n".join(self.ch[INDEX][1])
        self.assertIn("if (!rDoc.IsThreadedGroupCalcInProgress() || !pFormulaCell)\n        return false;", index)

    def test_scan_decides_every_proposed_row(self):
        index = "\n".join(self.ch[INDEX][1])
        self.assertIn("aRowParam.nRow1 = aRowParam.nRow2 = nRow;", index)
        self.assertIn("ScQueryCellIteratorDirect aCellIter(rDoc, rContext, mnTab, aRowParam, false, false);", index)
        self.assertIn("if (aCellIter.GetFirst())\n            xRows->push_back(nRow);", index)
        # Cells are keyed by the evaluator's own string, and a cell that would be calculated is never read.
        self.assertIn("aEvaluator.getCellSharedString(rCell, nRow, nCol)", index)
        self.assertIn("rCell.getFormula()->NeedsInterpret()", index)

    def test_only_plain_equal_criteria_are_served(self):
        index = "\n".join(self.ch[INDEX][1])
        for condition in ("rEntry.eOp != SC_EQUAL", "rItem.mbMatchEmpty || rItem.mbRoundForFilter",
                          "rParam.eSearchType != utl::SearchParam::SearchType::Normal", "rParam.nCol1 != rParam.nCol2",
                          "!ScQueryEvaluator::isMatchWholeCell(rDoc, SC_EQUAL)", "rParam.mbRangeLookup"):
            self.assertIn(condition, index)

    def test_cppunit_compares_with_the_scan(self):
        test = "\n".join(self.ch[TEST][1])
        self.assertIn("testHstEqualMatchIndexSameAsScan", test)
        self.assertIn("lcl_hstSetThreadedCalculation(false);", test)
        self.assertIn("CPPUNIT_ASSERT_EQUAL_MESSAGE(aMsg.getStr(), aScanned[i].first, aIndexed[i].first);", test)
        for function in ("=SUMIF(", "=COUNTIF(", "=COUNTIFS(", "=SUMIFS(", "=AVERAGEIF("):
            self.assertIn(function, test)

    def test_licenses(self):
        for path in (INDEX, HEADER):
            self.assertIn(" * SPDX-License-Identifier: LicenseRef-HST-Proprietary", self.ch[path][1])


if __name__ == "__main__":
    unittest.main()
