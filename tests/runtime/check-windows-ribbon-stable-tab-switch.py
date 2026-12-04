#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""A document tab switch keeps the ribbon, on an INSTALLED HST Office (Windows).

The Windows counterpart of check-ribbon-stable-tab-switch.py (same documents and judgement,
ribbon_stable_tab_switch_common.py): two 50-page Writer documents (A bold 14 pt, B regular 11 pt) are tabs of one
maximized HST Writer window; A shows the ribbon tab "Chèn", then "Trang đầu". Every Ctrl+Alt+. / Ctrl+Alt+, switch
(SendInput, only into a verified office window) must keep the selected ribbon tab, show the Bold state of the new
document, show the new document within --budget-ms of the key press and show no picture in between that is neither
the old nor the new one, in the title bar, the ribbon or the document (Desktop Duplication: every presented frame).
Then the "+" of that window, on "Chèn": the new Writer document is a tab there, on "Chèn".
Then the HST Office window with Writer A, Writer B and Sheets C as tabs: Sheets shows its own ribbon.
Ribbon state is read through MSAA (windows-msaa-ribbon.ps1).

Usage: "<install>\\program\\python.exe" tests/runtime/check-windows-ribbon-stable-tab-switch.py --install DIR
--out DIR [--port 2171] [--switches 8] [--budget-ms 50] [--appearance light|dark]. Evidence: <out>/results.json,
<out>/switches.jsonl, screenshots. Exit 1 on any FAIL.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ribbon_stable_tab_switch_common as common  # noqa: E402
import screen_dxgi_win as dx  # noqa: E402
import uno_main_thread_load as mainload  # noqa: E402
import windows_gui as wg  # noqa: E402

MSAA = os.path.join(HERE, "windows-msaa-ribbon.ps1")
VK_CONTROL, VK_MENU, VK_PERIOD, VK_COMMA = 0x11, 0x12, 0xBE, 0xBC
COLS, ROWS = 16, 18  # patch grid over the whole office window


class Office(wg.WinOffice):
    def set_config(self, node, name, value):
        access = self.service("com.sun.star.configuration.ConfigurationProvider").createInstanceWithArguments(
            "com.sun.star.configuration.ConfigurationUpdateAccess", (common.prop("nodepath", node),))
        access.setPropertyValue(name, value)
        access.commitChanges()


def msaa(office, *args):
    """windows-msaa-ribbon.ps1 on the shown office window only (other windows of the office have ribbons too)."""
    hwnd = shown_hwnd(office)
    where = ["-Hwnd", str(hwnd)] if hwnd else ["-OfficePid", str(office.bin_pids_of_profile()[0])]
    out = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", MSAA, *args, *where],
                         capture_output=True, timeout=180, check=False)
    return out.stdout.decode("utf-8", "replace")


def ribbon_state(office):
    """(selected ribbon tab names, shown ribbon tab names, Bold pressed or None) of the shown window."""
    tabs, selected = [], []
    for line in msaa(office, "-Action", "dump").splitlines():
        if line.startswith("TABS "):
            for item in line[5:].split(" | "):
                name, _, state = item.rpartition("[0x")
                if name:
                    tabs.append(name)
                    if int(state.rstrip("]"), 16) & 0x2:
                        selected.append(name)
    bold = None
    for line in msaa(office, "-Action", "state", "-Name", common.BOLD).splitlines():
        values = line.split()[1:] if line.startswith("STATE") else []
        if values:
            bold = bool(int(values[0], 16) & (0x8 | 0x10))  # PRESSED or CHECKED
    # the ribbon's tab row is the window's top row: the document tab strip below it has page tabs too
    top = wg.window_rect(shown_hwnd(office))[1]
    rects = [line.split(" ", 5) for line in msaa(office, "-Action", "rects").splitlines() if line.startswith("RECT ")]
    row = {r[5] for r in rects if len(r) == 6 and int(r[3]) > 0 and int(r[2]) < top + 70}
    return [s for s in selected if s in row], [t for t in tabs if t in row], bold


def views(patches, window, document_top, document_bottom):
    """Patch numbers of the ribbon and tab strip (from the client top, left 60 %: the banner on the right animates) and
    of the document."""
    left, top, right, _bottom = window
    ribbon, document = [], []
    for n, (x, y) in enumerate(patches.points):
        if top <= y < document_top and x < left + (right - left) * 0.6:
            ribbon.append(n)
        elif document_top <= y < document_bottom:
            document.append(n)
    return (patches, ribbon, 0), (patches, document, 0)


class Recorder:
    """Every presented frame of the office window: frames [(time, [grab])]."""

    def __init__(self, patches):
        import threading
        self.patches, self.frames, self.stop = patches, [], threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)

    def run(self):
        while not self.stop.is_set():
            grab = self.patches.grab()
            self.frames.append((time.perf_counter(), [grab]))

    def __enter__(self):
        self.thread.start()
        time.sleep(0.5)
        return self

    def __exit__(self, *exc):
        self.stop.set()
        self.thread.join(10)


def shown_hwnd(office):
    frame = office.desktop.getCurrentFrame()
    return wg.hwnd_of(frame.Title) if frame else None


def press(office, comma):
    hwnd = shown_hwnd(office)
    if wg.user32.GetForegroundWindow() != hwnd:
        wg.foreground(hwnd)
        time.sleep(0.3)
    start = time.perf_counter()
    wg.chord(VK_CONTROL, VK_MENU, VK_COMMA if comma else VK_PERIOD, target=hwnd, front=False)
    return start


def run_switches(office, args, check, label, count, documents, ribbon_tab, patches_views, log, timing, comma=True):
    """A timing pass samples every presented frame and reads no ribbon state (an MSAA walk keeps the office's main
    thread busy, which would delay the next switch); a state pass reads the ribbon after each switch, then lets the
    office settle."""
    patches, ribbon, document = patches_views
    rows = []
    recorder = Recorder(patches) if timing else None
    if recorder:
        recorder.__enter__()
    try:
        for k in range(count):
            before = office.desktop.getCurrentFrame().Title
            start = press(office, comma and k % 2 == 1)  # Ctrl+Alt+. only: around the strip
            time.sleep(1.5)
            after = office.desktop.getCurrentFrame().Title
            row = dict(scenario=label, pass_="timing" if timing else "state", ribbon_tab=ribbon_tab, before=before,
                       after=after)
            if recorder:
                row.update(common.analyse(recorder.frames, ribbon, document, start, start + 1.4) or {})
                checks = common.timing_checks(row, args.budget_ms if ribbon_tab else None)
            else:
                if k == 0:  # the picture shows which ribbon tab is selected, whatever MSAA reports
                    wg.screenshot(os.path.join(args.out, "%s-%s-first-switch-%s.png"
                                               % (args.appearance, label, ribbon_tab or "office")), cursor=False)
                selected, tabs, bold = ribbon_state(office)
                if k == 0 and ribbon_tab and selected != [ribbon_tab]:
                    time.sleep(1)  # read again: an accessible tree that has not caught up yet
                    row["selected_first_read"] = selected
                    selected, tabs, bold = ribbon_state(office)
                row.update(selected=selected, tabs=tabs, bold=bold)
                time.sleep(1.5)
                if ribbon_tab:
                    checks = common.same_module_checks(before, after, selected, bold, ribbon_tab, documents)
                else:
                    checks = [("ribbon of the shown application", (common.SHEETS_ONLY in tabs) == ("xlsx" in after),
                               "%s: %s" % (after, tabs[:12]))]
            for name, ok, detail in checks:
                check("[%s %s %s] %s" % (args.appearance, label, row["pass_"], name), ok, detail)
            log.write(json.dumps(row, ensure_ascii=False) + "\n")
            log.flush()
            rows.append(row)
    finally:
        if recorder:
            recorder.__exit__()
    return rows


def screen_rows(left, top, width, height):
    """BGRA bytes of a screen rectangle (BitBlt from the screen into a top-down 32-bit DIB)."""
    import ctypes
    from ctypes import wintypes
    gdi, user32 = ctypes.windll.gdi32, ctypes.windll.user32
    user32.GetDC.restype = gdi.CreateCompatibleDC.restype = gdi.CreateCompatibleBitmap.restype = ctypes.c_void_p
    gdi.SelectObject.restype = ctypes.c_void_p
    gdi.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
    gdi.CreateCompatibleBitmap.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    gdi.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    gdi.BitBlt.argtypes = [ctypes.c_void_p] + [ctypes.c_int] * 4 + [ctypes.c_void_p, ctypes.c_int, ctypes.c_int,
                                                                     wintypes.DWORD]
    gdi.GetDIBits.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT, wintypes.UINT, ctypes.c_void_p,
                              ctypes.c_void_p, wintypes.UINT]
    gdi.DeleteObject.argtypes = gdi.DeleteDC.argtypes = [ctypes.c_void_p]
    user32.ReleaseDC.argtypes = [ctypes.c_void_p, ctypes.c_void_p]

    class Header(ctypes.Structure):
        _fields_ = [("biSize", wintypes.DWORD), ("biWidth", ctypes.c_long), ("biHeight", ctypes.c_long),
                    ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                    ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", ctypes.c_long),
                    ("biYPelsPerMeter", ctypes.c_long), ("biClrUsed", wintypes.DWORD),
                    ("biClrImportant", wintypes.DWORD)]

    screen = user32.GetDC(None)
    memory = gdi.CreateCompatibleDC(screen)
    bitmap = gdi.CreateCompatibleBitmap(screen, width, height)
    old = gdi.SelectObject(memory, bitmap)
    try:
        gdi.BitBlt(memory, 0, 0, width, height, screen, left, top, 0x00CC0020)  # SRCCOPY
        header = Header(ctypes.sizeof(Header), width, -height, 1, 32, 0, 0, 0, 0, 0, 0)
        buffer = ctypes.create_string_buffer(width * height * 4)
        gdi.GetDIBits(memory, bitmap, 0, height, buffer, ctypes.byref(header), 0)
        return buffer.raw
    finally:
        gdi.SelectObject(memory, old)
        gdi.DeleteObject(bitmap)
        gdi.DeleteDC(memory)
        user32.ReleaseDC(None, screen)


def plus_point(office):
    """Screen point of the "+" of the shown window's tab strip, or None: the right-most drawing on the strip (on each
    row under its top, the first pixel from the right that differs from that row's background)."""
    hwnd = shown_hwnd(office)
    left, _top, right, _bottom = wg.window_rect(hwnd)
    left = max(left, 0)
    scale = dpi_scale(hwnd)
    strip = strip_top(office)
    if strip is None:
        return None
    # the left 60 %: a few tabs end well before it, and the banner on the right may reach down to the strip
    top, height, width = strip + int(4 * scale), int(16 * scale), int((right - left) * 0.6)
    data = screen_rows(left, top, width, height)
    best = None
    for row in range(height):
        line = data[row * width * 4:(row + 1) * width * 4]
        background = line[-4:]
        for x in range(width - 2, 0, -1):
            pixel = line[x * 4:x * 4 + 3]
            if any(abs(a - b) > 40 for a, b in zip(pixel, background[:3])):
                if best is None or x > best[0]:
                    best = (x, row)
                break
    if best is None:
        return None
    return left + best[0] - int(5 * scale), top + best[1]


def new_tab_from_plus(office, check, out, appearance):
    """The "+" of a window showing the ribbon tab Chèn: its new Writer document is a tab of that window, on Chèn."""
    before = office.desktop.getCurrentFrame().Title
    hwnd = shown_hwnd(office)
    check("plus: ribbon tab %s selected" % common.INSERT,
          msaa(office, "-Action", "select-tab", "-Name", common.INSERT).startswith("OK"))
    office.desktop.getCurrentFrame().getComponentWindow().setFocus()
    time.sleep(1.5)
    point = plus_point(office)
    check("plus: the + of the tab strip found", point is not None, repr(point))
    if point is None:
        return
    wg.click(*point)
    time.sleep(1)
    wg.keys("down", "enter", target=hwnd, front=False)  # the first entry: a new Writer document
    time.sleep(8)
    after = office.desktop.getCurrentFrame().Title

    def writer_windows():  # every tab has its own top-level window; the tabs not shown are hidden
        return sorted(title for _h, _c, title, _r in wg.office_windows() if title.endswith("HST Writer"))
    shown, deadline = writer_windows(), time.time() + 10
    while shown != [after] and time.time() < deadline:
        time.sleep(0.5)
        shown = writer_windows()
    check("plus: a new Writer document is the shown tab of the same window",
          after != before and "Writer" in after and shown == [after], "%s -> %s, shown %s" % (before, after, shown))
    placement = window_placement(shown_hwnd(office))
    area = work_area()
    rect = placement["rect"]
    check("plus: the new tab window is maximized like the tab it comes from and covers the work area",
          placement["zoomed"] and rect[0] <= area[0] and rect[1] <= area[1] and rect[2] >= area[2]
          and rect[3] >= area[3], "%s, work area %s" % (placement, area))
    wg.screenshot(os.path.join(out, "%s-writer-plus-new-tab.png" % appearance), cursor=False)
    selected = ribbon_state(office)[0]
    if selected != [common.INSERT]:
        time.sleep(2)
        selected = ribbon_state(office)[0]
    check("plus: the new tab shows the ribbon tab %s" % common.INSERT, selected == [common.INSERT],
          "%s: %s" % (after, selected))


def window_placement(hwnd):
    """IsZoomed, the show command and the normal place (GetWindowPlacement) and the frame rectangle of `hwnd`."""
    import ctypes
    from ctypes import wintypes

    class Placement(ctypes.Structure):
        _fields_ = [("length", wintypes.UINT), ("flags", wintypes.UINT), ("showCmd", wintypes.UINT),
                    ("ptMinPosition", wintypes.POINT), ("ptMaxPosition", wintypes.POINT),
                    ("rcNormalPosition", wintypes.RECT)]
    user32 = ctypes.windll.user32
    placement = Placement()
    placement.length = ctypes.sizeof(Placement)
    user32.GetWindowPlacement(ctypes.c_void_p(hwnd), ctypes.byref(placement))
    normal = placement.rcNormalPosition
    return {"zoomed": bool(user32.IsZoomed(ctypes.c_void_p(hwnd))), "showCmd": placement.showCmd,
            "normal": (normal.left, normal.top, normal.right, normal.bottom), "rect": tuple(wg.window_rect(hwnd))}


def work_area():
    """The work area of the primary screen (the screen without the taskbar)."""
    import ctypes
    from ctypes import wintypes
    rect = wintypes.RECT()
    ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)  # SPI_GETWORKAREA
    return (rect.left, rect.top, rect.right, rect.bottom)


def dpi_scale(hwnd):
    import ctypes
    return (ctypes.windll.user32.GetDpiForWindow(ctypes.c_void_p(hwnd)) or 96) / 96.0


def strip_top(office):
    """Screen y of the shown window's document tab strip: the first row, below the ribbon tabs, with a run of saturated
    colour of 30 pt or more in the left 60 % of the window (the accent line over the selected document tab: blue in
    Writer, green in Sheets). Neither UNO nor the layout manager gives it: the component window's position is
    relative to an inner parent and the status bar is not a layout manager element."""
    hwnd = shown_hwnd(office)
    left, _top, right, _bottom = wg.window_rect(hwnd)
    scale = dpi_scale(hwnd)
    top = wg.client_origin(hwnd)[1] + int(80 * scale)
    width, height, needed = int((right - left) * 0.6), int(320 * scale), int(30 * scale)
    data = screen_rows(max(left, 0), top, width, height)
    for row in range(height):
        run = 0
        for x in range(width):
            pixel = data[(row * width + x) * 4:(row * width + x) * 4 + 3]
            run = run + 1 if max(pixel) - min(pixel) > 90 and max(pixel) > 120 else 0
            if run >= needed:
                return top + row
    return None


def document_top(office):
    """Screen y of the top of the shown frame's document area (rulers included): right under the tab strip."""
    found = strip_top(office)
    return None if found is None else found + int(28 * dpi_scale(shown_hwnd(office)))


def window_views(office, patches):
    """Views for the shown, maximized office window: the ribbon from below the caption (Windows draws the caption and
    fades its colours on activation) down to the document's top, which includes the tab strip, and the document."""
    hwnd = shown_hwnd(office)
    left, top, right, bottom = wg.window_rect(hwnd)
    client_top = wg.client_origin(hwnd)[1]
    top_of_document = document_top(office)
    if top_of_document is None:
        raise RuntimeError("the document tab strip was not found on the screen")
    frame = office.desktop.getCurrentFrame()
    return views(patches, (left, client_top, right, bottom), top_of_document,
                 top_of_document + frame.getComponentWindow().getPosSize().Height - 60)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--install", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--port", type=int, default=2171)
    parser.add_argument("--switches", type=int, default=8)
    parser.add_argument("--budget-ms", type=int, default=50)
    parser.add_argument("--appearance", default="light", choices=("light", "dark"))
    args = parser.parse_args()
    out = os.path.abspath(args.out)
    folder = os.path.join(out, "docs")
    os.makedirs(folder, exist_ok=True)
    check = wg.Results(out, "ribbon-stable-tab-switch")
    office = Office(args.install, os.path.join(out, "profile"), args.port, os.path.join(out, "log"))
    log = open(os.path.join(out, "switches.jsonl"), "a", encoding="utf-8")
    patches = None
    try:
        office.start(fresh=True)
        wg.dismiss_startup(office, os.path.join(out, "startup.png"), timeout=30, settle=5)
        office.set_config("/org.openoffice.Office.Common/Appearance", "ApplicationAppearance",
                          2 if args.appearance == "dark" else 1)
        office.set_config(common.MISC, "DocumentTabsWriter", True)
        # the tip of the day opens over the first document of a fresh profile and stays on tab A
        office.set_config(common.MISC, "ShowTipOfTheDay", False)
        desktop = office.desktop
        a = common.make_writer(desktop, os.path.join(folder, "tai-lieu-A.docx"), "Tài liệu A", True, 14.0)
        b = common.make_writer(desktop, os.path.join(folder, "tai-lieu-B.docx"), "Tài liệu B", False, 11.0)
        c = common.make_calc(desktop, os.path.join(folder, "bang-tinh-C.xlsx"))
        for url in (a, b):  # as from Explorer: one HST Writer window, two tabs
            mainload.load(office.desktop, url, Referer="private:OpenEvent")
            time.sleep(4)
        frame = office.desktop.getCurrentFrame()
        frame.getContainerWindow().IsMaximized = True
        time.sleep(2)
        wg.foreground(shown_hwnd(office))
        time.sleep(1)
        documents = {}
        for _ in range(2):
            title = office.desktop.getCurrentFrame().Title
            documents[title] = "A.docx" in title
            press(office, False)
            time.sleep(2)
        check("two Writer documents are tabs of one window", len(documents) == 2, sorted(documents))
        patches = dx.DxgiPatches(wg.window_rect(shown_hwnd(office)), cols=COLS, rows=ROWS, size=10)
        ribbon, document = window_views(office, patches)
        for ribbon_tab in (common.INSERT, common.HOME):
            if "A.docx" not in office.desktop.getCurrentFrame().Title:
                press(office, False)
                time.sleep(2)
            check("ribbon tab %s selected in A" % ribbon_tab,
                  msaa(office, "-Action", "select-tab", "-Name", ribbon_tab).startswith("OK"))
            # MSAA's selection takes the focus into the ribbon; a user's click on a ribbon tab leaves it in the document
            office.desktop.getCurrentFrame().getComponentWindow().setFocus()
            time.sleep(1.5)
            wg.screenshot(os.path.join(out, "%s-writer-A-%s.png" % (args.appearance, len(documents))))
            for timing in (False, True):
                run_switches(office, args, check, "writer", args.switches, documents, ribbon_tab,
                             (patches, ribbon, document), log, timing)
        wg.screenshot(os.path.join(out, "%s-writer-after.png" % args.appearance))
        new_tab_from_plus(office, check, out, args.appearance)
        # from the HST Office window (the Start Center of the start): copies of A and B, and Sheets C
        frames = office.desktop.getFrames()
        start = next((frames.getByIndex(i) for i in range(frames.getCount())
                      if ".docx" not in frames.getByIndex(i).Title), None)
        check("an HST Office window (Start Center) is open", start is not None)
        start.activate()
        wg.foreground(wg.hwnd_of(start.Title))
        time.sleep(2)
        for name in ("A", "B"):
            shutil.copy(os.path.join(folder, "tai-lieu-%s.docx" % name), os.path.join(folder, "van-phong-%s.docx" % name))
        import uno
        for url in [uno.systemPathToFileUrl(os.path.join(folder, "van-phong-%s.docx" % n)) for n in "AB"] + [c]:
            mainload.load(office.desktop, url)
            time.sleep(4)
        office.desktop.getCurrentFrame().getContainerWindow().IsMaximized = True
        time.sleep(2)
        for timing in (False, True):
            run_switches(office, args, check, "office", 8, documents, None, (patches,) + window_views(office, patches),
                         log, timing, comma=False)
        wg.screenshot(os.path.join(out, "%s-office-after.png" % args.appearance))
    except Exception as error:  # noqa: BLE001 - report the harness failure as a FAIL
        check("scenario ran", False, repr(error))
    finally:
        log.close()
        office.stop()
        if patches is not None:
            patches.close()
    return check.exit_code()


if __name__ == "__main__":
    raise SystemExit(main())
