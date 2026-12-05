# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""A plain GDI print job that can imitate, one at a time, what LibreOffice does around each page.

  python gdi_print_pattern_probe.py --printer NAME --pages 30 --variant plain|resetdc|docprops|ic|all [--lines 45]

Per page every variant draws the same text with ExtTextOutW. Extra work per page, before StartPage:
  plain     nothing (what an ordinary GDI application does)
  resetdc   ResetDCW with the unchanged DEVMODE
  docprops  DocumentPropertiesW(DM_IN_BUFFER|DM_OUT_BUFFER) validation of the unchanged DEVMODE
  ic        CreateICW + DeleteDC of an information context
  all       docprops + ic + resetdc
Prints one line per page with the milliseconds spent in each call, then totals.
"""
import argparse
import ctypes
import ctypes.wintypes as wt
import time

gdi = ctypes.WinDLL("gdi32", use_last_error=True)
spl = ctypes.WinDLL("winspool.drv", use_last_error=True)
gdi.CreateDCW.restype = gdi.CreateICW.restype = wt.HDC
gdi.CreateDCW.argtypes = gdi.CreateICW.argtypes = [wt.LPCWSTR, wt.LPCWSTR, wt.LPCWSTR, ctypes.c_void_p]
gdi.ResetDCW.restype = wt.HDC
gdi.ResetDCW.argtypes = [wt.HDC, ctypes.c_void_p]
gdi.StartDocW.argtypes = [wt.HDC, ctypes.c_void_p]
for fn in (gdi.StartPage, gdi.EndPage, gdi.EndDoc, gdi.DeleteDC):
    fn.argtypes = [wt.HDC]
gdi.ExtTextOutW.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int, wt.UINT, ctypes.c_void_p, wt.LPCWSTR, wt.UINT,
                            ctypes.c_void_p]
gdi.CreateFontW.restype = wt.HANDLE
gdi.SelectObject.argtypes = [wt.HDC, wt.HANDLE]
gdi.SelectObject.restype = wt.HANDLE
gdi.GetDeviceCaps.argtypes = [wt.HDC, ctypes.c_int]
gdi.StretchDIBits.argtypes = [wt.HDC] + [ctypes.c_int] * 8 + [ctypes.c_void_p, ctypes.c_void_p, wt.UINT, wt.DWORD]


def page_bitmap(dpi):
    """A4 page, 24 bit, white with dark text-like rows; returns (BITMAPINFOHEADER bytes, pixels, width, height)."""
    width, height = round(8.27 * dpi), round(11.69 * dpi)
    stride = (width * 3 + 3) & ~3
    white, ink = b"\xff" * stride, (b"\x20\x20\x20" * 3 + b"\xff\xff\xff" * 2) * (stride // 15 + 1)
    rows = [ink[:stride] if (y // 6) % 5 == 0 and dpi // 2 < y < height - dpi // 2 else white for y in range(height)]
    header = (40).to_bytes(4, "little") + width.to_bytes(4, "little") + height.to_bytes(4, "little") \
        + (1).to_bytes(2, "little") + (24).to_bytes(2, "little") + bytes(24)
    return ctypes.create_string_buffer(header, 40), ctypes.create_string_buffer(b"".join(rows)), width, height
spl.OpenPrinterW.argtypes = [wt.LPCWSTR, ctypes.POINTER(wt.HANDLE), ctypes.c_void_p]
spl.DocumentPropertiesW.argtypes = [wt.HWND, wt.HANDLE, wt.LPCWSTR, ctypes.c_void_p, ctypes.c_void_p, wt.DWORD]
spl.DocumentPropertiesW.restype = wt.LONG
spl.ClosePrinter.argtypes = [wt.HANDLE]


class DocInfo(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_int), ("name", wt.LPCWSTR), ("output", wt.LPCWSTR), ("datatype", wt.LPCWSTR),
                ("type", wt.DWORD)]


def timed(store, key, call, *args):
    start = time.perf_counter()
    result = call(*args)
    store[key] = store.get(key, 0.0) + (time.perf_counter() - start) * 1000
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--printer", required=True)
    parser.add_argument("--pages", type=int, default=30)
    parser.add_argument("--lines", type=int, default=45)
    parser.add_argument("--bitmap-dpi", type=int, default=0,
                        help="draw each page as one A4 bitmap of this resolution (as a PDF viewer that rasterises)")
    parser.add_argument("--variant", default="plain", choices=["plain", "resetdc", "docprops", "ic", "all"])
    args = parser.parse_args()
    extra = {"plain": (), "resetdc": ("resetdc",), "docprops": ("docprops",), "ic": ("ic",),
             "all": ("docprops", "ic", "resetdc")}[args.variant]

    printer = wt.HANDLE()
    if not spl.OpenPrinterW(args.printer, ctypes.byref(printer), None):
        raise OSError(ctypes.get_last_error(), "OpenPrinterW")
    size = spl.DocumentPropertiesW(None, printer, args.printer, None, None, 0)
    devmode = ctypes.create_string_buffer(size + 64)
    spl.DocumentPropertiesW(None, printer, args.printer, devmode, None, 2)  # DM_OUT_BUFFER

    wall = time.perf_counter()
    total = {}
    dc = timed(total, "CreateDCW", gdi.CreateDCW, "WINSPOOL", args.printer, None, devmode)
    info = DocInfo(ctypes.sizeof(DocInfo), "gdi pattern probe " + args.variant, None, None, 0)
    if timed(total, "StartDocW", gdi.StartDocW, dc, ctypes.byref(info)) <= 0:
        raise OSError(ctypes.get_last_error(), "StartDocW")
    for page in range(1, args.pages + 1):
        row = {}
        began = time.perf_counter()
        if "docprops" in extra:
            out = ctypes.create_string_buffer(size + 64)
            timed(row, "DocumentPropertiesW", spl.DocumentPropertiesW, None, printer, args.printer, out, devmode, 10)
        if "ic" in extra:
            ic = timed(row, "CreateICW", gdi.CreateICW, "WINSPOOL", args.printer, None, devmode)
            timed(row, "DeleteDC(ic)", gdi.DeleteDC, ic)
        if "resetdc" in extra:
            timed(row, "ResetDCW", gdi.ResetDCW, dc, devmode)
        timed(row, "StartPage", gdi.StartPage, dc)
        dpi = gdi.GetDeviceCaps(dc, 90)
        if args.bitmap_dpi:
            if page == 1:
                bitmap = page_bitmap(args.bitmap_dpi)
            timed(row, "StretchDIBits", gdi.StretchDIBits, dc, 0, 0, gdi.GetDeviceCaps(dc, 8),
                  gdi.GetDeviceCaps(dc, 10), 0, 0, bitmap[2], bitmap[3], bitmap[1], bitmap[0], 0, 0x00CC0020)
        font = gdi.CreateFontW(-int(11 * dpi / 72), 0, 0, 0, 400, 0, 0, 0, 0, 0, 0, 0, 0, "Times New Roman")
        old = gdi.SelectObject(dc, font)
        for line in range(args.lines):
            text = f"Page {page} line {line} alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu"
            timed(row, "ExtTextOutW", gdi.ExtTextOutW, dc, dpi, dpi + line * int(dpi * 0.2), 0, None, text,
                  len(text), None)
        gdi.SelectObject(dc, old)
        timed(row, "EndPage", gdi.EndPage, dc)
        row["page_total"] = (time.perf_counter() - began) * 1000
        for key, value in row.items():
            total[key] = total.get(key, 0.0) + value
        print(f"page {page:3d} " + " ".join(f"{k}={v:.1f}" for k, v in row.items()), flush=True)
    timed(total, "EndDoc", gdi.EndDoc, dc)
    gdi.DeleteDC(dc)
    spl.ClosePrinter(printer)
    print(f"TOTAL variant={args.variant} pages={args.pages} wall_s={time.perf_counter() - wall:.2f} "
          + " ".join(f"{k}={v:.0f}ms" for k, v in total.items()), flush=True)


if __name__ == "__main__":
    main()
