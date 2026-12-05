# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Writer: "i) abc" or "i. abc" and Enter make the list i), ii), iii) or i., ii., iii., as in the reference suite.

Offline checks of hst-autocorrect-roman-list-lower-case.patch; the behaviour typed with real key presses is run by
CppunitTest_sw_core_doc (testHstAutoRomanListKeepsLowerCaseLabel and the label kinds)."""
import os
import unittest

from _paths import ROOT
from patch_sections import added, removed, sections

PATCH = "hst-autocorrect-roman-list-lower-case.patch"
ACORRECT = "sw/source/core/edit/acorrect.cxx"
QA = "sw/qa/core/doc/doc.cxx"


def series():
    with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip() and not line.startswith("#")]


class RomanListLowerCaseTest(unittest.TestCase):
    def test_after_the_letter_list_patch(self):
        names = series()
        self.assertEqual(names.count(PATCH), 1)
        self.assertGreater(names.index(PATCH), names.index("hst-autocorrect-letter-list.patch"))

    def test_touches_only_the_replacement_and_its_test(self):
        self.assertEqual(set(sections(PATCH)), {ACORRECT, QA})
        self.assertEqual(removed(PATCH, ACORRECT), "")

    def test_label_kept_only_while_lists_are_made(self):
        code = added(PATCH, ACORRECT)
        # one letter, "x)" or "(x)" from the start of the paragraph, then only the blank just typed
        self.assertIn("nEndPos != nSttPos + 1", code)
        # "x." only at the very start: "so i." inside a sentence is still the word "I" of the table
        self.assertIn("if (rText[nEndPos] != ')' && (rText[nEndPos] != '.' || nSttPos != 0))", code)
        self.assertIn("nSttPos == 1 ? rText[0] != '(' : nSttPos != 0", code)
        # only while lists are made while typing, for a paragraph not in a list yet
        self.assertIn("SvxAutoCorrCfg::Get().IsAutoFormatByInput() && pFlags && pFlags->bSetNumRule", code)
        self.assertIn("!rNode.GetNumRule()", code)
        # checked before the replacement table is searched
        self.assertIn("if (lcl_IsHstOneLetterListLabel(*pTextNd, sFrameText, rSttPos, nEndPos))\n        return bRet;",
                      code)

    def test_cppunit_expects_lower_case(self):
        qa = added(PATCH, QA)
        self.assertIn("CPPUNIT_TEST_FIXTURE(SwCoreDocTest, testHstAutoRomanListKeepsLowerCaseLabel)", qa)
        self.assertIn("CPPUNIT_TEST_FIXTURE(SwCoreDocTest, testHstOneLetterLabelReplacedWhileListsAreNotMade)", qa)
        self.assertIn('{ u"i) abc", u"i)", u"ii)", false },', qa)
        self.assertIn('{ u"(i) abc", u"(i)", u"(ii)", false },', qa)
        self.assertIn('{ u"i. abc", u"i.", u"ii.", false },', qa)
        self.assertIn('CPPUNIT_ASSERT_EQUAL(u"iii."_ustr,', qa)
        self.assertIn('aSentence.indexOf(u"saw I.") >= 0', qa)  # "i." inside a sentence still replaced
        self.assertIn('pDot->GetText().startsWith(u"I. ")', qa)  # unchanged while lists are not made
        self.assertIn("/*bAnyCase=*/true", removed(PATCH, QA))
        self.assertIn('u"So I do"_ustr', qa)  # the table does replace "i" in the test's language


if __name__ == "__main__":
    unittest.main()
