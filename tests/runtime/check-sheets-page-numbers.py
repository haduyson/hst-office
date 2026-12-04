#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Sheets page numbers on or off end to end through UNO (hst-sheets-page-number-toggle.patch), on Linux, Windows or macOS.

Usage: <python with uno> tests/runtime/check-sheets-page-numbers.py --soffice PATH/TO/soffice [--out DIR]

Starts a headless office with a fresh profile on a fixed port and checks, reading the text of each PDF with pdftotext:
- a new workbook prints no page number; .uno:HstPageNumbers (Page Layout > Page Setup > Page Numbers) switches the
  footer of the sheet's page style on ("Trang 1" in the PDF) and off again, the argument sets it, Undo takes it back;
- a footer the user wrote is shown and hidden, never replaced; an empty footer gets "Trang N";
- the PDF options' "Print page numbers" (FilterData HstPageNumbers) prints or hides the page numbers of one export:
  the page style, the footer text and the modified state stay as they were, also after an export that failed.
Exit 1 when a check fails. Stops the office it started.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from headless_office import Office, props  # noqa: E402

PORT = 22431
PAGE = "Trang"  # STR_PAGE of the Vietnamese interface, the language of a fresh HST Office profile
failures = []


def check(ok, text):
    print(("PASS  " if ok else "FAIL  ") + text, flush=True)
    if not ok:
        failures.append(text)


def default_style(doc):
    return doc.StyleFamilies.getByName("PageStyles").getByName(doc.Sheets.getByIndex(0).PageStyle)


def set_footer_centre(style, text):
    content = style.RightPageFooterContent
    content.LeftText.setString("")
    content.CenterText.setString(text)
    content.RightText.setString("")
    style.RightPageFooterContent = content


def footer_centre(style):
    content = style.RightPageFooterContent  # the text object needs its content object alive
    return content.CenterText.getString()


def pdf_text(office, doc, path, page_numbers=None):
    """The text of the PDF export of doc; page_numbers: the PDF options' "Print page numbers" when changed."""
    values = {"FilterName": "calc_pdf_Export"}
    if page_numbers is not None:
        values["FilterData"] = office.uno.Any("[]com.sun.star.beans.PropertyValue",
                                              props(HstPageNumbers=page_numbers))
    doc.storeToURL(office.url(path), props(**values))
    return subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True).stdout


def dispatch(office, doc, command, **args):
    frame = doc.getCurrentController().getFrame()
    office.service("com.sun.star.frame.DispatchHelper").executeDispatch(frame, command, "", 0, props(**args))


def ribbon_switch(office, out):
    doc = office.load("private:factory/scalc")
    doc.Sheets.getByIndex(0).getCellByPosition(0, 0).setString("Dữ liệu 1")
    style = default_style(doc)
    text = pdf_text(office, doc, os.path.join(out, "new-workbook.pdf"))
    check(not style.FooterIsOn and PAGE not in text, "new workbook: footer off, no page number in the PDF")

    dispatch(office, doc, ".uno:HstPageNumbers")
    text = pdf_text(office, doc, os.path.join(out, "switch-on.pdf"))
    check(style.FooterIsOn and f"{PAGE} 1" in text, f"Page Numbers on: footer on, \"{PAGE} 1\" in the PDF")
    dispatch(office, doc, ".uno:HstPageNumbers")
    text = pdf_text(office, doc, os.path.join(out, "switch-off.pdf"))
    check(not style.FooterIsOn and PAGE not in text, "Page Numbers off again: no page number")

    dispatch(office, doc, ".uno:HstPageNumbers", HstPageNumbers=True)
    dispatch(office, doc, ".uno:HstPageNumbers", HstPageNumbers=True)
    check(style.FooterIsOn, "the argument True switches it on and keeps it on")
    dispatch(office, doc, ".uno:Undo")
    check(not style.FooterIsOn, "Undo switches it off again (one undo step)")

    set_footer_centre(style, "Người lập: Phòng Kế toán")
    dispatch(office, doc, ".uno:HstPageNumbers")
    text = pdf_text(office, doc, os.path.join(out, "own-footer.pdf"))
    check(style.FooterIsOn and footer_centre(style) == "Người lập: Phòng Kế toán"
          and "Phòng Kế toán" in text and PAGE not in text, "a footer the user wrote is shown, not replaced")
    dispatch(office, doc, ".uno:HstPageNumbers")

    set_footer_centre(style, "")
    dispatch(office, doc, ".uno:HstPageNumbers")
    text = pdf_text(office, doc, os.path.join(out, "empty-footer.pdf"))
    check(style.FooterIsOn and f"{PAGE} 1" in text, f"an empty footer switched on gets \"{PAGE} N\"")
    doc.close(True)


def pdf_option(office, out):
    doc = office.load("private:factory/scalc")
    sheet = doc.Sheets.getByIndex(0)
    for row in range(120):  # two pages
        sheet.getCellByPosition(0, row).setString(f"Dòng {row + 1}")
    style = default_style(doc)
    doc.setModified(False)

    text = pdf_text(office, doc, os.path.join(out, "option-on.pdf"), page_numbers=True)
    check(f"{PAGE} 1" in text and f"{PAGE} 2" in text, f"Print page numbers on: \"{PAGE} 1\" and \"{PAGE} 2\" in the PDF")
    check(not style.FooterIsOn and not doc.isModified(), "the export left the page style and the modified state alone")
    text = pdf_text(office, doc, os.path.join(out, "option-default.pdf"))
    check(PAGE not in text, "the next export without the option prints no page number")

    set_footer_centre(style, "Báo cáo quý")
    style.FooterIsOn = True
    doc.setModified(False)
    text = pdf_text(office, doc, os.path.join(out, "option-off.pdf"), page_numbers=False)
    check("Báo cáo quý" not in text and "Dòng 1" in text, "Print page numbers off hides the footer of this export")
    check(style.FooterIsOn and footer_centre(style) == "Báo cáo quý"
          and not doc.isModified(), "the footer stays on with its text, the document unmodified")

    # an export that fails (its folder is a file, so the PDF cannot be written) changes nothing either
    try:
        pdf_text(office, doc, os.path.join(out, "option-off.pdf", "x.pdf"), page_numbers=False)
        check(False, "the export under a file fails")
    except Exception:  # noqa: BLE001 - IOException through the bridge, or pdftotext on a missing file
        pass
    check(style.FooterIsOn and not doc.isModified(), "after a failed export the document is unchanged")
    text = pdf_text(office, doc, os.path.join(out, "after-failure.pdf"))
    check("Báo cáo quý" in text, "the footer prints again in the next export")
    doc.close(True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--soffice", required=True)
    parser.add_argument("--out", default=tempfile.mkdtemp(prefix="hst-page-numbers-"))
    args = parser.parse_args()
    if not shutil.which("pdftotext"):
        raise SystemExit("pdftotext (poppler-utils) is needed")
    os.makedirs(args.out, exist_ok=True)
    office = Office(args.soffice, args.out, PORT)
    try:
        ribbon_switch(office, args.out)
        pdf_option(office, args.out)
    finally:
        office.stop()
    print(f"{len(failures)} failure(s); output in {args.out}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
