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
import importlib.util
import json
import os
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("panel_visible", os.path.join(HERE, "check-backstage-panel-visible.py"))
PV = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(PV)
CB = PV.CB
W32, U = PV.W32, PV.W32.U
DIALOGS = {"swriter": ("setup", "moreoptions", "printduplex"), "scalc": ("setup", "moreoptions"),
           "simpress": ("setup", "moreoptions")}


def probe(office, app, state, main, oid, out, shot):
    label = f"{app} {state} {oid}"
    widget = CB.panel_button(office, oid)
    if widget is None:
        CB.check(False, f"{label}: the button is on the Print page")
        return
    pid, known = W32.pid_of(main), set(W32.windows_of(W32.pid_of(main)))
    threading.Thread(target=lambda: widget.executeAction("CLICK", ()), daemon=True).start()
    dialog = None
    for _ in range(40):
        time.sleep(0.5)
        # the largest new window: a printer driver also shows a window of no size
        new = sorted((h for h in W32.windows_of(pid) if h not in known), key=lambda h: -W32.area_of(h))
        if new and W32.area_of(new[0]):
            dialog = new[0]
            break
    if not dialog:
        CB.check(False, f"{label}: a dialog opens")
        return
    time.sleep(1.5)
    frame, area = W32.frame_and_work_area(CB.FRAME[0].getContainerWindow())
    box = W32.rect_of(dialog)
    notepad = subprocess.Popen(["notepad.exe"])  # another application in front, then the office again
    time.sleep(2)
    U.SetForegroundWindow(main)
    time.sleep(1)
    record = {"app": app, "state": state, "button": oid, "title": W32.title_of(dialog), "rect": box, "work_area": area,
              "owner_is_document": U.GetWindow(dialog, 4) == main, "above_document": W32.above(dialog, main),
              "owners": W32.owner_chain(dialog),
              "enabled_document": bool(U.IsWindowEnabled(main))}
    shot(f"dialog-{app}-{state}-{oid}.png")
    record["moved"] = W32.drag(dialog)
    notepad.terminate()
    with open(os.path.join(out, "dialogs.jsonl"), "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    owned = main in [h for h, _, _ in record["owners"]]  # a driver may own its dialog by a window of its own
    CB.check(owned, f"{label}: '{record['title']}' is owned by the document window (owners {record['owners']})")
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
        for app in args.apps.split(","):
            doc = CB.load(office, app)
            W32.to_front(doc.getCurrentController().getFrame().getContainerWindow())
            frame = doc.getCurrentController().getFrame()
            CB.FRAME[:] = [frame]
            container = frame.getContainerWindow()
            main_hwnd = W32.hwnd_of(container)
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
            try:
                doc.close(True)
            except Exception as error:  # noqa: BLE001 - a dialog left open vetoes; reported above
                CB.check(False, f"{app}: the document closes ({error.__class__.__name__})")
    finally:
        office.stop()
    print(f"{len(CB.failures)} failure(s)", flush=True)
    sys.exit(1 if CB.failures else 0)


if __name__ == "__main__":
    main()
