# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""hst-calc-open-recalc-match-index.patch (offline: reads the patch hunks).

MATCH(x; range; 0), VLOOKUP, XLOOKUP and XMATCH with an exact match take the row from the index of
hst-calc-open-recalc-speed.patch instead of scanning the range once per formula. The patch must stay removable on
its own (last in the series, after the patch whose index it extends) and must not change what the scan decides:
- the index only proposes rows; lcl_LookupQuery() itself decides each of them, with the same parameters;
- only an "equal to" lookup searching forwards is served, and the scan stays the fallback;
- outside a threaded group, indexes live only in ScDocument::CalcAll() and are dropped when a looked-up range
  announces a change;
- a CppunitTest compares the results with the indexes switched off."""
from pathlib import Path
import unittest

PATCHES = Path(__file__).resolve().parents[2] / "patches/libreoffice"
NAME = "hst-calc-open-recalc-match-index.patch"
BASE = "hst-calc-open-recalc-speed.patch"
INDEX = "sc/source/core/hst/hstequalmatchindex.cxx"
HEADER = "sc/source/core/inc/hstequalmatchindex.hxx"
INTERPRETER = "sc/source/core/tool/interpr1.cxx"
DOCUMENT = "sc/source/core/data/document.cxx"
CACHE = "sc/source/core/tool/lookupcache.cxx"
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


class CalcOpenRecalcMatchIndexPatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ch = changes(NAME)

    def test_last_in_series_after_the_index_it_extends(self):
        series = [n for n in (PATCHES / "series").read_text(encoding="utf-8").split() if not n.startswith("#")]
        self.assertEqual(series.count(NAME), 1)
        self.assertGreater(series.index(NAME), series.index(BASE))
        self.assertGreater(series.index(NAME), series.index("hst-calc-xlsx-recalc-progress.patch"))

    def test_touched_files(self):
        self.assertEqual(set(self.ch), {INDEX, HEADER, INTERPRETER, DOCUMENT, CACHE, TEST})
        # no new file: removing the patch leaves the index of the other patch as it was
        text = (PATCHES / NAME).read_text(encoding="utf-8")
        self.assertNotIn("--- /dev/null", text)

    def test_lookup_itself_decides_every_proposed_row(self):
        added = "\n".join(self.ch[INTERPRETER][1])
        hook = added.split("static bool lcl_hstLookupQueryByIndex(")[1].split("\n}\n")[0]
        self.assertIn("if (rEntry.eOp != SC_EQUAL || nSearchMode != LookupSearchMode::Forward)\n        return false;",
                      hook)
        self.assertIn("if (!sc::hst::ProposeEqualLookupRows( rDoc, rContext, rParam, cell, aRows))\n"
                      "        return false;", hook)
        self.assertIn("aRowParam.nRow1 = aRowParam.nRow2 = nRow;", hook)
        self.assertIn("if (lcl_LookupQuery( o_rResultPos, rDoc, rContext, aRowParam, aRowParam.GetEntry(0), cell,\n"
                      "                    refData, nSearchMode, nOpCode ))", hook)
        # rows are tried in ascending order and the first accepted one ends the search
        self.assertLess(hook.index("for (SCROW nRow : aRows)"), hook.index("break;"))
        index = "\n".join(self.ch[INDEX][1])
        self.assertIn("std::sort(rProposed.begin(), rProposed.end());\n    return true;", index)

    def test_scan_stays_the_fallback(self):
        removed, added = self.ch[INTERPRETER]
        scan = ["                bFound = lcl_LookupQuery( o_rResultPos, mrDoc, mrContext, rParam, rEntry,",
                "                    pMyFormulaCell, refData, nSearchMode, nOpCode );"]
        self.assertEqual(removed, scan)  # the one statement that became the fallback
        text = "\n".join(added)
        self.assertIn("if (!lcl_hstLookupQueryByIndex( bFound, o_rResultPos, mrDoc, mrContext, rParam, rEntry,\n"
                      "                            pMyFormulaCell, refData, nSearchMode, nOpCode ))\n"
                      "                    bFound = lcl_LookupQuery( o_rResultPos, mrDoc, mrContext, rParam, rEntry,\n"
                      "                        pMyFormulaCell, refData, nSearchMode, nOpCode );", text)
        for path in (DOCUMENT, CACHE):
            self.assertEqual(self.ch[path][0], [], path)

    def test_lifetime_outside_threads_is_the_full_recalculation(self):
        document = "\n".join(self.ch[DOCUMENT][1])
        self.assertIn("sc::hst::EqualLookupRecalcScope aHstLookupScope(*this);", document)
        index = "\n".join(self.ch[INDEX][1])
        scope = index.split("EqualLookupRecalcScope::EqualLookupRecalcScope(const ScDocument& rDoc)")[1]
        ctor, dtor = scope.split("EqualLookupRecalcScope::~EqualLookupRecalcScope()")
        dtor = dtor.split("\n}\n")[0]
        self.assertIn("ClearEqualMatchIndexes();", ctor)
        self.assertIn("ClearEqualMatchIndexes();", dtor)
        self.assertIn("t_pRecalcDoc = mpOuter;", dtor)
        # this document, this thread, no threads running, no iteration of circular references
        self.assertIn("thread_local const ScDocument* t_pRecalcDoc = nullptr;", index)
        self.assertIn("return t_pRecalcDoc == &rDoc && !rDoc.IsThreadedGroupCalcInProgress()\n"
                      "           && !rDoc.GetDocOptions().IsIter();", index)
        # SUMIF/COUNTIFS... keep the lifetime of the other patch: only lookups are served in the scope
        self.assertIn("if (!rDoc.IsThreadedGroupCalcInProgress() && !(bLookup && isInRecalcScope(rDoc)))", index)
        removed = "\n".join(self.ch[INDEX][0])
        self.assertIn("if (!rDoc.IsThreadedGroupCalcInProgress() || !pFormulaCell)", removed)
        cache = "\n".join(self.ch[CACHE][1])
        self.assertIn("if (!mpDoc->IsThreadedGroupCalcInProgress())\n"
                      "                sc::hst::ClearEqualMatchIndexes();", cache)

    def test_uncalculated_range_is_not_indexed_and_tried_again_later(self):
        index = "\n".join(self.ch[INDEX][1])
        self.assertIn("mbUncalculated = true;", index)
        self.assertIn("return !mbValid && mbUncalculated && ++mnAskedSinceFailure >= mnRetryAfter;", index)
        # only when no other thread can hold the index that is replaced
        self.assertIn("else if (bAlone && it->second->isRetryDue())", index)
        self.assertIn("!rDoc.IsThreadedGroupCalcInProgress());", index)

    def test_cppunit_compares_with_the_scan(self):
        test = "\n".join(self.ch[TEST][1])
        self.assertIn("testHstEqualLookupIndexSameAsScan", test)
        self.assertIn("sc::hst::SetEqualMatchIndexesEnabled(false);", test)
        self.assertIn("CPPUNIT_ASSERT_EQUAL_MESSAGE(aMsg.getStr(), aScanned[i].second, aIndexed[i].second);", test)
        for function in ("=MATCH(", "=VLOOKUP(", "=INDEX(", "=XLOOKUP(", "=XMATCH("):
            self.assertIn(function, test)


if __name__ == "__main__":
    unittest.main()
