# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""A selected picture in the Writer text line is left the way the key goes (hst-writer-inline-picture-cursor.patch).

Offline checks of the patch text: the check reads the anchor of the selected picture frame itself (SwFEShell::
GetAnchorId() reports drawing objects only, which kept the earlier Enter branch from ever running), runs after the
picture content control and frame key macros, and leaves the frame before the key goes on in the text. The behaviour
is tested by CppunitTest_sw_hst_inline_picture_enter and in the office on Linux (Xvfb)."""
import os
import unittest

from _paths import ROOT
from patch_sections import added, after, removed, sections

PATCH = "hst-writer-inline-picture-cursor.patch"
EDTWIN = "sw/source/uibase/docvw/edtwin.cxx"
TEST = "sw/qa/extras/hst/hstinlinepictureenter.cxx"


class WriterInlinePictureCursor(unittest.TestCase):
    def test_after_the_enter_patch(self):
        with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
            names = [n.strip() for n in handle if n.strip() and not n.startswith("#")]
        self.assertGreater(names.index(PATCH), names.index("hst-writer-inline-picture-enter.patch"))
        self.assertEqual(set(sections(PATCH)), {EDTWIN, TEST})

    def test_picture_anchor_read_from_the_frame(self):
        code = added(PATCH, EDTWIN)
        self.assertNotIn("rSh.GetAnchorId()", code)
        self.assertIn("pFormat->GetAnchor().GetAnchorId() != RndStdIds::FLY_AS_CHAR", code)
        self.assertIn("rSh.GetSelectionType() & SelectionType::Graphic", code)
        # the dead Enter-only branch is gone
        self.assertIn("rSh.GetAnchorId() == RndStdIds::FLY_AS_CHAR", removed(PATCH, EDTWIN))
        self.assertNotIn("NewLineAfterPicture", after(PATCH, EDTWIN))

    def test_leaves_frame_before_the_key_goes_on(self):
        code = after(PATCH, EDTWIN)
        leave = code.split("bool lcl_hstLeaveInlinePicture(")[1].split("return true;")[0]
        order = ["rSh.UnSelectFrame();", "rSh.LeaveSelFrameMode();", "rView.AttrChangedNotify(nullptr);",
                 "rSh.EnterStdMode();", "rSh.SetSelection(SwPaM(aPos));"]
        self.assertEqual(sorted(order, key=leave.index), order)
        # after the frame key macros (their "return ;"), before Ctrl+Shift+A; the key then runs as in text
        hook = code.split("lcl_hstInlinePictureExit(aKeyEvent);")[0].rsplit("\n\n", 1)[0]
        self.assertTrue(hook.rstrip().endswith("return ;\n        }\n    }"))
        hook = code.split("lcl_hstInlinePictureExit(aKeyEvent);")[1]
        self.assertLess(hook.index("pFlyFormat = nullptr;"), hook.index("SelectionType nLclSelectionType;"))
        self.assertIn("pFlyFormat = nullptr; // the key goes on as in text", hook)
        self.assertIn("if (pFlyFormat && !bIsViewReadOnly)", code)

    def test_alt_arrows_and_focused_handle_keep_their_meaning(self):
        code = added(PATCH, EDTWIN)
        self.assertIn("(nModifier & KEY_MOD2) ? HstInlinePictureExit::None", code)
        self.assertIn("GetHdlList().GetFocusHdl()", code)

    def test_click_outside_the_picture_places_the_cursor(self):
        code = after(PATCH, EDTWIN)
        click = code.split("bool lcl_hstClickBesideInlinePicture(")[1].split("return true;")[0]
        self.assertIn("aPicture.Contains(rDocPos))\n        return false;", click)
        self.assertIn("rDocPos.Y() > aPicture.Bottom() || rDocPos.X() > aPicture.Center().X()", click)
        # before the old "select the object under the cursor" branch, which stays for every other case
        self.assertLess(code.index("&& lcl_hstClickBesideInlinePicture(rSh, aDocPos))"),
                        code.index("else if ( ( nSelType & SelectionType::Ole ||"))

    def test_cppunit_covers_the_reported_case(self):
        test = added(PATCH, TEST)
        for name in ("testPictureAloneInParagraph", "testCursorKeysLeavePicture", "testClickBelowWidePicture",
                     "testFloatingPictureKeepsItsKeys"):
            self.assertIn(f"CPPUNIT_TEST_FIXTURE(HstInlinePictureEnterTest, {name})", test)
        self.assertIn('CPPUNIT_ASSERT_MESSAGE("the inserted picture is selected", wrtShell().IsFrameSelected());', test)


if __name__ == "__main__":
    unittest.main()
