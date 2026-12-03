# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""PrintWindow of each visible top-level window of the given processes, for check-hang-diagnostics.py. One BMP
per window, named by index and window class only: the window title is never read or written.

  hang_diagnostics_shot.py <out folder> <pid,pid,...>
"""
import ctypes
import os
import struct
import sys
from ctypes import wintypes as wt

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
PW_RENDERFULLCONTENT = 0x2
DIB_RGB_COLORS = 0
SRCCOPY = 0x00CC0020
WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wt.DWORD), ("biWidth", ctypes.c_long), ("biHeight", ctypes.c_long),
                ("biPlanes", wt.WORD), ("biBitCount", wt.WORD), ("biCompression", wt.DWORD),
                ("biSizeImage", wt.DWORD), ("biXPelsPerMeter", ctypes.c_long), ("biYPelsPerMeter", ctypes.c_long),
                ("biClrUsed", wt.DWORD), ("biClrImportant", wt.DWORD)]


def windows_of(pids):
    found = []

    def visit(hwnd, _param):
        pid = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value in pids and user32.IsWindowVisible(hwnd):
            found.append(hwnd)
        return True

    user32.EnumWindows(WNDENUMPROC(visit), 0)
    return found


def class_name(hwnd):
    buffer = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buffer, 256)
    return "".join(ch for ch in buffer.value if ch.isalnum()) or "window"


def capture(hwnd, path):
    rect = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    width, height = rect.right - rect.left, rect.bottom - rect.top
    if width <= 0 or height <= 0:
        return None
    screen = user32.GetDC(None)
    memory = gdi32.CreateCompatibleDC(screen)
    bitmap = gdi32.CreateCompatibleBitmap(screen, width, height)
    gdi32.SelectObject(memory, bitmap)
    ok = user32.PrintWindow(hwnd, memory, PW_RENDERFULLCONTENT)
    info = BITMAPINFOHEADER(ctypes.sizeof(BITMAPINFOHEADER), width, -height, 1, 32, 0, 0, 0, 0, 0, 0)
    pixels = ctypes.create_string_buffer(width * height * 4)
    gdi32.GetDIBits(memory, bitmap, 0, height, pixels, ctypes.byref(info), DIB_RGB_COLORS)
    gdi32.DeleteObject(bitmap)
    gdi32.DeleteDC(memory)
    user32.ReleaseDC(None, screen)
    header = struct.pack("<2sIHHI", b"BM", 14 + 40 + width * height * 4, 0, 0, 54)
    with open(path, "wb") as handle:
        handle.write(header + bytes(info) + pixels.raw)
    return {"ok": bool(ok), "width": width, "height": height}


def main():
    out = sys.argv[1]
    pids = {int(p) for p in sys.argv[2].split(",") if p.strip()}
    os.makedirs(out, exist_ok=True)
    report = []
    for index, hwnd in enumerate(windows_of(pids), 1):
        name = "win-%02d-%s.bmp" % (index, class_name(hwnd))
        result = capture(hwnd, os.path.join(out, name))
        report.append({"file": name, "capture": result})
    with open(os.path.join(out, "shots.txt"), "w", encoding="ascii") as handle:
        handle.write(repr(report) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
