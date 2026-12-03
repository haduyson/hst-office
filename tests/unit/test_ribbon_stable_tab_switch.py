# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""hst-ribbon-stable-tab-switch.patch: a document tab switch keeps the ribbon tab and shows the new document first.

Offline checks of the patch (where the ribbon is carried, the order of present and activation, the files it may
touch) and of the frame judgement the runtime checks share (tests/runtime/ribbon_stable_tab_switch_common.py)."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
PATCHES = ROOT / "patches/libreoffice"
PATCH = PATCHES / "hst-ribbon-stable-tab-switch.patch"
CXX = "framework/source/services/documenttabgroup.cxx"
sys.path.insert(0, str(ROOT / "tests/runtime"))
import ribbon_stable_tab_switch_common as common  # noqa: E402


def files():
    return re.findall(r"^\+\+\+ b/(\S+)", PATCH.read_text(encoding="utf-8"), re.M)


def added(path):
    """The added lines of `path` in the patch, in order."""
    out, inside = [], False
    for line in PATCH.read_text(encoding="utf-8").split("\n---\n", 1)[1].splitlines():
        if line.startswith("+++ b/"):
            inside = line[6:] == path
        elif inside and line.startswith("+"):
            out.append(line[1:])
    return out


class Patch(unittest.TestCase):
    def test_after_the_tab_patches(self):
        series = [s for s in (PATCHES / "series").read_text(encoding="utf-8").split() if not s.startswith("#")]
        self.assertIn(PATCH.name, series)
        for earlier in ("hst-document-tabs.patch", "hst-document-tab-switch-present-first.patch",
                        "hst-document-tab-geometry-in-place.patch", "hst-ribbon-tabs.patch"):
            self.assertLess(series.index(earlier), series.index(PATCH.name), earlier)

    def test_switch_logic_only(self):
        # the ribbon's tabs and groups, the status bar and the Start Center belong to other work
        for path in files():
            self.assertFalse(path.endswith(".ui") or "statusbar" in path or "startcenter" in path.lower()
                             or path.endswith("SfxNotebookBar.cxx"), path)

    def test_ribbon_carried_before_every_show_of_another_tab(self):
        text = "\n".join(added(CXX))
        self.assertIn("carryRibbon(*pGroup, pPrevious, pTarget);", text)  # switch
        self.assertIn("carryRibbon(*pGroup, nullptr, &rNext);", text)  # neighbour of a closed tab
        self.assertIn("carryRibbon(rTarget, pTarget, &aMoved);", text)  # tab dropped on another window
        self.assertIn("rTarget.aRibbonPages = pSource->aRibbonPages;", text)  # detached window
        self.assertIn("carryRibbon(*pSource, pShown, nullptr);", text)  # ... with the tab its window shows now
        self.assertIn("carryRibbon(rTarget, nullptr, &aMoved);", text)

    def test_new_tab_from_plus_takes_the_ribbon_tab(self):
        text = "\n".join(added(CXX))
        # "+" remembers what its window shows; the next tab shown there takes it once its ribbon exists
        self.assertLess(text.index("carryRibbon(*pGroup, activeMember(*pGroup), nullptr);"),
                        text.index("m_nNewTabGroup = pGroup->nId;"))
        self.assertEqual(text.count("if (m_nNewTabGroup == pGroup->nId)"), 2)
        self.assertIn("m_nNewTabGroup = 0; // a", text)  # a switch ends a "+" whose document never came
        # the ribbon of the new document is built twice (while loading, then for the loaded document, on its first
        # tab): the remembered tab is shown again for a while after the first ribbon exists
        watch = text[text.index("IMPL_LINK_NOARG(DocumentTabGroup, NewTabRibbonHdl"):]
        self.assertIn("m_bNewTabRibbonBuilt = true;", watch)
        self.assertIn("if (aShown != aPage)", watch)
        self.assertIn("m_aNewTabRibbonTimer.Start();", watch)

    def test_activation_after_the_picture_on_linux(self):
        text = "\n".join(added(CXX))
        # gtk: the frame is activated once the shown tab is painted; macOS keeps its synchronous focus(xFrame)
        self.assertRegex(text, r"#ifdef MACOSX\n#else(.|\n)*focusSoon\(xFrame\);\n#endif\n#endif")
        self.assertIn("m_aFocusIdle.SetPriority(TaskPriority::POST_PAINT);", text)
        self.assertIn("lcl_get(pGroup->xActive) == xFrame", text)  # a later switch wins
        # an animation that keeps repainting must not hold the activation back: a timer catches it within 100 ms
        self.assertIn("m_aFocusTimer.SetTimeout(100);", text)
        self.assertIn("m_aFocusTimer.SetInvokeHandler(LINK(this, DocumentTabGroup, FocusIdleHdl));", text)

    def test_windows_activates_cloaked_then_presents(self):
        text = "\n".join(added(CXX))
        windows = text[text.index("#ifdef _WIN32"):text.index("#else", text.index("#ifdef _WIN32"))]
        # the sidebar comes with the activation: activate while cloaked, present after the layout it sets off
        self.assertLess(windows.index("focus(xFrame);"), windows.index("m_aPresentIdle.Start();"))
        self.assertIn("m_aPresentIdle.SetPriority(TaskPriority::POST_PAINT);", text)
        handler = text[text.index("IMPL_LINK_NOARG(DocumentTabGroup, PresentIdleHdl"):]
        self.assertLess(handler.index("lcl_paintNow(pCloaked);"), handler.index("lcl_cloak(pCloaked, false);"))

    def test_page_shown_without_select_handlers(self):
        text = "\n".join(added("vcl/source/control/tabctrl.cxx"))
        self.assertIn("SetCurPageId(nPageId);", text)
        self.assertNotIn("SelectTabPage(nPageId)", text)
        self.assertIn("!pItem->m_bVisible || !pItem->m_bEnabled", text)


class Judgement(unittest.TestCase):
    """common.analyse on synthetic samples: one view of two 1-byte-wide 'patches' per grab."""

    class Patches:
        count, size = 2, 1

        @staticmethod
        def patch(grab, n):
            return grab[n * 4:(n + 1) * 4]

    def views(self):
        return (self.Patches, range(2), 0), (self.Patches, range(2), 1)

    @staticmethod
    def grab(ribbon, document):
        def px(v):
            return bytes((v, v, v, 255)) * 2
        return [px(ribbon), px(document)]

    def test_clean_switch(self):
        frames = [(0.0, self.grab(10, 50)), (1.02, self.grab(10, 50)), (1.03, self.grab(10, 200)),
                  (1.5, self.grab(10, 200))]
        row = common.analyse(frames, *self.views(), 1.0, 2.0)
        self.assertEqual(30, row["first_change_ms"])
        self.assertEqual(30, row["settled_ms"])
        self.assertEqual(0, row["document_odd_frames"])
        self.assertEqual(0, row["ribbon_odd_frames"])
        self.assertEqual(0, row["ribbon_patches_changed"])
        self.assertEqual([], [c for c in common.timing_checks(row, 50) if not c[1]])

    def test_blank_frame_and_slow_switch(self):
        frames = [(0.0, self.grab(10, 50)), (1.1, self.grab(255, 255)), (1.3, self.grab(10, 200)),
                  (1.5, self.grab(10, 200))]
        row = common.analyse(frames, *self.views(), 1.0, 2.0)
        self.assertEqual(1, row["document_odd_frames"])
        self.assertEqual(1, row["ribbon_odd_frames"])
        self.assertEqual(300, row["settled_ms"])
        self.assertEqual({"no intermediate picture", "new document shown within 50 ms"},
                         {c[0] for c in common.timing_checks(row, 50) if not c[1]})

    def test_ribbon_tab_must_be_kept(self):
        checks = common.same_module_checks("A", "B", ["Trang đầu"], None, common.INSERT, {})
        self.assertFalse(dict((c[0], c[1]) for c in checks)["selected ribbon tab Chèn kept"])
        checks = common.same_module_checks("A", "B", ["Trang đầu"], False, common.HOME, {"B": False},
                                           {"sfx2::SfxNotebookBar::StateMethod": 4}, ("SystemWindow::SetNotebookBar",))
        self.assertTrue(all(c[1] for c in checks))


if __name__ == "__main__":
    unittest.main()
