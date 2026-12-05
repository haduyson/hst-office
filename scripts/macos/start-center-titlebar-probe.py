# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""macOS Start Center title bar probe (bundled Python, UNO over a pipe):
  start-center-titlebar-probe.py <pid> <out-dir> <pipe> <profile>

With the Start Center on screen: its own title row (full size content, transparent title bar, no title, the vcl
client area as large as the window), light and dark screenshots, dragging the row (cliclick), double-clicking it
twice (zoom and back, or as AppleActionOnDoubleClick says), native full screen in and out (AXFullScreen: the window
comes back at the same place and size with the row), a document opened from the Start Center (the system title bar
comes back, the window keeps its frame), a new Start Center window (closing the last document on macOS leaves no window), and a document opened from a full
screen Start Center (the system title bar is back once full screen ends). RESULT lines go to the summary; state
dumps (NSWindow and office frames, in-process) and screenshots to <out-dir>. Evidence only: a failed check is a
RESULT line, never an exception."""
import importlib.util
import os
import subprocess
import sys
import time

_SPEC = importlib.util.spec_from_file_location(
    "titlebarprobe", os.path.join(os.path.dirname(os.path.abspath(__file__)), "start-center-titlebar-probe-lib.py"))
P = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(P)
P.setup(*sys.argv[1:5])


def main():
    office = P.Office()
    P.front()
    data = office.state("start")
    _window, frame = P.front_window(data)
    if not frame or frame["controller"] != P.START_CENTER:
        P.result("start", False, "the front frame is not the Start Center")
    ok, detail = P.own_row(data)
    P.result("start center own title row", ok, detail)

    # a normal window away from the screen edges
    desktop = office.ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", office.ctx)
    frames = desktop.getFrames()
    for i in range(frames.getCount()):
        f = frames.getByIndex(i)
        if f.getContainerWindow().isVisible():
            f.getContainerWindow().IsMaximized = False
            time.sleep(1)
            f.getContainerWindow().setPosSize(120, 120, 1000, 640, 15)  # PosSize.POSSIZE
    time.sleep(3)
    P.front()
    P.shot("01-light")
    before = P.ax_frame()
    P.log("window", before)
    ok, detail = P.own_row(office.state("light"))
    P.result("light: own title row in a normal window", ok, detail)

    if before:
        x, y = P.row_point(before)
        P.click(f"m:{x},{y}", "w:200", f"dd:{x},{y}", "w:150", f"dm:{x + 60},{y - 30}", "w:150",
              f"dm:{x + 120},{y - 60}", "w:150", f"du:{x + 120},{y - 60}")
        moved = P.ax_frame()
        # up and right: down, the window server stops the window at the screen's bottom edge
        expected = [before[0] + 120, before[1] - 60, before[2], before[3]]
        P.result("drag the title row", P.same(moved, expected, 4), f"window {before} -> {moved}, expected {expected}")
        P.shot("02-dragged")

        action = subprocess.run(["defaults", "read", "-g", "AppleActionOnDoubleClick"], capture_output=True,
                                text=True, check=False).stdout.strip() or "unset (zoom)"
        start = P.ax_frame()
        x, y = P.row_point(start)
        P.click(f"dc:{x},{y}")
        time.sleep(1.5)
        zoomed = P.ax_frame()
        data = office.state("double-click 1")
        window, _frame = P.front_window(data)
        changed = zoomed is not None and start is not None and zoomed[2:] != start[2:]
        P.result("double-click the title row", changed and bool(window and window["zoomed"]),
               f"AppleActionOnDoubleClick {action}: window {start} -> {zoomed}, zoomed {window and window['zoomed']}")
        P.shot("03-double-click")
        if zoomed:
            x, y = P.row_point(zoomed)
            P.click(f"dc:{x},{y}")
            time.sleep(1.5)
            back = P.ax_frame()
            P.result("double-click again restores", P.same(back, start, 4), f"window {zoomed} -> {back}, expected {start}")
        own, detail = P.own_row(office.state("after double-clicks"))
        P.result("own title row after the double-clicks", own, detail)

    # native full screen in and out from the Start Center
    P.front()
    windowed = P.ax_frame()
    P.set_full_screen(True)
    data = office.state("full screen")
    window, _frame = P.front_window(data)
    P.shot("04-full-screen")
    P.result("native full screen from the Start Center", bool(window and window["full_screen"]),
           f"full screen {window and window['full_screen']}, frame {window and window['frame']}")
    P.set_full_screen(False)
    after = P.ax_frame()
    data = office.state("left full screen")
    window, _frame = P.front_window(data)
    P.result("leaving full screen keeps the window", P.same(after, windowed) and not (window and window["full_screen"]),
           f"window {windowed} -> {after}")
    ok, detail = P.own_row(data)
    P.result("own title row after full screen", ok, detail)
    P.shot("05-left-full-screen")

    if P.dark_mode(True):
        P.front()
        P.shot("06-dark")
        ok, detail = P.own_row(office.state("dark"))
        P.result("dark: own title row", ok, detail)
        P.dark_mode(False)

    # a document opened from the Start Center gets the system title bar back, in the same frame
    P.front()
    start = P.ax_frame()
    office.call("load", "private:factory/swriter")
    time.sleep(8)
    P.front()
    ok, detail = P.system_title_bar(office.state("document"))
    P.result("document from the Start Center: system title bar", ok, detail)
    now = P.ax_frame()
    P.result("document keeps the window frame", P.same(now, start), f"window {start} -> {now}")
    P.shot("07-document")

    # a Start Center in a window of its own (closing the last document leaves no window on macOS)
    office.call("new_start_center")
    time.sleep(6)
    P.front()
    ok, detail = P.own_row(office.state("start center again"))
    P.result("a new Start Center window", ok, detail)
    P.shot("08-start-center-again")

    # a document opened while the Start Center is in full screen: the system title bar after full screen ends
    windowed = P.ax_frame()
    P.set_full_screen(True)
    office.call("load", "private:factory/swriter")
    time.sleep(8)
    P.shot("09-document-in-full-screen")
    office.state("document in full screen")
    P.set_full_screen(False)
    P.front()
    after = P.ax_frame()
    ok, detail = P.system_title_bar(office.state("document after full screen"))
    P.result("document opened in full screen: system title bar after it", ok, detail)
    P.result("document opened in full screen: window frame kept", P.same(after, windowed), f"window {windowed} -> {after}")
    P.shot("10-document-after-full-screen")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # noqa: BLE001 - evidence only: the summary shows where it stopped
        P.result("probe", False, repr(error))
        raise
