# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Draw says "Trang mới" for .uno:InsertPage everywhere; HST Slides keeps "Trang chiếu mới" (its .uno:InsertSlide).

Offline checks of l10n/vi-overrides.jsonl, hst-slides-insert-page-label.patch and the Draw surfaces that show the
command's label (menu Trang, page pane and page tab menus, feature search suggestions, the compact ribbon's quick row).
The labels at run time are checked by CppunitTest_sd_uiimpress (testHstInsertPageLabelPerApp)."""
import json
import os
import unittest

from _paths import ROOT
from patch_sections import added, removed, sections

PATCH = "hst-slides-insert-page-label.patch"
VCL = "vcl/source/helper/commandinfoprovider.cxx"
QA = "sd/qa/unit/uiimpress.cxx"
UI_PO = "officecfg/registry/data/org/openoffice/Office/UI.po"
COMMAND = "DrawImpressCommands.xcu\\n..DrawImpressCommands.UserInterface.Commands..uno:%s\\nLabel\\nvalue.text"


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


def overrides():
    rows = [json.loads(line) for line in read("l10n", "vi-overrides.jsonl").splitlines() if line.strip()]
    return {(row["file"], row["msgctxt"], row["msgid"]): row["msgstr"] for row in rows}


class SlidesInsertPageLabelTest(unittest.TestCase):
    def test_appended_to_series(self):
        names = [n.strip() for n in read("patches", "libreoffice", "series").splitlines()
                 if n.strip() and not n.startswith("#")]
        self.assertEqual(names.count(PATCH), 1)
        self.assertGreater(names.index(PATCH), names.index("hst-draw-new-page-label.patch"))
        self.assertGreater(names.index(PATCH), names.index("hst-ui-coat-icons.patch"))  # last to touch the file

    def test_shared_label_is_draws_and_slides_label_is_insert_slide(self):
        table = overrides()
        self.assertEqual(table[(UI_PO, COMMAND % "InsertPage", "New Page")], "Trang mới")
        self.assertEqual(table[(UI_PO, COMMAND % "InsertSlide", "~New Slide")], "~Trang chiếu mới")

    def test_only_slides_takes_the_insert_slide_label(self):
        self.assertEqual(set(sections(PATCH)), {VCL, QA})
        self.assertEqual(removed(PATCH, VCL), "")
        code = added(PATCH, VCL)
        self.assertIn('if (rsCommandName == ".uno:InsertPage" && rsModuleName == '
                      '"com.sun.star.presentation.PresentationDocument")', code)
        self.assertIn('GetCommandProperties(u".uno:InsertSlide"_ustr, rsModuleName)', code)
        self.assertIn("MnemonicGenerator::EraseAllMnemonicChars(sLabel)", code)
        # only the labels: the command (no TargetURL alias) and so its shortcut Ctrl+M stay .uno:InsertPage's
        self.assertIn('if (rProp.Name == "Name" || rProp.Name == "Label")', code)
        self.assertNotIn("TargetURL", code)

    def test_cppunit_checks_both_apps(self):
        qa = added(PATCH, QA)
        self.assertIn("CPPUNIT_TEST_FIXTURE(SdUiImpressTest, testHstInsertPageLabelPerApp)", qa)
        self.assertIn('bImpress ? u"New Slide"_ustr : u"New Page"_ustr', qa)

    def test_draw_surfaces_use_the_command(self):
        # HST Draw's feature search suggestion and quick row show the label of .uno:InsertPage
        ext = read("extensions", "hst-vietnamese-tools", "FeatureSearch.xcu")
        self.assertIn("<it>.uno:InsertPage</it>", ext.split('<node oor:name="draw" oor:op="replace">', 1)[1])
        quick = json.loads(read("data", "ribbon", "quick-rows.json"))
        rows = quick["rows"] if isinstance(quick, dict) and "rows" in quick else quick
        self.assertIn(".uno:InsertPage", json.dumps(rows))


if __name__ == "__main__":
    unittest.main()
