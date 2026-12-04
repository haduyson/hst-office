# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Opening an .xlsx without stored formula results keeps the window painting and shows the recalculation
(hst-calc-xlsx-recalc-progress.patch).

Offline checks of the patch text: the hard recalculation at load runs under sc::LoadRecalcProgress only when the
load has a status indicator; threaded groups are split into row chunks only while a progress is registered, with the
plain one-piece calculation otherwise; events are handled only outside a threaded calculation, with every top-level
window locked; and both new strings have their Vietnamese text. The behaviour itself is tested by
CppunitTest_sc_parallelism and on Windows (IsHungAppWindow while a large file opens)."""
import os
import unittest

from _paths import ROOT
from patch_sections import added, after, po_entries, sections

PATCH = "hst-calc-xlsx-recalc-progress.patch"
HEADER = "sc/inc/hstloadrecalcprogress.hxx"
IMPL = "sc/source/core/tool/hstloadrecalcprogress.cxx"
CELL = "sc/source/core/data/formulacell.cxx"
IMPORT = "sc/source/filter/oox/workbookfragment.cxx"
PO = "translations/source/vi/sc/messages.po"


class CalcXlsxRecalcProgress(unittest.TestCase):
    def test_last_in_series_and_self_contained(self):
        with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
            names = [n.strip() for n in handle if n.strip() and not n.startswith("#")]
        self.assertIn(PATCH, names)
        # after the import fixes it builds on
        for earlier in ("hst-calc-xlsx-shared-formula-results.patch", "hst-threadpool-no-timeout-abort.patch"):
            self.assertGreater(names.index(PATCH), names.index(earlier))
        self.assertEqual(set(sections(PATCH)), {
            "sc/Library_sc.mk", HEADER, IMPL, "sc/inc/strings.hrc", CELL, IMPORT, PO, "sc/qa/unit/parallelism.cxx"})
        self.assertIn("sc/source/core/tool/hstloadrecalcprogress \\", added(PATCH, "sc/Library_sc.mk"))

    def test_only_visible_loads_get_a_progress(self):
        code = after(PATCH, IMPORT)
        self.assertIn("getBaseFilter().getStatusIndicator()", code)
        self.assertIn("xIndicator.is())", code)
        self.assertIn("oProgress.emplace(rDoc, xIndicator);", code)
        # the recalculation itself is the same call, never skipped
        self.assertEqual(code.count("rDocSh.DoHardRecalc();"), 1)
        self.assertLess(code.index("oProgress.emplace"), code.index("rDocSh.DoHardRecalc();"))
        self.assertLess(code.index("rDocSh.DoHardRecalc();"), code.index("oProgress->Finished();"))
        # main thread, one at a time
        impl = added(PATCH, IMPL)
        self.assertIn("Application::IsMainThread() && s_pActive.compare_exchange_strong(pNone, this)", impl)

    def test_chunks_only_under_a_progress(self):
        code = after(PATCH, CELL)
        body = code.split("auto aCalculateRows = [&](SCROW nFromOffset, SCROW nToOffset)")[1]
        self.assertIn("nColStart, nColEnd, nFromOffset, nToOffset));", body)
        self.assertIn("if (!pLoadProgress)\n            aCalculateRows(nStartOffset, nEndOffset);", body)
        loop = body.split("for (SCROW nFrom = nStartOffset; nFrom <= nEndOffset;)")[1].split("return true;")[0]
        # the progress is serviced after a chunk, once the threads are done and the flag is down
        self.assertLess(loop.index("aCalculateRows(nFrom, nTo);"), loop.index("pLoadProgress->CellsDone("))
        # nothing in the chunk itself services the progress (the threads still run there)
        chunk = body.split("// HST Office: during a full recalculation at load")[0]
        self.assertIn("rDocument.HandleStuffAfterParallelCalculation(", chunk)
        self.assertNotIn("CellsDone", chunk)
        # a cell calculated on the main thread reports outside a threaded calculation only
        tail = added(PATCH, CELL).split("pCode->ClearRecalcModeMustAfterImport();")[0]
        self.assertIn("if (!rDocument.IsThreadedGroupCalcInProgress())", tail)
        self.assertIn("pLoadProgress->CellsDone(1);", tail)

    def test_events_under_locked_windows(self):
        impl = added(PATCH, IMPL)
        start = impl.split("void LoadRecalcProgress::Start()")[1].split("\n}\n")[0]
        self.assertIn("mxLocker->incBusy(nullptr);", start)
        tick = impl.split("void LoadRecalcProgress::Tick()")[1].split("\n}\n")[0]
        self.assertLess(tick.index("Start();"), tick.index("Application::Reschedule(true)"))
        dtor = impl.split("LoadRecalcProgress::~LoadRecalcProgress()")[1].split("\n}\n")[0]
        self.assertIn("mxLocker->decBusy();", dtor)
        # the bar goes back to the load's own text before the windows are unlocked
        self.assertLess(dtor.index("ScResId(STR_LOAD_DOC)"), dtor.index("mxLocker->decBusy();"))
        # no nested servicing: Get() hides the progress while its events are handled
        self.assertIn("!pActive->mbInTick", impl)

    def test_note_after_a_long_recalculation(self):
        impl = added(PATCH, IMPL)
        self.assertIn("constexpr std::chrono::seconds NOTE_AFTER(3);", impl)
        self.assertIn('AppendInfoBarWhenReady(u"hst-recalc-on-load"_ustr', impl)
        self.assertIn("InfobarType::INFO", impl)

    def test_vietnamese_texts(self):
        entries = po_entries(added(PATCH, PO))
        self.assertEqual(entries["STR_HST_RECALC_ON_LOAD_PROGRESS"],
                         ("Recalculating formulas…", "Đang tính lại công thức…"))
        msgid, msgstr = entries["STR_HST_RECALC_ON_LOAD_DONE"]
        self.assertTrue(msgstr.startswith("Tệp không có kết quả công thức lưu sẵn nên đã được tính lại (%1 công thức, "
                                          "%2 giây)."))
        for placeholder in ("%1", "%2"):
            self.assertEqual(msgid.count(placeholder), 1)
            self.assertEqual(msgstr.count(placeholder), 1)
        hrc = added(PATCH, "sc/inc/strings.hrc")
        for key, (english, _) in entries.items():
            self.assertIn(f'NC_("{key}", "{english}")', hrc)


if __name__ == "__main__":
    unittest.main()
