# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Measurement helpers of check-ribbon-stable-tab-switch.py (Linux, X11): ribbon work counted with gdb, the ribbon
band and the document band sampled with XGetImage while a document tab switch runs.

RibbonCounter attaches gdb to soffice.bin and counts calls of the exported functions that build, close or lay out a
ribbon (SystemWindow::SetNotebookBar, ...): a breakpoint on each prints one line and continues. The counts of one
switch are the lines between two marks. Works on release builds (dynamic symbols only), slows the office down, so
timings are taken in a separate pass without gdb.

Bands samples two rectangles of the root window as fast as the X server answers: the ribbon band (left part of the
ribbon, without the advertising banner that animates by itself) and the document band.
"""
import ctypes
import ctypes.util
import os
import subprocess
import tempfile
import threading
import time

import screen_patches_x11 as sx

# exported functions whose calls mean "the ribbon is (re)built, closed or laid out again"
REBUILD = ("SystemWindow::SetNotebookBar", "SystemWindow::CloseNotebookBar", "makeNotebookbarTabControl")
LAYOUT = ("SystemWindow::Resize", "framework::LayoutManager::doLayout")
OTHER = ("sfx2::SfxNotebookBar::StateMethod", "SfxBindings::InvalidateAll")
COUNTED = REBUILD + LAYOUT + OTHER


def _wait_for(path, timeout=120):
    deadline = time.time() + timeout
    while not os.path.exists(path):
        if time.time() > deadline:
            raise TimeoutError("no %s" % path)
        time.sleep(0.2)


class GdbSidecar:
    """Root side: gdb may attach only from root (Yama ptrace_scope 1), while the check itself runs as the build user
    under its own session bus (AT-SPI). The check asks through files in `workdir`: gdb-request (the pid),
    gdb-release; the sidecar answers with gdb-attached and gdb-released and writes gdb-counts.log."""

    def __init__(self, workdir):
        self.workdir = workdir
        for name in ("gdb-request", "gdb-attached", "gdb-release", "gdb-released"):
            if os.path.exists(os.path.join(workdir, name)):
                os.remove(os.path.join(workdir, name))

    def serve(self, child):
        """Until `child` (the check, a Popen) exits: attach on request, detach on release."""
        proc = out = None
        request, release = os.path.join(self.workdir, "gdb-request"), os.path.join(self.workdir, "gdb-release")
        try:
            while child.poll() is None:
                if proc is None and os.path.exists(request):
                    with open(request, encoding="utf-8") as handle:
                        pid = int(handle.read().strip())
                    proc, out = self._attach(pid)
                    open(os.path.join(self.workdir, "gdb-attached"), "w").close()
                elif proc is not None and os.path.exists(release):
                    self._detach(proc, out, pid)
                    proc = None
                    open(os.path.join(self.workdir, "gdb-released"), "w").close()
                time.sleep(0.2)
        finally:
            if proc is not None:
                self._detach(proc, out, pid)

    def _attach(self, pid):
        log = os.path.join(self.workdir, "gdb-counts.log")
        script = ["set pagination off", "set confirm off", "set breakpoint pending on",
                  "handle SIGPIPE nostop noprint", "handle SIGUSR1 nostop noprint", "handle SIGUSR2 nostop noprint"]
        for name in COUNTED:  # every overload of the function: one breakpoint with several locations
            script += ["break %s" % name, "commands", "silent", 'printf "HIT %s\\n"' % name, "continue", "end"]
        script.append("continue")
        handle, path = tempfile.mkstemp(suffix=".gdb", dir=self.workdir)
        with os.fdopen(handle, "w") as stream:
            stream.write("\n".join(script) + "\n")
        out = open(log, "w", encoding="utf-8")
        os.chmod(log, 0o644)
        proc = subprocess.Popen(["gdb", "-q", "-nx", "-p", str(pid), "-x", path], stdout=out,
                                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        deadline = time.time() + 120
        while time.time() < deadline and "Continuing." not in open(log, encoding="utf-8", errors="replace").read():
            time.sleep(0.5)  # attached, breakpoints resolved, inferior running again
        return proc, out

    @staticmethod
    def _detach(proc, out, pid):
        try:
            proc.send_signal(2)  # interrupt the inferior, gdb quits on its stdin EOF afterwards and detaches
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=10)
        finally:
            out.close()
        try:
            os.kill(pid, 18)  # SIGCONT: never leave the office stopped
        except ProcessLookupError:
            pass


class RibbonCounter:
    """Check side (build user): asks the sidecar to attach gdb to `pid`; counts the calls it logs."""

    def __init__(self, pid, workdir):
        self.workdir = workdir
        self.log = os.path.join(workdir, "gdb-counts.log")
        with open(os.path.join(workdir, "gdb-request"), "w", encoding="utf-8") as handle:
            handle.write(str(pid))
        _wait_for(os.path.join(workdir, "gdb-attached"), 180)

    def lines(self):
        with open(self.log, encoding="utf-8", errors="replace") as handle:
            return handle.read().splitlines()

    def mark(self):
        return len(self.lines())

    def counts_since(self, mark):
        hits = [line[4:].strip() for line in self.lines()[mark:] if line.startswith("HIT ")]
        return {name: hits.count(name) for name in COUNTED if hits.count(name)}

    def stop(self):
        open(os.path.join(self.workdir, "gdb-release"), "w").close()
        _wait_for(os.path.join(self.workdir, "gdb-released"), 120)


_ERROR_HANDLER = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)(lambda _d, _e: 0)


def _ignore_x_errors():
    """A grab of a rectangle the screen does not fully hold fails (BadMatch); Xlib's default handler would exit."""
    sx.xlib.XSetErrorHandler.argtypes = [ctypes.c_void_p]
    sx.xlib.XSetErrorHandler(ctypes.cast(_ERROR_HANDLER, ctypes.c_void_p))


class Strips:
    """Rows of the root window read with one XGetImage each (1 px high), cut into segments of `seg` px: the patch
    layout of screen_patch_compare (count, patch(grab, n)) at a fraction of the cost of square patches, so a
    sample takes about a millisecond and a 50 ms budget can be judged."""

    def __init__(self, display, rect, rows, seg=32):
        left, top, right, bottom = rect
        self.left, self.width, self.seg = left, (right - left) // seg * seg, seg
        self.ys = [top + (bottom - top) * (2 * r + 1) // (2 * rows) for r in range(rows)]
        self.per_row = self.width // seg
        self.count = self.per_row * rows
        self.dpy = sx.xlib.XOpenDisplay(display.encode())
        if not self.dpy:
            raise OSError("cannot open display %s" % display)
        _ignore_x_errors()
        self.root = sx.xlib.XDefaultRootWindow(self.dpy)

    def _row(self, y):
        image = sx.xlib.XGetImage(self.dpy, self.root, self.left, y, self.width, 1, 0xFFFFFFFF, sx.ZPIXMAP)
        if not image:
            return b"\0" * (self.width * 4)
        info = sx._XImage.from_address(image)
        data = ctypes.string_at(info.data, self.width * 4)
        sx.xlib.XFree(info.data)
        sx.xlib.XFree(image)
        return data

    def grab(self):
        return b"".join(self._row(y) for y in self.ys)

    def patch(self, data, n):
        row, col = divmod(n, self.per_row)
        start = row * self.width * 4 + col * self.seg * 4
        return data[start:start + self.seg * 4]

    def close(self):
        sx.xlib.XCloseDisplay(self.dpy)


class Keys:
    """Key chords through XTEST from this process: the time of the press is known to the microsecond."""

    def __init__(self, display):
        self.xtst = ctypes.cdll.LoadLibrary(ctypes.util.find_library("Xtst"))
        sx.xlib.XKeysymToKeycode.restype = ctypes.c_ubyte
        sx.xlib.XKeysymToKeycode.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
        sx.xlib.XStringToKeysym.restype = ctypes.c_ulong
        sx.xlib.XStringToKeysym.argtypes = [ctypes.c_char_p]
        sx.xlib.XFlush.argtypes = [ctypes.c_void_p]
        self.xtst.XTestFakeKeyEvent.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_int, ctypes.c_ulong]
        self.dpy = sx.xlib.XOpenDisplay(display.encode())

    def chord(self, *names):
        """Press `names` (keysym names, e.g. Control_L, Alt_L, period) together; returns the time of the last press."""
        codes = [sx.xlib.XKeysymToKeycode(self.dpy, sx.xlib.XStringToKeysym(n.encode())) for n in names]
        for code in codes[:-1]:
            self.xtst.XTestFakeKeyEvent(self.dpy, code, 1, 0)
        sx.xlib.XFlush(self.dpy)
        start = time.perf_counter()
        self.xtst.XTestFakeKeyEvent(self.dpy, codes[-1], 1, 0)
        sx.xlib.XFlush(self.dpy)
        for code in reversed(codes):
            self.xtst.XTestFakeKeyEvent(self.dpy, code, 0, 0)
        sx.xlib.XFlush(self.dpy)
        return start

    def close(self):
        sx.xlib.XCloseDisplay(self.dpy)


class Bands(threading.Thread):
    """Samples the ribbon band and the document band together: frames = [(time, [ribbon grab, document grab])]."""

    def __init__(self, display, ribbon_rect, document_rect):
        super().__init__(daemon=True)
        self.ribbon = Strips(display, ribbon_rect, rows=4)
        self.document = Strips(display, document_rect, rows=6)
        self.frames, self.stop = [], threading.Event()

    def run(self):
        while not self.stop.is_set():
            self.frames.append((time.perf_counter(), [self.ribbon.grab(), self.document.grab()]))

    def close(self):
        self.stop.set()
        self.join(10)
        self.ribbon.close()
        self.document.close()

    def views(self):
        return (self.ribbon, range(self.ribbon.count), 0), (self.document, range(self.document.count), 1)


def film(display, rect, keys, chord, folder, seconds=0.6):
    """Press `chord` and grab the whole rectangle as fast as the X server answers for `seconds`: the distinct
    pictures are written as numbered PNGs (time in ms after the key press in the name), the evidence that a switch
    shows no picture in between. Returns the number of distinct pictures."""
    from PIL import Image
    left, top, right, bottom = rect
    width, height = right - left, bottom - top
    dpy = sx.xlib.XOpenDisplay(display.encode())
    _ignore_x_errors()
    root = sx.xlib.XDefaultRootWindow(dpy)

    def grab():
        image = sx.xlib.XGetImage(dpy, root, left, top, width, height, 0xFFFFFFFF, sx.ZPIXMAP)
        if not image:
            return None
        info = sx._XImage.from_address(image)
        data = ctypes.string_at(info.data, info.bytes_per_line * height)
        sx.xlib.XFree(info.data)
        sx.xlib.XFree(image)
        return data

    frames = [(0.0, grab())]
    start = keys.chord(*chord)
    while time.perf_counter() - start < seconds:
        frames.append((time.perf_counter() - start, grab()))
    sx.xlib.XCloseDisplay(dpy)
    os.makedirs(folder, exist_ok=True)
    distinct = [f for i, f in enumerate(frames) if f[1] and (i == 0 or f[1] != frames[i - 1][1])]
    for n, (when, data) in enumerate(distinct):
        Image.frombuffer("RGBX", (width, height), data, "raw", "BGRX", 0, 1).convert("RGB").save(
            os.path.join(folder, "%02d-%04dms.png" % (n, round(when * 1000))))
    return len(distinct)


def accent_span(display, rect, min_run=40):
    """(left, right, y) on the screen of the longest run of saturated blue pixels in `rect` (the module colour across
    the top of the shown document tab), or None."""
    left, top, right, bottom = rect
    width, height = right - left, bottom - top
    dpy = sx.xlib.XOpenDisplay(display.encode())
    if not dpy:
        raise OSError("cannot open display %s" % display)
    _ignore_x_errors()
    try:
        image = sx.xlib.XGetImage(dpy, sx.xlib.XDefaultRootWindow(dpy), left, top, width, height, 0xFFFFFFFF,
                                  sx.ZPIXMAP)
        if not image:
            return None
        info = sx._XImage.from_address(image)
        data = ctypes.string_at(info.data, info.bytes_per_line * height)
        stride = info.bytes_per_line
        sx.xlib.XFree(info.data)
        sx.xlib.XFree(image)
    finally:
        sx.xlib.XCloseDisplay(dpy)
    best = None
    for y in range(height):
        run = None
        for x in range(width + 1):
            blue = False
            if x < width:
                b, g, r = data[y * stride + 4 * x], data[y * stride + 4 * x + 1], data[y * stride + 4 * x + 2]
                blue = b > 150 and b - r > 80
            if blue and run is None:
                run = x
            elif not blue and run is not None:
                if x - run >= min_run and (best is None or x - run > best[1] - best[0]):
                    best = (left + run, left + x - 1, top + y)
                run = None
    return best
