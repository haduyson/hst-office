#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Sheets on Windows (INSTALLED HST Office): the status bar's view buttons, Bố trí trang ▸ Vùng in, the print area
in Xem ngắt trang, the Developer tab (hidden by default, shown by its switch) with its Chèn ▾ form controls, and
Xem ▸ Macro. Real clicks (SendInput) on the office window only; a screenshot of every step.

Usage: "<install>\\program\\python.exe" tests/runtime/check-windows-sheets-developer-views.py --install DIR --out DIR
           [--port 2141] [--scale 100|125] [--customized-statusbar]

--scale sets the display's real scale for the run and puts the previous one back at the end. The view state is read
over UNO from the dispatch states of .uno:PagebreakMode and .uno:PrintPreview, the tabs from the accessibility tree
(windows_sheets_views_support.py). Exit 1 on a FAIL.
"""
import argparse
import os
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "r1auto")]
import uno_main_thread_load  # noqa: E402
import windows_gui as wg  # noqa: E402
import windows_sheets_views_support as sv  # noqa: E402

DEVELOPER = "Nhà phát triển"
NORMAL, PAGE_LAYOUT, PAGE_BREAK = 0, 1, 2


class Run:
    def __init__(self, args):
        self.args, self.step = args, 0
        self.out = os.path.abspath(args.out)
        self.check = wg.Results(self.out, "sheets-developer-views-%s" % (args.scale or "as-is"))
        self.office = wg.WinOffice(os.path.abspath(args.install), os.path.join(self.out, "profile"), args.port,
                                   os.path.join(self.out, "logs"), nodefault=True)
        self.doc = self.ui = self.hwnd = None
        self.from_end = 2 if args.customized_statusbar else 3  # the buttons are left of the slider (and zoom)

    def shot(self, name):
        self.step += 1
        return wg.screenshot(os.path.join(self.out, "%02d-%s.png" % (self.step, name)), cursor=True)

    def frame(self):
        return self.doc.getCurrentController().getFrame()

    def root(self):
        return sv.accessible_root(self.frame())

    def view(self):
        return sv.view_of(self.office, self.frame())

    def escape(self):
        wg.key_press(wg.VK["escape"], target=self.hwnd)
        time.sleep(1)

    def click_view(self, button):
        x, y, width = sv.view_item(self.root(), self.from_end)
        wg.foreground(self.hwnd)  # the screenshot's console may have taken the foreground
        wg.click(x + (button - 1) * width // 3, y)  # three equal buttons centred in the item
        time.sleep(3)

    def open_tab(self, name):
        return sv.click_named(self.root(), name, "PAGE_TAB") is not None

    def start(self):
        if self.args.customized_statusbar:
            sv.seed_custom_statusbar(self.office.profile)
        self.office.start(fresh=not self.args.customized_statusbar)
        self.ui = self.office.service("com.sun.star.ui.test.UITest")
        wg.dismiss_startup(self.office, os.path.join(self.out, "startup-dialog.png"))
        self.doc = uno_main_thread_load.load(self.office.desktop, "private:factory/scalc", "_default")
        wg.dismiss_startup(self.office, os.path.join(self.out, "welcome-dialog.png"), timeout=12, settle=3)
        self.hwnd = wg.find_window(lambda title: "HST Sheets" in title, timeout=60)[0]
        wg.user32.ShowWindow(self.hwnd, 3)  # maximised, as a user works
        wg.foreground(self.hwnd)
        # 120 rows of numbers: page break preview has pages to show
        self.doc.getSheets().getByIndex(0).getCellRangeByName("A1:H120").setDataArray(
            tuple(tuple(float(row * 8 + col) for col in range(8)) for row in range(120)))
        time.sleep(3)

    def status_bar(self):
        tabs = sv.tabs(self.root())
        self.check("Developer tab hidden by default", DEVELOPER not in tabs and "Xem" in tabs, tabs)
        self.shot("default-ribbon-statusbar")
        self.check("status bar has the view buttons item", sv.view_item(self.root(), self.from_end) is not None,
                   sv.view_item(self.root(), self.from_end))
        self.check("starts in the normal view", self.view() == "normal", self.view())
        self.click_view(PAGE_BREAK)
        self.check("status bar: Xem ngắt trang", self.view() == "page-break", self.view())
        self.shot("status-page-break")
        left, top, right, bottom = wg.window_rect(self.hwnd)
        sv.right_click(left + (right - left) // 3, top + (bottom - top) // 2)
        self.shot("page-break-context-menu-print-area")
        self.escape()
        self.click_view(PAGE_LAYOUT)
        self.check("status bar: Bố trí trang opens the print preview", self.view() == "preview", self.view())
        self.shot("status-page-layout-preview")
        self.click_view(PAGE_BREAK)  # from the preview: it closes, then the page break preview
        time.sleep(2)
        self.check("status bar: Xem ngắt trang from the preview", self.view() == "page-break", self.view())
        self.click_view(PAGE_LAYOUT)
        self.click_view(NORMAL)
        time.sleep(2)
        self.check("status bar: Thường from the preview", self.view() == "normal", self.view())
        self.shot("status-normal")

    def ribbon(self):
        self.check("tab Bố trí trang", self.open_tab("Bố trí trang"), sv.tabs(self.root()))
        self.check("Bố trí trang ▸ Vùng in", sv.click_named(self.root(), "Vùng in") is not None,
                   sv.buttons(self.root()))
        self.shot("layout-print-area-menu")
        self.escape()
        self.open_tab("Xem")
        self.check("Xem ▸ Macro", sv.click_named(self.root(), "Macro") is not None,
                   sv.buttons(self.root()))
        self.shot("view-macro-menu")
        self.escape()
        # the switch of Tùy chọn ▸ HST Office ▸ Ribbon, through the core's service
        switch = self.office.service("vn.hasontech.hst.SheetsDeveloperTab")
        self.check("switch service, off by default",
                   switch is not None and switch.execute(sv.named_values(Action="get")) is False, switch)
        switch.execute(sv.named_values(Action="set", Enabled=True))
        time.sleep(6)  # the Sheets ribbons are rebuilt
        tabs = sv.tabs(self.root())
        self.check("Developer tab after Xem", DEVELOPER in tabs and tabs.index(DEVELOPER) == tabs.index("Xem") + 1,
                   tabs)
        self.open_tab(DEVELOPER)
        self.shot("developer-tab")
        buttons = sv.buttons(self.root())
        self.check("Nhà phát triển ▸ Mã has Ghi macro (recorder on by default)", "Ghi macro" in buttons, buttons)
        self.check("Nhà phát triển ▸ Chèn", sv.click_named(self.root(), "Chèn") is not None, buttons)
        self.shot("developer-insert-form-controls")
        self.escape()
        switch.execute(sv.named_values(Action="set", Enabled=False))
        time.sleep(6)
        self.check("Developer tab hidden again", DEVELOPER not in sv.tabs(self.root()), sv.tabs(self.root()))

    def quit(self):
        try:
            if self.doc is not None:
                self.doc.setModified(False)
            if self.ui is not None:
                self.ui.executeCommand(".uno:Quit")  # main thread
            self.office.proc.wait(60)
        except Exception:  # noqa: BLE001 - the bridge goes away while the office quits
            pass
        self.office.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--install", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--port", type=int, default=2141)
    parser.add_argument("--scale", choices=("100", "125"))
    parser.add_argument("--customized-statusbar", action="store_true",
                        help="start from a profile whose Sheets status bar was customized before the view buttons")
    parser.add_argument("--scaled", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.scale and not args.scaled:
        # a process keeps the scale it started with (its coordinates are virtualised after a change), so the check
        # runs in a new process once the display has its scale
        import subprocess
        import scaling
        previous = scaling.windows_scale()
        scaling.configure(int(args.scale))
        try:
            python = os.path.join(os.path.abspath(args.install), "program", "python.exe")  # the office's launcher
            return subprocess.call([python, os.path.abspath(__file__)] + sys.argv[1:] + ["--scaled"])
        finally:
            scaling.configure(previous)
    wg.user32.SetProcessDPIAware()  # screen pixels, as the office's accessible coordinates are
    run = Run(args)
    try:
        run.start()
        run.status_bar()
        run.ribbon()
    except Exception:  # noqa: BLE001
        import traceback
        run.check("harness", False, traceback.format_exc())
    finally:
        run.quit()
    if args.customized_statusbar:
        commands = sv.custom_statusbar_commands(run.office.profile)
        run.check("customized status bar: buttons added once, left of the slider, the rest kept",
                  commands == [".uno:StatusDocPos", ".uno:Zoom", ".uno:PagebreakMode", ".uno:ZoomSlider"], commands)
    return run.check.exit_code()


if __name__ == "__main__":
    sys.exit(main())
