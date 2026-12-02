#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST PDF page changes and pictures to pages on an INSTALLED (or admin-installed) HST Office, Windows: acceptance
screenshots at the desktop's current scaling (light appearance).

In the console session, under C:\\hst-test\\console-lock.txt. Opens --pdf in HST PDF and takes:
  1-trang-da-chon.png  pages 2 and 3 selected in the thumbnails, page 2 turned right: the page tools above the
                       thumbnails, Save enabled, "Page changes not saved" in the status bar;
  2-menu-trang.png     the page commands menu (the button at the right of the page tools);
  3-tao-pdf-tu-anh.png "Create PDF from Pictures" with --pictures listed (the service pdf_open.py uses);
  4-hoi-luu.png        the question of Save (Replace File / Save a Copy / Cancel).
Then Save over a copy of --pdf (Overwrite) and checks the page count of the saved file with HSTPdfInfo after a reload.
Dialogs are closed with WM_CLOSE; keys go only to the office's own windows (windows_gui guard).

Usage: "<install>\\program\\python.exe" tests/runtime/check-windows-pdf-page-edit.py --install DIR --out DIR
       --pdf FILE --pictures DIR [--port 2131] [--tag 100]
Evidence: <out>/<tag>-<n>-*.png and <out>/results.json. Exit 1 on any FAIL.
"""
import argparse
import json
import os
import shutil
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import windows_gui as wg  # noqa: E402

VIEWER = "org.hasontech.comp.PdfViewerController"
PICTURES_SERVICE = "org.hasontech.hstoffice.PdfFromImages"


def props(**values):
    from com.sun.star.beans import PropertyValue
    out = []
    for name, value in values.items():
        prop = PropertyValue()
        prop.Name, prop.Value = name, value
        out.append(prop)
    return tuple(out)


def info(office, frame):
    result = office.service("com.sun.star.frame.DispatchHelper").executeDispatch(frame, ".uno:HSTPdfInfo", "", 0, ())
    return {item.Name: item.Value for item in result.Result}


def wait_dialog(office, timeout=20):
    deadline = time.time() + timeout
    while time.time() < deadline:
        found = wg.dialogs(office)
        if found:
            return found[0][0]
        time.sleep(0.3)
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--install", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--pictures", required=True)
    ap.add_argument("--port", type=int, default=2131)
    ap.add_argument("--tag", default="100")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    results, failures = {"checks": {}}, []

    def check(name, ok, detail=None):
        results["checks"][name] = {"ok": bool(ok), "detail": repr(detail)[:300]}
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else ": %r" % (detail,)))
        if not ok:
            failures.append(name)

    def shot(n, name):
        return wg.screenshot(os.path.join(args.out, "%s-%d-%s.png" % (args.tag, n, name)), cursor=False)

    work = os.path.join(args.out, "work-" + args.tag)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    pdf = os.path.join(work, "hop-dong.pdf")
    shutil.copyfile(args.pdf, pdf)
    pictures = sorted(os.path.join(args.pictures, name) for name in os.listdir(args.pictures)
                      if name.lower().endswith((".jpg", ".jpeg", ".png")))
    import uno
    office = wg.WinOffice(args.install, os.path.join(work, "profile"), args.port, work, nodefault=True)
    office.start()
    try:
        viewer = office.load(uno.systemPathToFileUrl(pdf), HSTPdfOpenInViewer=True)
        check("the PDF opens in HST PDF", getattr(viewer, "ImplementationName", "") == VIEWER,
              getattr(viewer, "ImplementationName", None))
        frame = viewer.getFrame()
        window = wg.find_window(lambda title: title.endswith("HST PDF"), timeout=20)
        check("the HST PDF window is on screen", window is not None, window)
        hwnd = window[0] if window else None
        if hwnd:
            wg.foreground(hwnd)
        helper = office.service("com.sun.star.frame.DispatchHelper")
        pages = info(office, frame)["PageCount"]

        # 1: two pages selected, one turned: page tools, Save enabled, the unsaved state
        helper.executeDispatch(frame, ".uno:HSTPdfRotatePages", "", 0, props(Pages=uno.Any("[]long", (2,)), Turns=1))
        helper.executeDispatch(frame, ".uno:HSTPdfSelectPages", "", 0, props(Pages=uno.Any("[]long", (2, 3))))
        time.sleep(1.5)
        state = info(office, frame)
        check("turning a page marks the document changed", state["Modified"] and state["CanUndo"], state)
        check("pages 2 and 3 are selected", list(state["SelectedPages"]) == [2, 3], state["SelectedPages"])
        shot(1, "trang-da-chon")

        # 2: the page commands menu, opened by its button
        root = frame.getContainerWindow()
        button = wg.find_named(root, "Chèn ảnh hoặc trang trống, trích trang, hoàn tác") or \
            wg.find_named(root, "Insert pictures or a blank page, extract pages, undo")
        check("the page commands button has its accessible name", button is not None)
        if button is not None:
            import threading
            threading.Thread(target=lambda: wg.press(button), daemon=True).start()
            time.sleep(2)
            shot(2, "menu-trang")
            if hwnd:
                wg.keys("escape", target=hwnd, front=False)
            time.sleep(1)

        # 3: Create PDF from Pictures with the pictures listed
        job = office.service(PICTURES_SERVICE)
        check("the pictures service is registered", job is not None)
        if job is not None and pictures:
            import threading
            urls = "\n".join(uno.systemPathToFileUrl(p) for p in pictures)
            threading.Thread(target=lambda: job.trigger(urls), daemon=True).start()
            dialog = wait_dialog(office)
            check("the Create PDF from Pictures dialog shows", dialog is not None)
            time.sleep(1.5)
            shot(3, "tao-pdf-tu-anh")
            if dialog is not None:
                check("the dialog closes", wg.close_dialog(dialog) != "open")
            time.sleep(1)

        # 4: the question of Save
        thread = office.dispatch_async(frame, ".uno:HSTPdfSave")
        dialog = wait_dialog(office)
        check("Save asks before replacing the file", dialog is not None)
        time.sleep(1)
        shot(4, "hoi-luu")
        if dialog is not None:
            wg.close_dialog(dialog)
        thread.join(10)
        check("cancelling the question leaves the change unsaved", info(office, frame)["Modified"])

        # Save over the file, then delete a page and save again: the file follows
        helper.executeDispatch(frame, ".uno:HSTPdfSave", "", 0, props(Overwrite=True))
        helper.executeDispatch(frame, ".uno:HSTPdfDeletePages", "", 0, props(Pages=uno.Any("[]long", (pages,))))
        helper.executeDispatch(frame, ".uno:HSTPdfSave", "", 0, props(Overwrite=True))
        state = info(office, frame)
        check("saved: nothing left to save", not state["Modified"], state)
        frame.close(True)
        reopened = office.load(uno.systemPathToFileUrl(pdf), HSTPdfOpenInViewer=True)
        frame = reopened.getFrame()
        time.sleep(2)
        state = info(office, frame)
        check("the saved PDF has one page less", state["PageCount"] == pages - 1, state["PageCount"])
        frame.close(True)
    finally:
        for dialog, _title in wg.dialogs(office):
            wg.close_dialog(dialog)
        office.stop()
        with open(os.path.join(args.out, "results-%s.json" % args.tag), "w", encoding="utf-8") as handle:
            json.dump(results, handle, ensure_ascii=False, indent=2)
    print("FAIL: " + ", ".join(failures) if failures else "PASS: %d checks" % len(results["checks"]))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
