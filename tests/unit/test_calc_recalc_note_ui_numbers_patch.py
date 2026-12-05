# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The note after an .xlsx was recalculated during its load writes numbers as the interface language does
(hst-calc-recalc-note-ui-numbers.patch): "453.000 công thức" in Vietnamese even when the locale setting of the PC is
English. Offline checks of the patch text; the note itself is seen by opening a large file without stored results."""
import os
import unittest

from _paths import ROOT
from patch_sections import added, removed, sections

PATCH = "hst-calc-recalc-note-ui-numbers.patch"
IMPL = "sc/source/core/tool/hstloadrecalcprogress.cxx"


class CalcRecalcNoteUiNumbers(unittest.TestCase):
    def test_appended_after_the_note_it_changes(self):
        with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
            names = [n.strip() for n in handle if n.strip() and not n.startswith("#")]
        self.assertIn(PATCH, names)
        self.assertGreater(names.index(PATCH), names.index("hst-calc-xlsx-recalc-progress.patch"))
        self.assertEqual(set(sections(PATCH)), {IMPL})

    def test_both_numbers_use_the_ui_locale(self):
        code = added(PATCH, IMPL)
        self.assertIn("#include <vcl/settings.hxx>", code)
        self.assertIn("Application::GetSettings().GetUILocaleDataWrapper();", code)
        self.assertIn('.replaceFirst("%1", rUILocale.getNum(static_cast<sal_Int64>(mnFormulaCells), 0))', code)
        self.assertIn('.replaceFirst("%2", rUILocale.getNum(nSeconds, 0));', code)
        gone = removed(PATCH, IMPL)
        self.assertIn("ScGlobal::getLocaleData().getNum(", gone)
        self.assertIn("OUString::number(nSeconds)", gone)
        self.assertNotIn("ScGlobal::getLocaleData()", code)


if __name__ == "__main__":
    unittest.main()
