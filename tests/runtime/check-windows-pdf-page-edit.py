#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST PDF page changes and pictures to pages on an INSTALLED (or admin-installed) HST Office, Windows: acceptance
screenshots at the desktop's current scaling (light appearance).

In the console session, under C:\\hst-test\\console-lock.txt. Opens --pdf in HST PDF and takes:
  1-trang-da-chon.png  pages 2 and 3 selected in the thumbnails, page 2 turned right: the page tools above the
                       thumbnails, Save enabled, "Page changes not saved" in the status bar;
  2-menu-trang.png     the page commands menu (context menu key on the thumbnails);
  3-tao-pdf-tu-anh.png "Create PDF from Pictures" with --pictures listed (the service pdf_open.py uses);
  4-hoi-luu.png        the question of Save (Replace File / Save a Copy / Cancel);
  5-hoi-trich.png      with --protected (a password file that allows copying): the question before pages go to a
                       file without the password (Extract Without Password / Save a Copy / Cancel);
  6-cam-trich.png      with --no-copy (copying forbidden): extraction refused.
Then Save over a copy of --pdf (Overwrite) and checks the page count of the saved file with HSTPdfInfo after a reload.
Dialogs are closed with WM_CLOSE; keys go only to the office's own windows (windows_gui guard).

Usage: "<install>\\program\\python.exe" tests/runtime/check-windows-pdf-page-edit.py --install DIR --out DIR
       --pdf FILE --pictures DIR [--protected FILE] [--no-copy FILE] [--port 2131] [--tag 100]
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
    ap.add_argument("--protected", help="a PDF with a password that allows copying (owner password only is enough)")
    ap.add_argument("--no-copy", help="a PDF whose permissions forbid copying the content")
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
        # the HST welcome of a fresh profile shows with the first document window
        closed = wg.dismiss_startup(office, os.path.join(work, "welcome.png"), timeout=15, settle=3)
        results["startup_dialogs"] = closed
        check("no dialog left over the viewer", not wg.dialogs(office), wg.dialogs(office))
        window = wg.find_window(lambda title: title.endswith("HST PDF"), timeout=20)
        check("the HST PDF window is on screen", window is not None, window)
        hwnd = window[0] if window else None
        if hwnd:
            wg.foreground(hwnd)
            left, top, right, bottom = wg.window_rect(hwnd)
            wg.mouse_move((left + right) // 2, bottom - 60)  # no tooltip in the shots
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

        # 2: the page commands menu: a click on the thumbnails (below the toolbar, whose place on the screen
        # HSTPdfInfo reports) gives them the focus, pages 2-3 are selected again, then the context menu key
        # (Shift+F10)
        state = info(office, frame)
        bar = list(state.get("ToolbarScreen") or [])
        check("the toolbar reports its place on the screen", len(bar) == 4, bar)
        if len(bar) == 4 and hwnd:
            # the toolbar is 69 px high at 100 %; thumbnail 3 is centred 375 px under it
            scale = bar[3] / 69.0 if bar[3] > 0 else 1.0
            x, y = bar[0] + int(75 * scale), bar[1] + bar[3] + int(375 * scale)
            wg.click(x, y)
            time.sleep(0.8)
            helper.executeDispatch(frame, ".uno:HSTPdfSelectPages", "", 0, props(Pages=uno.Any("[]long", (2, 3))))
            time.sleep(0.8)
            check("pages 2-3 selected again, the thumbnails keep the focus", list(info(office, frame)["SelectedPages"]) == [2, 3],
                  info(office, frame)["SelectedPages"])
            wg.chord(0x10, 0x79, target=hwnd, front=False)  # Shift+F10
            time.sleep(2)
            shot(2, "menu-trang")
            wg.keys("escape", target=hwnd, front=False)
            time.sleep(1)
            results["menu_click"] = [x, y, scale]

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
                # as a user does: Escape in the dialog
                found = wg.find_window(lambda title: title in ("Tạo PDF từ ảnh", "Create PDF from Pictures"),
                                       timeout=5)
                how = "escape"
                if found:
                    wg.keys("escape", target=found[0])
                else:
                    how = wg.close_dialog(dialog)
                deadline = time.time() + 10
                while wg.dialogs(office) and time.time() < deadline:
                    time.sleep(0.3)
                check("the dialog closes", not wg.dialogs(office), how)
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

        def open_copy(source, name):
            target = os.path.join(work, name)
            shutil.copyfile(source, target)
            loaded = office.load(uno.systemPathToFileUrl(target), HSTPdfOpenInViewer=True)
            time.sleep(2)
            return loaded.getFrame()

        def extract_async(frame, target, **extra):
            return office.dispatch_async(frame, ".uno:HSTPdfExtractPages", Pages=uno.Any("[]long", (1, 2)),
                                         TargetURL=uno.systemPathToFileUrl(target), **extra)

        # 5: pages of a protected file go to a file without its password: asked first, nothing written on Cancel
        if args.protected:
            frame = open_copy(args.protected, "bao-ve.pdf")
            target = os.path.join(work, "bao-ve-trich.pdf")
            thread = extract_async(frame, target)
            dialog = wait_dialog(office)
            check("extracting from a protected file asks first", dialog is not None)
            time.sleep(1)
            shot(5, "hoi-trich")
            if dialog is not None:
                wg.close_dialog(dialog)
            thread.join(10)
            check("cancelling writes nothing", not os.path.exists(target))
            helper.executeDispatch(frame, ".uno:HSTPdfExtractPages", "", 0,
                                   props(Pages=uno.Any("[]long", (1, 2)), TargetURL=uno.systemPathToFileUrl(target),
                                         Unprotected=True))
            check("confirmed, the pages are extracted", os.path.exists(target) and os.path.getsize(target) > 0)
            frame.close(True)

        # 6: copying forbidden: extraction refused
        if args.no_copy:
            frame = open_copy(args.no_copy, "cam-sao-chep.pdf")
            target = os.path.join(work, "cam-sao-chep-trich.pdf")
            thread = extract_async(frame, target, Unprotected=True)
            dialog = wait_dialog(office)
            check("extraction is refused when copying is forbidden", dialog is not None)
            time.sleep(1)
            shot(6, "cam-trich")
            if dialog is not None:
                wg.close_dialog(dialog)
            thread.join(10)
            check("nothing written when copying is forbidden", not os.path.exists(target))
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
