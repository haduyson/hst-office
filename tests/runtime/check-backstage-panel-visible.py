#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Every control of the File panel's Print page lies in the visible part of the document window
(hst-backstage-panel-below-ribbon.patch). The panel is a child window of the frame's client window, which VCL clips it
to: the ribbon and the menu bar are above that window. Without a document tab strip the panel used to drop from the
ribbon's tab row and lose its top (the page title, "In", "Hủy", "Quay lại", the copy count) under the title band.

In a visible office (Linux: an X display, SAL_USE_VCLPLUGIN=gen; Windows: the test user's own session at the scaling
under test), per application, with document tabs off and on, per window size (client pixels, e.g. 16:9, 16:10, 4:3,
21:9, narrow and tall), then maximized and after a minimize and restore: .uno:Print opens the Print page; the panel,
the page's title and first row lie inside the client area and the window on its monitor's work area; the other
controls too or in the pages' scrolled window. AbsPosition (UITest) is relative to the native window; Windows: frame
and work area from Win32. One JSON line per case with the measurements goes to --out/cases.jsonl.
Usage: <office python> check-backstage-panel-visible.py --soffice PATH --out DIR [--shot CMD] [--apps swriter,scalc]
       [--sizes 1280x720,1366x768] [--tabs off,on] [--states normal,maximized,restored] [--appearance light|dark]
       [--ui-locale vi|en-US] (the locale is set in the profile, then the office starts again)
Exit 1 on a failure.
"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cb", os.path.join(HERE, "check-backstage-print-cancel-back.py"))
CB = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(CB)

MISC = "/org.openoffice.Office.Common/Misc"
APP_KEYS = {"swriter": "Writer", "scalc": "Calc", "simpress": "Impress"}
WIDGETS = ("panel", "contentscroll", "printtitle", "ok", "cancel", "back", "copycount", "setup", "pagesetup",
           "moreoptions", "btnFirst", "forward", "zoomfit")
FIRST_ROW = ("ok", "cancel", "back")
ALWAYS = FIRST_ROW + ("panel", "contentscroll", "printtitle")  # visible without scrolling
SIZES = "1280x720,1366x768,1440x900,1024x768,1720x720,800x1000"


def rect(widget):
    state = CB.BASE.state(widget)
    x, y = (int(v) for v in state["AbsPosition"].split("x"))
    w, h = (int(v) for v in state["Size"].split("x"))
    return [x, y, x + w, y + h]


def set_tabs(office, on):
    office.set_config(MISC, "DocumentTabs", on)
    for key in APP_KEYS.values():
        try:
            office.set_config(MISC, f"DocumentTabs{key}", on)
        except Exception:  # noqa: BLE001 - not in every build
            pass


def win32_frame_and_work_area(container):
    """Windows: ([l, t, r, b] of the window's visible frame, [l, t, r, b] of its monitor's work area), physical
    screen pixels; elsewhere (None, None)."""
    if sys.platform != "win32":
        return None, None
    import ctypes
    from ctypes import wintypes
    import uno  # the office's, loaded by VisibleOffice
    ctypes.windll.user32.SetProcessDPIAware()
    peer = container.queryInterface(uno.getTypeByName("com.sun.star.awt.XSystemDependentWindowPeer"))
    hwnd = peer.getWindowHandle(uno.ByteSequence(bytes(16)), 1)  # SystemDependent.SYSTEM_WIN32
    hwnd = wintypes.HWND(int(hwnd.value if hasattr(hwnd, "value") else hwnd))
    rect = wintypes.RECT()
    # the visible frame, without the invisible resize borders of Windows 10/11 (DWMWA_EXTENDED_FRAME_BOUNDS)
    if ctypes.windll.dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(rect), ctypes.sizeof(rect)):
        ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))

    class MonitorInfo(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT),
                    ("dwFlags", wintypes.DWORD)]

    info = MonitorInfo(ctypes.sizeof(MonitorInfo))
    monitor = ctypes.windll.user32.MonitorFromWindow(hwnd, 2)  # MONITOR_DEFAULTTONEAREST
    ctypes.windll.user32.GetMonitorInfoW(wintypes.HMONITOR(monitor), ctypes.byref(info))
    work = info.rcWork
    return [rect.left, rect.top, rect.right, rect.bottom], [work.left, work.top, work.right, work.bottom]


def measure(office, container):
    window = CB.panel_window(office)
    (left, top), out = rect(window)[:2], container.getOutputSize()  # its Size is the frame's, with the ribbon
    result = {"client": [left, top, left + out.Width, top + out.Height]}
    result["frame"], result["work_area"] = win32_frame_and_work_area(container)
    for oid in WIDGETS:
        try:
            result[oid] = rect(window.getChild(oid))
        except Exception:  # noqa: BLE001 - not on this page (e.g. no copy count without a printer)
            result[oid] = None
    return result


def judge(case, boxes):
    client, label = boxes["client"], " ".join(f"{k}={v}" for k, v in case.items())
    if boxes["frame"]:  # Windows: the whole window (its visible frame) lies on its monitor's work area
        frame, area = boxes["frame"], boxes["work_area"]
        CB.check(area[0] <= frame[0] and area[1] <= frame[1] and frame[2] <= area[2] and frame[3] <= area[3],
                 f"{label}: the window {frame} lies on the work area {area}")
    for oid in WIDGETS:
        box = boxes[oid]
        if box is None:
            CB.check(oid not in ALWAYS, f"{label}: {oid} is on the page")
            continue
        right = box[2] <= client[2] or oid == "printtitle"  # a left-aligned label as wide as the page
        ok = right and client[0] <= box[0] and client[1] <= box[1] <= box[3] <= client[3]
        # past the visible area a control of the pages is reached by scrolling them; the first row never needs it
        scrolled = not ok and oid not in ALWAYS and bool(boxes["contentscroll"])
        CB.check(ok or scrolled, f"{label}: {oid} {box} inside the visible area {client}"
                 + (" (in the scrolled pages)" if scrolled else ""))


def run_case(office, frame, case, out, shot):
    container, label = frame.getContainerWindow(), " ".join(f"{k}={v}" for k, v in case.items())
    if case["state"] == "maximized":
        container.IsMaximized = True
    elif case["state"] == "restored":
        container.IsMinimized = True
        time.sleep(2)
        container.IsMinimized = False
    time.sleep(2)
    office.ui.executeCommandForProvider(".uno:Print", frame)
    if CB.panel_button(office, "back") is None:
        CB.check(False, f"{label}: the Print page opens")
        return
    time.sleep(3)  # the preview is painted on idle
    shot("-".join(str(v) for v in case.values()) + ".png")
    boxes = measure(office, container)
    with open(os.path.join(out, "cases.jsonl"), "a", encoding="utf-8") as handle:
        handle.write(json.dumps({**case, **boxes}) + "\n")
    judge(case, boxes)
    CB.panel_button(office, "back").executeAction("CLICK", ())
    CB.check(CB.is_closed(office), f"{label}: Quay lại closes the File panel")
    container.IsMaximized = False


def start(args, out):
    """The office on the profile in out, with the user interface language and appearance under test."""
    office = CB.BASE.VisibleOffice(args.soffice, out, None)
    if args.ui_locale:
        office.set_config("/org.openoffice.Office.Linguistic/General", "UILocale", args.ui_locale)
        office.stop()
        time.sleep(3)
        office = CB.BASE.VisibleOffice(args.soffice, out, None)
    office.set_config("/org.openoffice.Office.Common/Appearance", "ApplicationAppearance",
                      {"light": 1, "dark": 2}[args.appearance])
    office.set_config("/org.openoffice.Office.Impress/Misc/NewDoc", "AutoPilot", False)  # no template dialog
    return office


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--soffice", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--shot", help="screenshot command with {} for the file")
    parser.add_argument("--apps", default="swriter,scalc,simpress")
    parser.add_argument("--sizes", default=SIZES)
    parser.add_argument("--tabs", default="off,on")
    parser.add_argument("--states", default="normal,maximized,restored")
    parser.add_argument("--appearance", choices=("light", "dark"), default="light")
    parser.add_argument("--ui-locale")
    args = parser.parse_args()
    os.makedirs(out := os.path.abspath(args.out), exist_ok=True)
    shot = lambda name: args.shot and subprocess.run(args.shot.format(os.path.join(out, name)), shell=True)  # noqa
    office = start(args, out)
    try:
        for tabs in args.tabs.split(","):
            set_tabs(office, tabs == "on")
            for app in args.apps.split(","):
                doc = CB.load(office, app)
                office.close_welcome()
                frame = doc.getCurrentController().getFrame()
                CB.FRAME[:] = [frame]
                container = frame.getContainerWindow()
                for size in args.sizes.split(","):
                    width, height = (int(v) for v in size.split("x"))
                    for state in args.states.split(","):
                        if state != "normal" and size != args.sizes.split(",")[0]:
                            continue  # maximized and restored once per application
                        container.IsMaximized = False
                        container.setPosSize(0, 0, width, height, 15)  # PosSize.POSSIZE
                        case = {"app": app, "tabs": tabs, "size": size, "state": state, "look": args.appearance,
                                "ui": args.ui_locale or "-"}
                        run_case(office, frame, case, out, shot)
                doc.setModified(False)
                doc.close(True)
    finally:
        office.stop()
    print(f"{len(CB.failures)} failure(s)", flush=True)
    sys.exit(1 if CB.failures else 0)


if __name__ == "__main__":
    main()
