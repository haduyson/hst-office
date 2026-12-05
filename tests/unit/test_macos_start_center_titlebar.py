# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""On macOS the Start Center's top row is the window's title bar (hst-macos-start-center-titlebar.patch).

The runtime check is the macOS Start Center probe (macos-start-center-probe.yml, checks=titlebar) on a build of the
series; these tests keep the patch, its place in the series and its invariants: the content covers a transparent
title bar with the traffic lights kept, the style mask never changes in native full screen or its transitions
(and nothing disables screen updates), window states and full screen restore rectangles stay in system title bar
terms, the caption drags the window and a double-click follows the user's title bar setting, and the Start Center
asks for the row only at the top of its frame and draws no caption buttons on macOS."""
import os
import re
import unittest

from _paths import ROOT
from patch_sections import added, after, sections

NAME = "hst-macos-start-center-titlebar.patch"
FRAME = "vcl/osx/salframe.cxx"
HEADER = "vcl/inc/osx/salframe.h"
VIEW = "vcl/osx/salframeview.mm"
WINDOW = "sfx2/source/startcenter/hststartcenterwindow.cxx"
LAYOUT = "sfx2/source/startcenter/hststartcenterlayout.hxx"
PAINT = "sfx2/source/startcenter/hststartcentercanvaspaint.cxx"


def series():
    with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
        return [line.split()[0] for line in handle.read().splitlines() if line.strip() and not line.startswith("#")]


def function(text, signature):
    """Body of one function in the after-text of a hunk (up to the next function at column 0)."""
    start = re.search(re.escape(signature) + r"\n\{", text).start()
    end = re.search(r"\n}\n", text[start:])
    return text[start:start + end.end()]


class StartCenterTitleBarMac(unittest.TestCase):
    def test_patch_follows_the_title_bar_and_tab_patches(self):
        names = series()
        self.assertIn(NAME, names)
        for earlier in ("hst-start-center-chrome.patch", "hst-macos-tab-windows.patch",
                        "hst-macos-tab-full-screen-spaces.patch"):
            self.assertLess(names.index(earlier), names.index(NAME))

    def test_windows_code_does_not_change(self):
        self.assertFalse([path for path in sections(NAME) if path.startswith("vcl/win/")])

    def test_full_size_content_with_traffic_lights(self):
        apply = function(after(NAME, FRAME), "void AquaSalFrame::hstApplyOwnTitleBar()")
        self.assertIn("nMask |= NSWindowStyleMaskFullSizeContentView;", apply)
        self.assertIn("nMask &= ~NSWindowStyleMaskFullSizeContentView;", apply)
        self.assertIn("[mpNSWindow setTitlebarAppearsTransparent: bOn ? YES : NO];", apply)
        self.assertIn("[mpNSWindow setTitleVisibility: bOn ? NSWindowTitleHidden : NSWindowTitleVisible];", apply)
        # the traffic lights are the system's: never hidden or moved
        code = added(NAME, FRAME) + added(NAME, VIEW)
        for api in ("standardWindowButton", "setHidden", "NSWindowStyleMaskBorderless", "removeFromSuperview"):
            self.assertNotIn(api, code)
        # vcl relays out with the new content size
        self.assertIn("UpdateFrameGeometry();", apply)
        self.assertIn("CallCallback( SalEvent::Resize, nullptr );", apply)

    def test_style_mask_never_changes_in_full_screen(self):
        apply = function(after(NAME, FRAME), "void AquaSalFrame::hstApplyOwnTitleBar()")
        guard = apply[:apply.index("const bool bOn")]
        self.assertIn("mbNativeFullScreen", guard)
        self.assertIn("NSWindowStyleMaskFullScreen", guard)
        self.assertRegex(guard, r"\)\s*return;")
        # the row asked for meanwhile follows once the window left full screen (or failed to enter)
        view = added(NAME, VIEW)
        self.assertEqual(view.count("mpFrame->hstApplyOwnTitleBar();"), 2)
        for code in (added(NAME, FRAME), view):
            self.assertNotIn("DisableScreenUpdates", code)
            self.assertNotIn("EnableScreenUpdates", code)
            self.assertNotIn("toggleFullScreen", code)

    def test_only_resizable_titled_top_level_windows(self):
        own = function(after(NAME, FRAME), "bool AquaSalFrame::HstSetOwnTitleBar( bool bOn )")
        self.assertIn("OSX_SALDATA_RUNINMAIN_UNION( HstSetOwnTitleBar( bOn ), boolean )", own)
        for condition in ("mpParent", "mbPresentation", "NSWindowStyleMaskTitled", "NSWindowStyleMaskResizable"):
            self.assertIn(condition, own)
        self.assertIn("virtual bool                HstSetOwnTitleBar( bool bOn ) override;", added(NAME, HEADER))

    def test_window_states_keep_system_title_bar_terms(self):
        text = after(NAME, FRAME)
        for name in ("hstContentRectForFrameRect( NSRect aFrameRect ) const",
                     "hstFrameRectForContentRect( NSRect aContentRect ) const"):
            body = function(text, "NSRect AquaSalFrame::" + name)
            self.assertIn("~(NSWindowStyleMaskFullScreen | NSWindowStyleMaskFullSizeContentView)", body)
        # GetWindowState and SetWindowState: no instance conversion of the state rectangle is left
        code = added(NAME, FRAME)
        self.assertEqual(code.count("aStateRect = hstContentRectForFrameRect( aStateRect );"), 2)
        self.assertEqual(code.count("aStateRect = hstFrameRectForContentRect( aStateRect );"), 1)
        self.assertNotIn("[mpNSWindow contentRectForFrameRect: aStateRect]", text)
        self.assertNotIn("[mpNSWindow frameRectForContentRect: aStateRect]", text)
        # full screen restore rectangles, native and LibreOffice's
        self.assertIn("mpFrame->hstContentRectForFrameRect( aFrame );", added(NAME, VIEW))
        self.assertEqual(added(NAME, VIEW).count("~(NSWindowStyleMaskFullScreen | NSWindowStyleMaskFullSizeContentView)"), 1)
        self.assertEqual(added(NAME, FRAME).count("styleMask] & ~(NSWindowStyleMaskFullScreen | NSWindowStyleMaskFullSizeContentView)"), 2)

    def test_caption_drags_and_double_click_follows_the_setting(self):
        view = after(NAME, VIEW)
        down = function(view, "-(BOOL)hstTitleBarMouseDown: (NSEvent*)pEvent")
        self.assertIn("!= hst::titlebar::Caption", down)
        self.assertIn("[pWindow performWindowDragWithEvent: pEvent];", down)
        self.assertIn('@"AppleActionOnDoubleClick"', down)
        self.assertIn("[pWindow performMiniaturize: nil];", down)
        self.assertIn("[pWindow performZoom: nil];", down)
        for passed in ("NSWindowStyleMaskFullScreen", "NSEventModifierFlagControl", "GetCaptureFrame()"):
            self.assertIn(passed, down)
        # the AppKit calls run without the solar mutex (the drag runs its own loop)
        self.assertLess(down.index("SolarMutexGuard"), down.index("    }\n    if( [pEvent clickCount] == 1 )"))
        self.assertRegex(view, r"-\(void\)mouseDown: \(NSEvent\*\)pEvent\n\{\n    if\( \[self hstTitleBarMouseDown: pEvent\] \)\n"
                               r"        return;")
        self.assertIn("-(BOOL)mouseDownCanMoveWindow", view)
        self.assertIn("#include <vcl/hst/titlebar.hxx>", added(NAME, VIEW))

    def test_start_center_asks_on_macos_at_the_top_of_its_frame(self):
        text = after(NAME, WINDOW)
        update = text[text.index("void HstStartCenterWindow::UpdateOwnTitleBar()"):]
        self.assertIn("#if defined _WIN32 || defined MACOSX", update)
        self.assertRegex(update, r"#ifdef MACOSX\n[^#]*GetOutDev\(\)->GetOutOffYPixel\(\) == 0;\n#endif")
        self.assertIn("GetHighContrastMode()", update)
        # turning the row off relays out once (the frame's resize must not switch again)
        off = update[update.index("if (!bWanted)"):update.index("return;\n    }")]
        self.assertIn("mbUpdatingTitleBar = true;", off)
        self.assertIn("mbUpdatingTitleBar = false;", off)

    def test_no_caption_buttons_on_macos(self):
        self.assertRegex(after(NAME, LAYOUT), r"#ifdef MACOSX\nconstexpr double TITLE_BAR_HEIGHT = 28;\n"
                                              r"constexpr double CAPTION_BUTTON_WIDTH = 0;\n#else\n"
                                              r"constexpr double TITLE_BAR_HEIGHT = 32;\n"
                                              r"constexpr double CAPTION_BUTTON_WIDTH = 46;\n#endif")
        self.assertIn("if (!maLayout.aCaptionButtons[i].IsEmpty())", added(NAME, PAINT))

    def test_window_state_resizes_vcl_to_the_real_client(self):
        code = added(NAME, "vcl/source/window/syswin.cxx")
        self.assertRegex(code, r"#ifdef MACOSX\n[^#]*m_nHstTitleBarHeight > 0\)[^#]*GetGeometry\(\);\s*"
                               r"ImplHandleResize\(pWindow, aGeometry.width\(\), aGeometry.height\(\)\);[^#]*#endif")
        # a position or size set in full screen keeps the restore rectangle in system title bar terms
        self.assertIn("NSRect aRestoreRect = hstContentRectForFrameRect( aFrameRect );", added(NAME, FRAME))

    def test_dispose_gives_the_row_back_under_the_guard(self):
        text = after(NAME, WINDOW)
        dispose = text[text.index("    if (mbOwnTitleBar)\n    {"):]
        self.assertRegex(dispose, r"mbUpdatingTitleBar = true;\n\s*::hst::titlebar::SetOwnTitleBar\(\*this, nullptr\);")


if __name__ == "__main__":
    unittest.main()
