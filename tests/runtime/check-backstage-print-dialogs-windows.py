#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The dialogs opened from the File panel's Print page stay in front of the document window, on the screen and
movable (Windows, the test user's own session; user reports: the print dialog hidden behind the window, cannot be
dragged).

Per application and window state (normal, maximized), .uno:Print opens the Print page, then each of "Thuộc tính"
(the printer driver's own dialog, setup), "Thêm tùy chọn" (the classic print dialog, moreoptions) and, in Writer,
"In hai mặt" (printduplex) is clicked on a thread of its own (the dialogs are modal). Each new visible top-level
window of the office must: be owned by the document window (an owned window is always above its owner, also after
switching to another application and back), lie on its monitor's work area with its buttons, and move when its
title bar is dragged with the mouse (real input: the console session only, with C:\\hst-test\\console-lock.txt held).
Another application (Notepad) is activated in between and the document window again. The dialog is closed with
WM_CLOSE (Cancel). One JSON line per dialog in --out/dialogs.jsonl.
Usage: <office python> check-backstage-print-dialogs-windows.py --soffice PATH --out DIR [--apps swriter,scalc]
Exit 1 on a failure.
"""
import argparse
import ctypes
import importlib.util
import json
import os
import subprocess
import sys
import threading
import time
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("panel_visible", os.path.join(HERE, "check-backstage-panel-visible.py"))
PV = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(PV)
CB = PV.CB
U = ctypes.windll.user32
U.SetProcessDPIAware()
WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
DIALOGS = {"swriter": ("setup", "moreoptions", "printduplex"), "scalc": ("setup", "moreoptions"),
           "simpress": ("setup", "moreoptions")}


def pid_of(hwnd):
    pid = wintypes.DWORD()
    U.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def windows_of(pid):
    """Visible top-level windows of the process, in z-order (topmost first)."""
    found = []
    U.EnumWindows(WNDENUMPROC(lambda h, _: (U.IsWindowVisible(h) and pid_of(h) == pid and found.append(h)) or True), 0)
    return found


def rect_of(hwnd):
    rect = wintypes.RECT()
    U.GetWindowRect(hwnd, ctypes.byref(rect))
    return [rect.left, rect.top, rect.right, rect.bottom]


def title_of(hwnd):
    buffer = ctypes.create_unicode_buffer(256)
    U.GetWindowTextW(hwnd, buffer, 256)
    return buffer.value


def above(dialog, main):
    """True when dialog comes before main in the z-order."""
    hwnd = dialog
    while hwnd:
        hwnd = U.GetWindow(hwnd, 2)  # GW_HWNDNEXT
        if hwnd == main:
            return True
    return False


def drag(hwnd, dx=150, dy=100):
    """Drags the title bar with the mouse (real input) and returns the window's move."""
    before = rect_of(hwnd)
    x, y = before[0] + 120, before[1] + 12  # on the caption, clear of the icon and the buttons
    U.SetForegroundWindow(hwnd)
    U.SetCursorPos(x, y)
    time.sleep(0.3)
    U.mouse_event(0x0002, 0, 0, 0, 0)  # left down
    for step in range(1, 11):
        U.SetCursorPos(x + dx * step // 10, y + dy * step // 10)
        time.sleep(0.05)
    U.mouse_event(0x0004, 0, 0, 0, 0)  # left up
    time.sleep(0.5)
    after = rect_of(hwnd)
    return after[0] - before[0], after[1] - before[1]


def probe(office, app, state, main, oid, out, shot):
    label = f"{app} {state} {oid}"
    widget = CB.panel_button(office, oid)
    if widget is None:
        CB.check(False, f"{label}: the button is on the Print page")
        return
    pid, known = pid_of(main), set(windows_of(pid_of(main)))
    threading.Thread(target=lambda: widget.executeAction("CLICK", ()), daemon=True).start()
    dialog = None
    for _ in range(40):
        time.sleep(0.5)
        new = [h for h in windows_of(pid) if h not in known]
        if new:
            dialog = new[0]
            break
    if not dialog:
        CB.check(False, f"{label}: a dialog opens")
        return
    time.sleep(1.5)
    frame, area = PV.win32_frame_and_work_area(CB.FRAME[0].getContainerWindow())
    box = rect_of(dialog)
    notepad = subprocess.Popen(["notepad.exe"])  # another application in front, then the office again
    time.sleep(2)
    U.SetForegroundWindow(main)
    time.sleep(1)
    record = {"app": app, "state": state, "button": oid, "title": title_of(dialog), "rect": box, "work_area": area,
              "owner_is_document": U.GetWindow(dialog, 4) == main, "above_document": above(dialog, main),
              "enabled_document": bool(U.IsWindowEnabled(main))}
    shot(f"dialog-{app}-{state}-{oid}.png")
    record["moved"] = drag(dialog)
    notepad.terminate()
    with open(os.path.join(out, "dialogs.jsonl"), "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    CB.check(record["owner_is_document"], f"{label}: '{record['title']}' is owned by the document window")
    CB.check(record["above_document"], f"{label}: it is above the document window after switching applications")
    CB.check(area[0] <= box[0] and area[1] <= box[1] and box[2] <= area[2] and box[3] <= area[3],
             f"{label}: it {box} lies on the work area {area}")
    CB.check(record["moved"] != (0, 0), f"{label}: a drag on its title bar moves it {record['moved']}")
    U.PostMessageW(dialog, 0x0010, 0, 0)  # WM_CLOSE: Cancel
    for _ in range(20):
        if not U.IsWindow(dialog):
            break
        time.sleep(0.5)
    CB.check(not U.IsWindow(dialog), f"{label}: it closes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--soffice", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--shot", help="screenshot command with {} for the file")
    parser.add_argument("--apps", default="swriter,scalc,simpress")
    args = parser.parse_args()
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    shot = lambda name: args.shot and subprocess.run(args.shot.format(os.path.join(out, name)), shell=True)  # noqa
    office = CB.BASE.VisibleOffice(args.soffice, out, None)
    office.set_config("/org.openoffice.Office.Impress/Misc/NewDoc", "AutoPilot", False)
    PV.set_tabs(office, False)
    try:
        import uno
        for app in args.apps.split(","):
            doc = CB.load(office, app)
            office.close_welcome()
            frame = doc.getCurrentController().getFrame()
            CB.FRAME[:] = [frame]
            container = frame.getContainerWindow()
            peer = container.queryInterface(uno.getTypeByName("com.sun.star.awt.XSystemDependentWindowPeer"))
            handle = peer.getWindowHandle(uno.ByteSequence(bytes(16)), 1)
            main_hwnd = int(handle.value if hasattr(handle, "value") else handle)
            for state in ("normal", "maximized"):
                container.IsMaximized = state == "maximized"
                if state == "normal":
                    container.setPosSize(80, 60, 1200, 700, 15)
                for oid in DIALOGS[app]:
                    office.ui.executeCommandForProvider(".uno:Print", frame)
                    if CB.panel_button(office, "back") is None:
                        CB.check(False, f"{app} {state}: the Print page opens")
                        continue
                    time.sleep(2)
                    probe(office, app, state, main_hwnd, oid, out, shot)
                    time.sleep(1)
                    office.ui.executeCommandForProvider(".uno:Print", frame)  # the panel may have closed
                    back = CB.panel_button(office, "back", timeout=5)
                    if back is not None:
                        back.executeAction("CLICK", ())
            doc.setModified(False)
            doc.close(True)
    finally:
        office.stop()
    print(f"{len(CB.failures)} failure(s)", flush=True)
    sys.exit(1 if CB.failures else 0)


if __name__ == "__main__":
    main()
