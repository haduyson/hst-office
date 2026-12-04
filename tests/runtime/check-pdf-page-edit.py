#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST PDF runtime check: change pages, save as PDF, make PDF pages from pictures.

Drives the viewer of an installed HST Office over UNO (.uno:HSTPdf* commands) and checks every
written file with another reader (poppler's pdfinfo and pdftoppm; qpdf --check when installed):
  - Create PDF from Pictures with 10 and 100 pictures (JPEG and PNG, a phone photo with EXIF
    orientation 6): one page each, the turned photo on a portrait page with its mark top right;
  - delete, move, rotate pages, insert a blank page and pictures (after a page, in place of a page),
    undo/redo, then Save over the file: page count, sizes and rotation as expected, no ODF anywhere;
  - extract pages to a new PDF;
  - an AES-256 file with a user password keeps needing it after the change (made with pikepdf, or
    --encrypted-b64 with the sample of the signing tests; skipped when neither is there).

Example:
  check-pdf-page-edit.py --instdir /opt/hst-office1.0 --workdir /tmp/pdfedit --display :71
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys

import hst_gui
import pdf_samples
from pdf_viewer_uno import info, open_viewer, signing_props


def pdfinfo(path, password=None):
    cmd = ["pdfinfo"] + (["-upw", password] if password else []) + ["-f", "1", "-l", "999", str(path)]
    run = subprocess.run(cmd, capture_output=True, text=True)
    pages, sizes = None, []
    for line in run.stdout.splitlines():
        if line.startswith("Pages:"):
            pages = int(line.split()[-1])
        elif line.startswith("Page") and "size:" in line:
            parts = line.split("size:")[1].split()
            sizes.append((round(float(parts[0])), round(float(parts[2]))))
        elif line.startswith("Page") and "rot:" in line:
            sizes[-1] = sizes[-1] + (int(line.split()[-1]),)
    return run.returncode, pages, sizes, run.stdout


def qpdf_check(path, checks, name):
    if shutil.which("qpdf"):
        run = subprocess.run(["qpdf", "--check", str(path)], capture_output=True, text=True)
        assert run.returncode in (0, 3), run.stdout + run.stderr  # 3: warnings only
        checks[name + "_qpdf"] = "ok"


def ink_at(path, fx, fy, width=60):
    """Whether pdftoppm draws the first page dark at (fx, fy) (0-1 from the top left)."""
    out = subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-gray", "-scale-to", str(width), str(path)],
                         capture_output=True).stdout
    # PGM: P5\n<w> <h>\n255\n<data>
    _magic, rest = out.split(b"\n", 1)
    dims, rest = rest.split(b"\n", 1)
    _maxval, data = rest.split(b"\n", 1)
    w, h = (int(v) for v in dims.split())
    return data[int(fy * (h - 1)) * w + int(fx * (w - 1))] < 128


def write_pictures(office, folder, count):
    """count pictures 01..count (JPEG, every fifth PNG) made by the office's own graphic export."""
    from com.sun.star.awt import Size
    import uno
    folder.mkdir(parents=True, exist_ok=True)
    provider = office.service("com.sun.star.graphic.GraphicProvider")
    names = []
    for i in range(1, count + 1):
        ext = "png" if i % 5 == 0 else "jpg"
        bmp = folder / ("anh-%d.bmp" % i)
        width, height = 80 + i % 7, 60
        bmp.write_bytes(_bmp(width, height, (i * 2 % 256, 200, 90)))
        graphic = provider.queryGraphic(signing_props(URL=uno.systemPathToFileUrl(str(bmp))))
        target = folder / ("anh-%d.%s" % (i, ext))
        provider.storeGraphic(graphic, signing_props(URL=uno.systemPathToFileUrl(str(target)),
                                                     MimeType="image/png" if ext == "png" else "image/jpeg"))
        bmp.unlink()
        names.append(target)
    return names


def _bmp(width, height, colour, mark=True):
    """A 24-bit BMP of colour with a black top-left quarter."""
    row = (width * 3 + 3) & ~3
    data = bytearray()
    for y in range(height - 1, -1, -1):  # bottom-up rows
        line = bytearray()
        for x in range(width):
            dark = mark and x < width // 2 and y < height // 2
            b, g, r = (0, 0, 0) if dark else (colour[2], colour[1], colour[0])
            line += bytes((b, g, r))
        data += line + b"\0" * (row - len(line))
    head = struct.pack("<2sIHHI", b"BM", 54 + len(data), 0, 0, 54)
    dib = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, len(data), 3780, 3780, 0, 0)
    return head + dib + bytes(data)


def exif_orientation(jpeg, orientation):
    """The JPEG with an EXIF segment holding only this orientation."""
    tiff = b"MM\0\x2a\0\0\0\x08\0\x01" + struct.pack(">HHIHH", 0x0112, 3, 1, orientation, 0) + b"\0\0\0\0"
    app1 = b"Exif\0\0" + tiff
    return jpeg[:2] + b"\xff\xe1" + struct.pack(">H", len(app1) + 2) + app1 + jpeg[2:]


def url(path):
    import uno
    return uno.systemPathToFileUrl(str(path))


def check_pictures(office, workdir, checks, result):
    for count in (10, 100):
        pictures = write_pictures(office, workdir / ("anh-%d" % count), count)
        target = workdir / ("tu-anh-%d.pdf" % count)
        frame, _data = open_viewer(office, workdir / "samples" / "hop-dong-6.pdf")
        ok = office.dispatch(frame, ".uno:HSTPdfCreateFromImages", signing_props(
            URLs=tuple(url(p) for p in pictures), TargetURL=url(target))).Result
        assert ok, count
        rc, pages, _sizes, out = pdfinfo(target)
        assert rc == 0 and pages == count, out
        qpdf_check(target, checks, "pictures_%d" % count)
        checks["pictures_%d" % count] = pages
        frame.close(True)
    # a phone photo turned by EXIF: portrait page, the mark of the stored top-left corner at the top right
    photo = workdir / "anh-10" / "anh-1.jpg"
    turned = workdir / "dien-thoai.jpg"
    turned.write_bytes(exif_orientation(photo.read_bytes(), 6))
    target = workdir / "dien-thoai.pdf"
    frame, _data = open_viewer(office, workdir / "samples" / "hop-dong-6.pdf")
    assert office.dispatch(frame, ".uno:HSTPdfCreateFromImages",
                           signing_props(URLs=(url(turned),), TargetURL=url(target))).Result
    frame.close(True)
    _rc, _pages, sizes, out = pdfinfo(target)
    assert sizes[0][1] > sizes[0][0], out
    assert ink_at(target, 0.75, 0.25) and not ink_at(target, 0.25, 0.75)
    checks["exif_6"] = sizes[0]
    result["exif_6_page"] = sizes[0]


def check_page_changes(office, workdir, checks, result):
    source = workdir / "samples" / "hop-dong-6.pdf"
    target = workdir / "sua-trang.pdf"
    shutil.copy(source, target)
    frame, data = open_viewer(office, target)
    assert data["PageCount"] == 6, data

    def run(command, **args):
        value = office.dispatch(frame, command, signing_props(**args)).Result
        assert value, (command, args)

    run(".uno:HSTPdfDeletePages", Pages=(2, 4))  # 4 pages left: old 1 3 5 6
    run(".uno:HSTPdfMovePages", Pages=(1,), Before=5)  # old 3 5 6 1
    run(".uno:HSTPdfRotatePages", Pages=(1,), Turns=1)
    run(".uno:HSTPdfInsertBlankPage", Before=1)  # blank first: 5 pages
    pictures = sorted((workdir / "anh-10").glob("anh-*.jpg"))[:2]
    run(".uno:HSTPdfInsertImages", URLs=tuple(url(p) for p in pictures), Page=5, Position="after",
        PageSize="page")  # 7 pages
    run(".uno:HSTPdfInsertImages", URLs=(url(pictures[0]),), Page=1, Position="replace")  # still 7
    state = info(office, frame)
    assert state["PageCount"] == 7 and state["Modified"] and state["CanUndo"], state
    run(".uno:HSTPdfUndo")
    run(".uno:HSTPdfRedo")
    before = target.read_bytes()
    run(".uno:HSTPdfSave", Overwrite=True)
    state = info(office, frame)
    assert not state["Modified"], state
    assert target.read_bytes() != before
    rc, pages, sizes, out = pdfinfo(target)
    assert rc == 0 and pages == 7, out
    assert sizes[1][2] == 90, out  # old page 3, turned once
    assert sizes[5][:2] == sizes[6][:2] == sizes[4][:2], out  # pictures on pages "like the selected page"
    qpdf_check(target, checks, "save")
    checks["save_pages"] = pages
    result["saved_sizes"] = sizes
    leftovers = [p.name for p in workdir.iterdir() if p.suffix in (".odg", ".tmp") or p.name.startswith("lu")]
    assert not leftovers, leftovers

    extracted = workdir / "trich.pdf"
    run(".uno:HSTPdfExtractPages", Pages=(2, 3), TargetURL=url(extracted))
    rc, pages, _sizes, out = pdfinfo(extracted)
    assert rc == 0 and pages == 2, out
    checks["extract"] = pages
    frame.close(True)


def check_encrypted(office, workdir, checks, b64=None):
    """An AES-256 file with the user password "mo": after a page change and Save it still needs it."""
    import base64
    sample = workdir / "mat-khau.pdf"
    try:
        if b64:
            sample.write_bytes(base64.b64decode(Path(b64).read_text()))
        else:
            import pdf_encrypted_samples
            pdf_encrypted_samples.make("user-password", sample)
    except Exception as error:  # pikepdf missing and no sample given
        checks["encrypted"] = "skipped: %s" % error
        return
    import uno
    from com.sun.star.beans import PropertyValue
    props = []
    for name, value in (("Password", pdf_encrypted_samples_user()), ("HSTPdfOpenInViewer", True)):
        prop = PropertyValue()
        prop.Name, prop.Value = name, value
        props.append(prop)
    component = office.desktop().loadComponentFromURL(uno.systemPathToFileUrl(str(sample)), "_blank", 0,
                                                       tuple(props))
    assert component is not None, "the encrypted sample did not open"
    frame = component.getFrame()
    assert office.dispatch(frame, ".uno:HSTPdfInsertBlankPage", signing_props(Before=2)).Result
    assert office.dispatch(frame, ".uno:HSTPdfSave", signing_props(Overwrite=True)).Result
    frame.close(True)
    rc, _pages, _sizes, _out = pdfinfo(sample)
    assert rc != 0, "the saved file opened without its password"
    rc, pages, _sizes, out = pdfinfo(sample, "mo")
    assert rc == 0 and pages == 2, out
    assert " ".join(out.split()).find("Encrypted: yes") >= 0, out
    qpdf_check_password(sample, checks)
    checks["encrypted"] = "kept, user password still needed"


def pdf_encrypted_samples_user():
    return "mo"


def qpdf_check_password(path, checks):
    if shutil.which("qpdf"):
        run = subprocess.run(["qpdf", "--password=mo", "--check", str(path)], capture_output=True, text=True)
        assert run.returncode in (0, 3), run.stdout + run.stderr
        checks["encrypted_qpdf"] = "ok"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--instdir", default="/opt/hst-office1.0")
    ap.add_argument("--workdir", type=Path, required=True)
    ap.add_argument("--display", default=":97")
    ap.add_argument("--port", type=int, default=2093)
    ap.add_argument("--encrypted-b64", help="hst-encrypted-user-password.pdf.b64 of the signing tests (instead of"
                                            " making it with pikepdf)")
    args = ap.parse_args()
    for tool in ("pdfinfo", "pdftoppm"):
        if not shutil.which(tool):
            print("BLOCKED: missing %s (poppler-utils)" % tool)
            return 2
    workdir = args.workdir.resolve()
    shutil.rmtree(workdir, ignore_errors=True)
    workdir.mkdir(parents=True)
    hst_gui.setup_uno(args.instdir)
    pdf_samples.make(args.instdir, workdir / "samples" / "hop-dong-6.pdf", 6)
    if os.geteuid() == 0:
        subprocess.run(["chown", "-R", hst_gui.BUILD_USER, str(workdir)], check=True)
    office = hst_gui.Office(args.instdir, str(workdir / "office"), args.port, display=args.display,
                            config=[("/org.openoffice.Office.Common/Misc", "DocumentTabs", "false")])
    checks, result = {}, {}
    office.start()
    try:
        check_pictures(office, workdir, checks, result)
        check_page_changes(office, workdir, checks, result)
        check_encrypted(office, workdir, checks, args.encrypted_b64)
    finally:
        office.stop()
        result["checks"] = checks
        (workdir / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(checks, ensure_ascii=False))
    print("PASS: %d checks" % len(checks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
