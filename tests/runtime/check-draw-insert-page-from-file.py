#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Draw and Impress "Insert Page from File" (.uno:ImportFromFile) inserts every page of .odg, .odp, .pptx, .pdf and .fodg.

Usage: check-draw-insert-page-from-file.py [--instdir DIR] [--work DIR]
For each module and format: a new document, the command as the ribbon button sends it (no arguments), the file typed
into the file dialog, the page picker confirmed (and the page-size question, when asked, answered "No"); the document
must then hold its page plus the 3 pages of the source file, with no "could not be loaded" message. Then the macro form
(the FileName argument of sdraw.sdi), which crashed the office, must reach the page picker too.
Real dialogs on the headless svp plugin through the UITest service (hst_dialog_uitest.py). Exit 1 on a failed check.
"""
import argparse
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hst_dialog_uitest import Checks, DialogHarness, has_child, props, state  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SOURCES = {  # extension: (module that writes it, export filter)
    "odg": ("sdraw", "draw8"),
    "odp": ("simpress", "impress8"),
    "pptx": ("simpress", "Impress MS PowerPoint 2007 XML"),
    "pdf": ("sdraw", "draw_pdf_Export"),
    "fodg": ("sdraw", "OpenDocument Drawing Flat XML"),
}
SOURCE_PAGES = 3


def make_sources(h):
    """3-page source files, one text box per page, written by the office itself."""
    import uno
    paths = {}
    for ext, (module, export_filter) in SOURCES.items():
        doc = h.office.load(f"private:factory/{module}", hidden=True)
        pages = doc.DrawPages
        while pages.Count < SOURCE_PAGES:
            pages.insertNewByIndex(pages.Count - 1)
        for index in range(SOURCE_PAGES):
            shape = doc.createInstance("com.sun.star.drawing.RectangleShape")
            pages.getByIndex(index).add(shape)
            shape.setSize(uno.createUnoStruct("com.sun.star.awt.Size", 6000, 3000))
            shape.String = f"{ext} {index + 1}"
        paths[ext] = os.path.join(h.office.workdir, f"source-{SOURCE_PAGES}.{ext}")
        doc.storeToURL(uno.systemPathToFileUrl(paths[ext]), props(FilterName=export_filter))
        doc.close(True)
    return paths


def click_later(dialog, widget):
    """Click from another thread: the click can end in the next modal dialog of the same command."""
    button = dialog.getChild(widget)
    threading.Thread(target=lambda: button.executeAction("CLICK", ()), daemon=True).start()
    time.sleep(1)


def top_with(h, widget, timeout=30, dismiss_messages=False):
    """The focused top window once it holds `widget` (a dialog id or one of its widgets), else None. With
    `dismiss_messages`, a bare message box is closed on the way (the file picker's start folder of the fresh test
    profile does not exist)."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        top = h.ui.getTopFocusWindow()
        if state(top).get("ID") == widget or has_child(top, widget):
            return top
        if dismiss_messages and set(top.getChildren()) <= {"", "ok"} and has_child(top, "ok"):
            click_later(top, "ok")
        time.sleep(0.5)
    return None


def finish_page_picker(h):
    """Confirm the page picker (all pages) and answer a page-size question; returns the message text of an error box
    shown instead of the picker ("" when none)."""
    top = top_with(h, "InsertSlidesDialog", 60)
    if top is None:
        top = h.ui.getTopFocusWindow()
        text = state(top).get("Text", "")
        if has_child(top, "ok"):
            click_later(top, "ok")
        return text or f"no page picker (focus {state(top).get('ID')!r})"
    click_later(top, "ok")
    question = top_with(h, "no", 8)  # pages of another size: "scale the objects?"
    if question is not None:
        click_later(question, "no")
    time.sleep(2)
    return ""


def insert_through_dialog(h, doc, path):
    frame = doc.CurrentController.Frame
    frame.ContainerWindow.setFocus()
    h.ui.executeDialog(".uno:ImportFromFile")
    picker = top_with(h, "file_name", dismiss_messages=True)
    if picker is None:
        return f"no file dialog (focus {state(h.ui.getTopFocusWindow()).get('ID')!r})"
    picker.getChild("file_name").executeAction("TYPE", props(TEXT=path))
    click_later(picker, "open")
    return finish_page_picker(h)


def check_format(h, c, module, ext, path):
    doc = h.new_document(module)
    try:
        before = doc.DrawPages.Count
        error = insert_through_dialog(h, doc, path)
        c.equal(f"{module} {ext}: no error message", error, "")
        c.equal(f"{module} {ext}: pages after insert", doc.DrawPages.Count, before + SOURCE_PAGES)
    finally:
        h.close_document(doc)


def check_macro_argument(h, c, path):
    """.uno:ImportFromFile with FileName (sdraw.sdi) dereferenced a missing item and took the office down."""
    doc = h.new_document("sdraw")
    try:
        before = doc.DrawPages.Count
        frame = doc.CurrentController.Frame
        url = "file://" + path
        worker = threading.Thread(target=lambda: h.office.dispatch(frame, ".uno:ImportFromFile",
                                                                   props(FileName=url)), daemon=True)
        worker.start()
        error = finish_page_picker(h)
        worker.join(30)
        c.equal("macro FileName: no error message", error, "")
        c.equal("macro FileName: pages after insert", doc.DrawPages.Count, before + SOURCE_PAGES)
    finally:
        h.close_document(doc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instdir", default=os.path.join(ROOT, "upstream/libreoffice/instdir"))
    parser.add_argument("--work", default=os.path.join(ROOT, "tests/output/draw-insert-page-from-file"))
    parser.add_argument("--formats", default=",".join(SOURCES), help="comma list of " + ", ".join(SOURCES))
    args = parser.parse_args()
    harness = DialogHarness(args.instdir, args.work, 22983, ":83")
    checks = Checks()
    try:
        paths = make_sources(harness)
        for module in ("sdraw", "simpress"):
            for ext in args.formats.split(","):
                try:
                    check_format(harness, checks, module, ext, paths[ext])
                except Exception as error:  # noqa: BLE001 - report and go on with the next format
                    checks.error(f"{module} {ext}", error)
        try:
            check_macro_argument(harness, checks, paths["odg"])
        except Exception as error:  # noqa: BLE001 - a crash of the office ends here
            checks.error("macro FileName", error)
    finally:
        harness.close()
    return checks.finish()


if __name__ == "__main__":
    sys.exit(main())
