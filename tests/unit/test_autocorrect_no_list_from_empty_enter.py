# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Writer: Enter in an empty paragraph does not make a list of the paragraph above it, as in the reference suite.

Offline checks of hst-autocorrect-no-list-from-empty-enter.patch; the behaviour typed with real key presses (Ctrl+Z,
then Enter in the empty paragraph; text typed while the switch was off) is run by CppunitTest_sw_core_doc."""
import os
import unittest

from _paths import ROOT
from patch_sections import added, removed, sections

PATCH = "hst-autocorrect-no-list-from-empty-enter.patch"
AUTOFMT = "sw/source/core/edit/autofmt.cxx"
QA = "sw/qa/core/doc/doc.cxx"


def series():
    with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip() and not line.startswith("#")]


class NoListFromEmptyEnterTest(unittest.TestCase):
    def test_after_the_list_patches(self):
        names = series()
        self.assertEqual(names.count(PATCH), 1)
        for before in ("hst-autocorrect-list-undo.patch", "hst-autocorrect-options-button.patch",
                       "hst-autocorrect-letter-list.patch", "hst-autocorrect-roman-list-lower-case.patch"):
            self.assertGreater(names.index(PATCH), names.index(before), before)

    def test_only_the_list_option_of_the_paragraph_above(self):
        self.assertEqual(set(sections(PATCH)), {AUTOFMT, QA})
        self.assertEqual(removed(PATCH, AUTOFMT), "")
        code = added(PATCH, AUTOFMT)
        # set only where the paragraph before the empty one is taken, and only the list option is turned off
        self.assertEqual(code.count("bPrevPara = true;"), 1)
        self.assertIn("if (bPrevPara)\n            aAFFlags.bSetNumRule = false;", code)
        self.assertNotIn("bSetNumRuleAfterSpace", code)

    def test_cppunit_covers_undo_and_switch(self):
        qa = added(PATCH, QA)
        for name in ("testHstAutoListNotRemadeByEnterInEmptyParagraph", "testHstAutoListNotMadeOfTextTypedWhileOff"):
            self.assertIn(f"CPPUNIT_TEST_FIXTURE(SwCoreDocTest, {name})", qa)
        self.assertIn('for (std::u16string_view aTyped : { u"1. abc", u"a) abc", u"- abc" })', qa)
        self.assertIn('dispatchCommand(mxComponent, u".uno:Undo"_ustr, {});', qa)
        # a list is still made by the Enter that ends a typed paragraph
        self.assertIn("rEditWin.GetHstAutoCorrectOptions());\n        dispose();", qa)


if __name__ == "__main__":
    unittest.main()
