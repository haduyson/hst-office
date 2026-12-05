# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""macOS document tabs never form a native NSWindow tab group; in native full screen every tab has a Space of its own
(hst-macos-tab-full-screen-spaces.patch).

The runtime check is the macOS tab probe (macos-tab-probe.yml, layouts fullscreen) on a build of the series; these
tests keep the patch, its place in the series and its invariants: no native tab API, no tabbingIdentifier, a tab
that owns a full screen Space is closed (never ordered out) and only once the shown tab entered its own Space, and
the shown state comes from vcl (mbShown), never from -[NSWindow isVisible]."""
import os
import re
import unittest

from _paths import ROOT
from patch_sections import added, after, removed, sections

NAME = "hst-macos-tab-full-screen-spaces.patch"
FRAME = "vcl/osx/salframe.cxx"
HEADER = "vcl/inc/osx/salframe.h"
VIEW = "vcl/osx/salframeview.mm"


def series():
    with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
        return [line.split()[0] for line in handle.read().splitlines() if line.strip() and not line.startswith("#")]


def function(text, signature):
    """Body of one function in the after-text of a hunk (up to the next function at column 0)."""
    start = re.search(re.escape(signature) + r"\n\{", text).start()  # the definition, not a declaration
    end = re.search(r"\n}\n", text[start:])
    return text[start:start + end.end()]


class TabFullScreenSpaces(unittest.TestCase):
    def test_patch_follows_the_tab_window_patches(self):
        names = series()
        self.assertIn(NAME, names)
        for earlier in ("hst-macos-tab-windows.patch", "hst-module-window-groups.patch"):
            self.assertLess(names.index(earlier), names.index(NAME))

    def test_only_macos_files_change(self):
        self.assertEqual(set(sections(NAME)), {FRAME, HEADER, VIEW})

    def test_no_native_tab_group(self):
        code = added(NAME, FRAME)
        for api in ("addTabbedWindow", "setTabbingIdentifier", "removeWindow", "tabGroup", "toggleTabBar"):
            self.assertNotIn(api, code)
        gone = removed(NAME, FRAME)
        for api in ("addTabbedWindow", "setTabbingIdentifier", "joinNativeFullScreenTabs"):
            self.assertIn(api, gone)
        self.assertIn("joinNativeFullScreenTabs", removed(NAME, HEADER))
        self.assertNotIn("joinNativeFullScreenTabs", added(NAME, HEADER))

    def test_tabs_disallow_native_tabbing(self):
        member = added(NAME, FRAME)
        self.assertRegex(member, r"setTabbingMode: bMember \? NSWindowTabbingModeDisallowed\s*: NSWindowTabbingModeAutomatic")

    def test_isvisible_is_not_the_shown_state(self):
        self.assertNotIn("isVisible", added(NAME, FRAME))
        self.assertIn("isVisible", removed(NAME, FRAME))

    def test_hide_never_orders_out_a_space_owner(self):
        text = after(NAME, FRAME)
        hide = text[text.index("// HST Office: hiding a document tab."):text.index("// Related: tdf#165448")]
        self.assertRegex(hide, r"bOwnsSpace = \(\[mpNSWindow styleMask\] & NSWindowStyleMaskFullScreen\)\s*\|\| mbTabFullScreenEntering")
        self.assertRegex(hide, r"if\( bTabHide && !bOwnsSpace \)\s*\[mpNSWindow orderOut: NSApp\];")
        self.assertEqual(hide.count("orderOut"), 1)
        # a Space owner waits while a tab enters full screen, else it is closed (tdf#161623)
        self.assertRegex(hide, r"mbTabFullScreenEntering \|\| lcl_tabFullScreenTransitionRunning\(\) \) \)\s*\{[^}]*"
                               r"mbTabCloseDeferred = true;\s*\[mpNSWindow setIgnoresMouseEvents: YES\];")
        self.assertIn("[mpNSWindow close];", hide)

    def test_deferred_tabs_close_only_after_the_transition(self):
        text = after(NAME, FRAME)
        flush = function(text, "void lcl_closeDeferredTabs()")
        self.assertRegex(flush, r"if \(lcl_tabFullScreenTransitionRunning\(\)\)\s*return;")
        self.assertIn("[pFrame->mpNSWindow close];", flush)
        self.assertNotIn("orderOut", flush)
        view = added(NAME, VIEW)
        self.assertIn("-(void)windowDidEnterFullScreen: (NSNotification*)pNotification", view)
        self.assertEqual(view.count("mpFrame->tabFullScreenTransitionEnded();"), 3)

    def test_shown_tab_enters_full_screen_after_the_switch(self):
        text = after(NAME, FRAME)
        enter = function(text, "void lcl_enterTabFullScreen(AquaSalFrame* pFrame, int nTry)")
        self.assertIn("[pWindow toggleFullScreen: nil];", enter)
        self.assertIn("lcl_tabSheetOrModalRunning()", enter)
        self.assertIn("NSWindowCollectionBehaviorFullScreenPrimary", enter)
        self.assertIn("dispatch_after", enter)  # a refused transition never keeps hidden tabs
        show = text[text.index("// HST Office: a tab shown again before its full screen Space was given up"):]
        self.assertRegex(show, r"makeKeyAndOrderFront: NSApp\];\s*\n\s*// HST Office: a tab shown while the tab it "
                               r"replaces is in native full screen")
        self.assertIn("tabWindowInNativeFullScreen() )\n            requestTabFullScreen();", show)

    def test_one_transition_at_a_time_and_no_stale_timeout(self):
        enter = function(after(NAME, FRAME), "void lcl_enterTabFullScreen(AquaSalFrame* pFrame, int nTry)")
        self.assertIn("lcl_otherTabEnteringFullScreen(pFrame)", enter)
        self.assertIn("pFrame->mnTabFullScreenSerial == nSerial", enter)
        flush = function(after(NAME, FRAME), "void lcl_closeDeferredTabs()")
        self.assertIn("s_aDeferredCloseFrames", flush)
        self.assertIn("lcl_frontShownTab(aGroups);", flush)

    def test_closing_tab_hands_over_full_screen(self):
        text = after(NAME, FRAME)
        member = added(NAME, FRAME)
        self.assertRegex(member, r"if\( mbShown && !mbHeadlessMode && lcl_ownsFullScreenSpace\( this \) \)\s*\{\s*"
                                 r"s_pFullScreenHandover = this;")
        check = function(text, "bool AquaSalFrame::tabWindowInNativeFullScreen() const")
        self.assertIn("pOther->mbShown", check)
        self.assertIn("s_nFullScreenHandoverGroup == mnTabGroupId", check)

    def test_members_are_initialised_in_declaration_order(self):
        declared = re.findall(r"^\s*bool\s+(mbTabFullScreen\w+|mbTabCloseDeferred);", added(NAME, HEADER), re.M)
        initialised = re.findall(r"^\s*(mbTabFullScreen\w+|mbTabCloseDeferred)\( false \),", added(NAME, FRAME), re.M)
        self.assertEqual(declared, ["mbTabFullScreenRequest", "mbTabFullScreenEntering", "mbTabCloseDeferred"])
        self.assertRegex(added(NAME, HEADER), r"mbTabCloseDeferred;\n\s*sal_uInt64\s+mnTabFullScreenSerial;")
        self.assertRegex(added(NAME, FRAME), r"mbTabCloseDeferred\( false \),\n\s*mnTabFullScreenSerial\( 0 \),")
        self.assertEqual(initialised, declared)


if __name__ == "__main__":
    unittest.main()
