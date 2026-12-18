"""Measure the HST Office Start Center on Windows: start-up phases, hover / scroll / resize latency, main-thread
blocking, CPU per interaction, memory, screenshots. Run with the office's own python.exe in the console session.

  python.exe scm_measure.py --install "C:\\Program Files\\HSTOffice" --out D:\\hst-test\\scm\\out --runtime DIR
"""
import argparse
import ctypes
import ctypes.wintypes as wt
import hashlib
import json
import os
import shutil
import statistics
import subprocess
import sys
import threading
import time

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32")
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
psapi = ctypes.WinDLL("psapi")
user32.SetProcessDPIAware()

WM_NULL = 0
SMTO_ABORTIFHUNG = 2
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010
SW_RESTORE, SW_MAXIMIZE = 9, 3
MOUSEEVENTF_WHEEL = 0x0800
SWP_NOZORDER, SWP_NOACTIVATE = 0x0004, 0x0010

user32.SendMessageTimeoutW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM, wt.UINT, wt.UINT,
                                       ctypes.POINTER(ctypes.c_size_t)]
user32.SendMessageTimeoutW.restype = ctypes.c_size_t
user32.GetDC.restype = wt.HDC
user32.GetDC.argtypes = [wt.HWND]
user32.ReleaseDC.argtypes = [wt.HWND, wt.HDC]
gdi32.CreateCompatibleDC.restype = wt.HDC
gdi32.CreateCompatibleDC.argtypes = [wt.HDC]
gdi32.CreateCompatibleBitmap.restype = wt.HBITMAP
gdi32.CreateCompatibleBitmap.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int]
gdi32.SelectObject.restype = wt.HGDIOBJ
gdi32.SelectObject.argtypes = [wt.HDC, wt.HGDIOBJ]
gdi32.BitBlt.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.HDC, ctypes.c_int,
                         ctypes.c_int, wt.DWORD]
gdi32.GetBitmapBits.argtypes = [wt.HBITMAP, ctypes.c_long, ctypes.c_void_p]
gdi32.DeleteObject.argtypes = [wt.HGDIOBJ]
gdi32.DeleteDC.argtypes = [wt.HDC]
kernel32.OpenProcess.restype = wt.HANDLE
user32.WindowFromPoint.argtypes = [wt.POINT]
user32.WindowFromPoint.restype = wt.HWND
user32.GetAncestor.argtypes = [wt.HWND, wt.UINT]
user32.GetAncestor.restype = wt.HWND
user32.GetForegroundWindow.restype = wt.HWND
kernel32.GetProcessTimes.argtypes = [wt.HANDLE] + [ctypes.POINTER(wt.FILETIME)] * 4


TARGET = {"hwnd": None}  # set: grab through PrintWindow of this window (the console display does not compose)
user32.PrintWindow.argtypes = [wt.HWND, wt.HDC, wt.UINT]


class WindowGrabber:
    """Pixels of a screen rectangle read from the window's own surface (PrintWindow, PW_RENDERFULLCONTENT): what
    the application has presented, independent of the display's composition."""

    def __init__(self, rect):
        self.hwnd = TARGET["hwnd"]
        r = wt.RECT()
        user32.GetWindowRect(self.hwnd, ctypes.byref(r))
        self.ox, self.oy = r.left, r.top
        self.ww, self.wh = r.right - r.left, r.bottom - r.top
        self.x, self.y, self.w, self.h = [int(v) for v in rect]
        self.screen = user32.GetDC(None)
        self.mem = gdi32.CreateCompatibleDC(self.screen)
        self.bmp = gdi32.CreateCompatibleBitmap(self.screen, self.ww, self.wh)
        gdi32.SelectObject(self.mem, self.bmp)
        self.buf = ctypes.create_string_buffer(self.ww * self.wh * 4)

    def grab(self):
        user32.PrintWindow(self.hwnd, self.mem, 2)
        gdi32.GetBitmapBits(self.bmp, len(self.buf), self.buf)
        raw = self.buf.raw
        x0 = max(0, self.x - self.ox)
        y0 = max(0, self.y - self.oy)
        x1 = min(self.ww, x0 + self.w)
        y1 = min(self.wh, y0 + self.h)
        stride = self.ww * 4
        h = hashlib.blake2b(digest_size=16)
        for row in range(y0, y1):
            h.update(raw[row * stride + x0 * 4: row * stride + x1 * 4])
        return h.digest()

    def close(self):
        gdi32.DeleteObject(self.bmp)
        gdi32.DeleteDC(self.mem)
        user32.ReleaseDC(None, self.screen)


def Grabber(rect):  # noqa: N802 - a factory standing in for the class
    return WindowGrabber(rect) if TARGET["hwnd"] else ScreenGrabber(rect)


class ScreenGrabber:
    """Pixels of one screen rectangle (BitBlt from the composed desktop), cheap enough to poll every ~1 ms."""

    def __init__(self, rect):
        self.x, self.y, self.w, self.h = [int(v) for v in rect]
        self.screen = user32.GetDC(None)
        self.mem = gdi32.CreateCompatibleDC(self.screen)
        self.bmp = gdi32.CreateCompatibleBitmap(self.screen, self.w, self.h)
        gdi32.SelectObject(self.mem, self.bmp)
        self.buf = ctypes.create_string_buffer(self.w * self.h * 4)

    def grab(self):
        gdi32.BitBlt(self.mem, 0, 0, self.w, self.h, self.screen, self.x, self.y, 0x00CC0020)
        gdi32.GetBitmapBits(self.bmp, len(self.buf), self.buf)
        return hashlib.blake2b(self.buf.raw, digest_size=16).digest()

    def close(self):
        gdi32.DeleteObject(self.bmp)
        gdi32.DeleteDC(self.mem)
        user32.ReleaseDC(None, self.screen)


def ping(hwnd, timeout_ms=3000):
    """Round trip of a WM_NULL through the window's thread: how long its message loop is busy, in ms."""
    res = ctypes.c_size_t()
    t = time.perf_counter()
    ok = user32.SendMessageTimeoutW(hwnd, WM_NULL, 0, 0, SMTO_ABORTIFHUNG, timeout_ms, ctypes.byref(res))
    return (time.perf_counter() - t) * 1000 if ok else float(timeout_ms)


class PMC(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("PageFaultCount", wt.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t), ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t), ("PrivateUsage", ctypes.c_size_t)]


class Proc:
    def __init__(self, pid):
        self.pid = pid
        self.h = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)

    def cpu_ms(self):
        c, e, k, u = wt.FILETIME(), wt.FILETIME(), wt.FILETIME(), wt.FILETIME()
        kernel32.GetProcessTimes(self.h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(k), ctypes.byref(u))
        val = lambda f: (f.dwHighDateTime << 32 | f.dwLowDateTime) / 10000.0  # noqa: E731
        return val(k) + val(u)

    def memory(self):
        pmc = PMC()
        pmc.cb = ctypes.sizeof(PMC)
        psapi.GetProcessMemoryInfo(self.h, ctypes.byref(pmc), pmc.cb)
        return {"working_set_mb": round(pmc.WorkingSetSize / 2**20, 1),
                "peak_working_set_mb": round(pmc.PeakWorkingSetSize / 2**20, 1),
                "private_mb": round(pmc.PrivateUsage / 2**20, 1),
                "gdi_objects": user32.GetGuiResources(self.h, 0), "user_objects": user32.GetGuiResources(self.h, 1)}


def windows_of_pid(pid=None):
    found = []

    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def visit(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        p = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        title = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(hwnd, title, 256)
        cls = ctypes.create_unicode_buffer(128)
        user32.GetClassNameW(hwnd, cls, 128)
        r = wt.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(r))
        found.append((hwnd, p.value, title.value, cls.value, (r.left, r.top, r.right - r.left, r.bottom - r.top)))
        return True
    user32.EnumWindows(visit, 0)
    return [w for w in found if pid is None or w[1] == pid]


def all_soffice_bin_pids():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq soffice.bin", "/FO", "CSV", "/NH"], capture_output=True,
                         text=True).stdout
    return [int(line.split('","')[1]) for line in out.splitlines() if line.startswith('"soffice.bin"')]


# offices already running when the measurement starts belong to someone else: never measured, waited for or stopped
FOREIGN = set(all_soffice_bin_pids())


def soffice_bin_pids():
    return [p for p in all_soffice_bin_pids() if p not in FOREIGN]


def client_rect(hwnd):
    r = wt.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(r))
    p = wt.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(p))
    return (p.x, p.y, r.right, r.bottom)


def clean_env():
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith("PYTHON") and k.upper() not in ("URE_BOOTSTRAP", "UNO_PATH")}
    env["HST_OFFICE_INTERACTIVE_START"] = "1"
    return env


def pct(values, p):
    values = sorted(values)
    if not values:
        return None
    k = min(len(values) - 1, max(0, int(round(p / 100.0 * (len(values) - 1)))))
    return round(values[k], 1)


def summary(values):
    return {"n": len(values), "median": pct(values, 50), "p95": pct(values, 95), "max": pct(values, 100),
            "min": pct(values, 0)} if values else {"n": 0}


# ---------------------------------------------------------------- start-up
def wake_display():
    """The console's display may be off (DWM then keeps showing its last frame): keep it on and nudge the pointer
    with real input; returns whether the screen really changes (the taskbar clock area over 2 s is not proof, so
    a small window of ours is not needed: two full-screen grabs around a pointer nudge must differ)."""
    kernel32.SetThreadExecutionState(0x80000000 | 0x00000002 | 0x00000001)
    res = ctypes.c_size_t()
    # SC_MONITORPOWER -1 (display on), as user input does; injected input alone did not wake the console display
    user32.SendMessageTimeoutW(0xFFFF, 0x0112, 0xF170, 0xFFFFFFFFFFFFFFFF, SMTO_ABORTIFHUNG, 2000, ctypes.byref(res))

    class MI(ctypes.Structure):
        _fields_ = [("dx", wt.LONG), ("dy", wt.LONG), ("mouseData", wt.DWORD), ("dwFlags", wt.DWORD),
                    ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]

    class INP(ctypes.Structure):
        _fields_ = [("type", wt.DWORD), ("mi", MI), ("pad", ctypes.c_byte * 8)]
    for dx in (5, -5, 5, -5):
        inp = INP(0, MI(dx, 0, 0, 0x0001, 0, 0))
        user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INP))
        time.sleep(0.3)
    time.sleep(1.5)


def bring_front(hwnd, profile):
    import windows_gui_guard as guard
    import windows_gui_processes as processes
    import windows_gui_input as gi
    owner = processes.ProfileOwner("file:///" + profile.replace("\\", "/"))
    guard.register_owner(owner)
    ok = gi.foreground(hwnd)
    time.sleep(0.5)
    return ok and user32.GetForegroundWindow() == hwnd


def ours_at(hwnd, x, y):
    root = user32.GetAncestor(user32.WindowFromPoint(wt.POINT(x, y)), 2)
    return bool(root) and root == hwnd


def screen_alive(box, neutral):
    """The screen shows new frames: hovering an item of the Start Center changes its pixels."""
    x, y, w, h = box
    g = Grabber((x - 4, y - 4, w + 8, h + 8))
    user32.SetCursorPos(*neutral)
    time.sleep(0.5)
    a = g.grab()
    user32.SetCursorPos(x + w // 2, y + h // 2)
    time.sleep(0.6)
    b = g.grab()
    user32.SetCursorPos(*neutral)
    g.close()
    return a != b


def timed_start(args, profile, label, index):
    """Launch, then: first visible window (splash), Start Center frame shown, last paint of its client area before
    it is still for 1.5 s, first moment its thread answers 5 WM_NULL in a row under 30 ms; WM_NULL blocking."""
    for pid in soffice_bin_pids():
        raise RuntimeError("an office is still running (pid %d)" % pid)
    wake_display()
    soffice = os.path.join(args.install, "program", "soffice.exe")
    url = "file:///" + profile.replace("\\", "/")
    cmd = [soffice, "--norestore", "-env:UserInstallation=" + url,
           "--accept=socket,host=127.0.0.1,port=%d;urp;" % args.port]
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, env=clean_env())
    first_any = frame_at = None
    hwnd = None
    pid = None
    while time.perf_counter() - t0 < 60:
        pids = soffice_bin_pids()
        for p in pids:
            for w in windows_of_pid(p):
                if first_any is None:
                    first_any = time.perf_counter() - t0
                if w[3] == "SALFRAME" and "HST Office" in w[2] and w[4][2] > 400:
                    hwnd, pid = w[0], p
            if hwnd:
                break
        if hwnd:
            frame_at = time.perf_counter() - t0
            break
        time.sleep(0.005)
    if not hwnd:
        raise RuntimeError("no Start Center window")
    TARGET["hwnd"] = hwnd if ARGS.printwindow else None
    grab = Grabber(client_rect(hwnd))
    front = user32.GetForegroundWindow() == hwnd
    last = grab.grab()
    last_change = frame_at
    pings, responsive_at = [], None
    streak = 0
    while True:
        now = time.perf_counter() - t0
        h = grab.grab()
        if h != last:
            last, last_change = h, now
        lat = ping(hwnd)
        pings.append((round(now, 3), round(lat, 1)))
        if lat < 30:
            streak += 1
            if streak >= 5 and responsive_at is None and now - last_change > 0.2:
                responsive_at = now
        else:
            streak = 0
        if now - last_change > 1.5 and responsive_at is not None:
            break
        if now > frame_at + 20:
            break
        time.sleep(0.01)
    grab.close()
    blocking = [lat for t, lat in pings if t < frame_at + 5]
    result = {"label": label, "start": index, "first_window_s": round(first_any or 0, 3),
              "frame_shown_s": round(frame_at, 3), "painted_s": round(last_change, 3),
              "responsive_s": round(responsive_at, 3) if responsive_at else None,
              "max_block_first5s_ms": round(max(blocking), 1) if blocking else None,
              "blocks_over_50ms_first5s": sum(1 for v in blocking if v > 50), "foreground_at_start": front}
    return proc, hwnd, pid, result


def stop_office(proc, args):
    sys.path.insert(0, os.path.join(args.runtime))
    import uno  # noqa: F401  (the office's python)
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    try:
        ctx = resolver.resolve("uno:socket,host=127.0.0.1,port=%d;urp;StarOffice.ComponentContext" % args.port)
        ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx).terminate()
    except Exception:  # noqa: BLE001 - the bridge goes away during terminate
        pass
    try:
        proc.wait(60)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
    deadline = time.time() + 30
    while soffice_bin_pids() and time.time() < deadline:
        time.sleep(0.3)


def connect(args, timeout=60):
    import uno
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    deadline = time.time() + timeout
    while True:
        try:
            return resolver.resolve("uno:socket,host=127.0.0.1,port=%d;urp;StarOffice.ComponentContext" % args.port)
        except Exception:  # noqa: BLE001
            if time.time() > deadline:
                raise
            time.sleep(0.5)


# ---------------------------------------------------------------- items and interactions
def start_center_items(ctx):
    """Boxes (screen px) of the Start Center canvas and its accessible items."""
    collector = load("collect-windows-start-center")
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)

    class O:
        pass
    office = O()
    office.desktop = desktop
    frame = collector.start_center_frame(office)
    window = frame.getContainerWindow()
    return window, collector.nodes(window)


def load(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(ARGS.runtime, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def wait_change(grab, base, timeout=0.6):
    t = time.perf_counter()
    while time.perf_counter() - t < timeout:
        if grab.grab() != base:
            return (time.perf_counter() - t) * 1000
    return None


def settle(grab, quiet=0.12, timeout=3.0):
    """ms until the rectangle stops changing for `quiet` s."""
    t = time.perf_counter()
    last, last_change = grab.grab(), t
    while time.perf_counter() - t < timeout:
        h = grab.grab()
        now = time.perf_counter()
        if h != last:
            last, last_change = h, now
        elif now - last_change > quiet:
            break
    return (last_change - t) * 1000


def hover_test(hwnd, proc, items, neutral, rounds=3):
    rows = []
    for name, box in items:
        x, y, w, h = box
        if not ours_at(hwnd, x + w // 2, y + h // 2):
            rows.append({"item": name, "skipped": "not ours under the pointer"})
            continue
        g = Grabber((x - 6, y - 6, w + 12, h + 12))
        for _ in range(rounds):
            user32.SetCursorPos(*neutral)
            time.sleep(0.3)
            base = g.grab()
            c0 = proc.cpu_ms()
            user32.SetCursorPos(x + w // 2, y + h // 2)
            lat_in = wait_change(g, base)
            time.sleep(0.25)
            c1 = proc.cpu_ms()
            base = g.grab()
            user32.SetCursorPos(*neutral)
            lat_out = wait_change(g, base)
            time.sleep(0.25)
            c2 = proc.cpu_ms()
            rows.append({"item": name, "in_ms": lat_in and round(lat_in, 1), "out_ms": lat_out and round(lat_out, 1),
                         "cpu_in_ms": round(c1 - c0, 1), "cpu_out_ms": round(c2 - c1, 1)})
        g.close()
    return rows


def sweep_test(hwnd, proc, canvas, seconds=4.0):
    """The pointer glides across the canvas (zig-zag, 3 px per 4 ms); a second thread pings the window thread."""
    x0, y0, w, h = canvas
    pings, stop = [], threading.Event()

    def pinger():
        while not stop.is_set():
            pings.append(ping(hwnd))
            time.sleep(0.004)
    t = threading.Thread(target=pinger)
    c0 = proc.cpu_ms()
    t.start()
    start = time.perf_counter()
    i = 0
    moves = 0
    while time.perf_counter() - start < seconds:
        frac = (i % 400) / 400.0
        row = (i // 400) % 6
        x = x0 + 20 + int((w - 40) * (frac if row % 2 == 0 else 1 - frac))
        y = y0 + 60 + int((h - 120) * (row + 0.5) / 6)
        user32.SetCursorPos(x, y)
        moves += 1
        i += 3
        time.sleep(0.004)
    elapsed = time.perf_counter() - start
    stop.set()
    t.join()
    c1 = proc.cpu_ms()
    return {"seconds": round(elapsed, 2), "moves": moves, "cpu_ms": round(c1 - c0, 1),
            "cpu_percent_of_one_core": round((c1 - c0) / (elapsed * 1000) * 100, 1),
            "ping": summary(pings), "pings_over_16ms": sum(1 for p in pings if p > 16.7),
            "pings_over_50ms": sum(1 for p in pings if p > 50)}


def wheel(delta):
    class MI(ctypes.Structure):
        _fields_ = [("dx", wt.LONG), ("dy", wt.LONG), ("mouseData", wt.DWORD), ("dwFlags", wt.DWORD),
                    ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]

    class INP(ctypes.Structure):
        _fields_ = [("type", wt.DWORD), ("mi", MI), ("pad", ctypes.c_byte * 8)]
    inp = INP(0, MI(0, 0, ctypes.c_uint32(delta).value, MOUSEEVENTF_WHEEL, 0, 0))
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INP))


def scroll_test(hwnd, proc, area, notches=12):
    x, y, w, h = area
    user32.SetCursorPos(x + w // 2, y + h // 2)
    time.sleep(0.4)
    g = Grabber(area)
    rows = []
    for i in range(notches):
        direction = -120 if i < notches // 2 else 120
        time.sleep(0.25)
        base = g.grab()
        c0 = proc.cpu_ms()
        wheel(direction)
        lat = wait_change(g, base)
        done = settle(g)
        time.sleep(0.1)
        rows.append({"latency_ms": lat and round(lat, 1), "settled_ms": round(done, 1),
                     "cpu_ms": round(proc.cpu_ms() - c0, 1)})
    g.close()
    # a fast burst, as a flick of the wheel: 16 notches 25 ms apart, the window thread pinged meanwhile
    pings, stop = [], threading.Event()

    def pinger():
        while not stop.is_set():
            pings.append(ping(hwnd))
            time.sleep(0.004)
    t = threading.Thread(target=pinger)
    c0 = proc.cpu_ms()
    t.start()
    for i in range(16):
        wheel(-120 if i < 8 else 120)
        time.sleep(0.025)
    time.sleep(0.5)
    stop.set()
    t.join()
    return {"notches": rows, "burst": {"cpu_ms": round(proc.cpu_ms() - c0, 1), "ping": summary(pings),
                                       "pings_over_50ms": sum(1 for p in pings if p > 50)}}


def resize_test(hwnd, proc, widths, height):
    wake_display()
    user32.ShowWindow(hwnd, SW_RESTORE)
    time.sleep(1.0)
    user32.SetWindowPos(hwnd, None, 40, 20, widths[0], height, SWP_NOZORDER | SWP_NOACTIVATE)
    time.sleep(1.5)
    rows = []
    for w in widths[1:]:
        c0 = proc.cpu_ms()
        t = time.perf_counter()
        user32.SetWindowPos(hwnd, None, 40, 20, w, height, SWP_NOZORDER | SWP_NOACTIVATE)
        call = (time.perf_counter() - t) * 1000
        p = ping(hwnd)
        g = Grabber(client_rect(hwnd))
        done = settle(g, quiet=0.15)
        g.close()
        total = (time.perf_counter() - t) * 1000 - 150  # minus the quiet time
        rows.append({"width": w, "setwindowpos_ms": round(call, 1), "then_ping_ms": round(p, 1),
                     "settled_after_ms": round(max(total, call + done), 1), "cpu_ms": round(proc.cpu_ms() - c0, 1)})
        time.sleep(0.05)
    return rows


def drag_resize_test(hwnd, proc, steps=60, every=0.016):
    """Live-resize the way a drag does: a SetWindowPos every 16 ms, without waiting; count the frames the client
    area really showed (distinct pixels sampled every 4 ms) and the pings blocked meanwhile."""
    user32.ShowWindow(hwnd, SW_RESTORE)
    time.sleep(0.8)
    user32.SetWindowPos(hwnd, None, 40, 20, 1500, 900, SWP_NOZORDER | SWP_NOACTIVATE)
    time.sleep(1.5)
    g = Grabber((40, 20, 1050, 360))  # the part every size of the drag keeps
    frames, stop = [], threading.Event()

    def sampler():
        last = None
        while not stop.is_set():
            h = g.grab()
            if h != last:
                frames.append(time.perf_counter())
                last = h
            time.sleep(0.004)
    t = threading.Thread(target=sampler)
    c0 = proc.cpu_ms()
    t.start()
    start = time.perf_counter()
    blocked = []
    for i in range(steps):
        w = 1500 - (i % 30) * 15 if (i // 30) % 2 == 0 else 1050 + (i % 30) * 15
        t1 = time.perf_counter()
        user32.SetWindowPos(hwnd, None, 40, 20, w, 900 - (i % 30) * 6, SWP_NOZORDER | SWP_NOACTIVATE)
        blocked.append((time.perf_counter() - t1) * 1000)
        rest = every - (time.perf_counter() - t1)
        if rest > 0:
            time.sleep(rest)
    elapsed = time.perf_counter() - start
    time.sleep(0.6)
    stop.set()
    t.join()
    g.close()
    shown = [f for f in frames if start <= f <= start + elapsed]
    return {"steps": steps, "seconds": round(elapsed, 2), "requested_fps": round(steps / elapsed, 1),
            "visible_fps": round(len(shown) / elapsed, 1), "setwindowpos": summary(blocked),
            "cpu_ms": round(proc.cpu_ms() - c0, 1)}


def skia_log(profile):
    path = os.path.join(profile, "user", "cache", "skia.log")
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()[-1500:]
    except OSError:
        return None


def screenshot(path):
    import windows_gui_input
    windows_gui_input.screenshot(path, cursor=False)


def prepare_profile(args, profile, theme):
    """A first start (its questions dismissed), the theme set, 40 recent documents (5 real samples copied), 2 pinned."""
    sys.path.insert(0, args.runtime)
    import windows_gui as wg
    redesign = wg.load_check("check-start-center-redesign")
    office = wg.WinOffice(args.install, profile, args.port, os.path.join(args.out, "logs"))
    office.start(fresh=True)
    try:
        time.sleep(10)
        wg.dismiss_startup(office, os.path.join(args.out, "startup-%s.png" % theme))
        from com.sun.star.beans import PropertyValue
        provider = office.service("com.sun.star.configuration.ConfigurationProvider")
        access = provider.createInstanceWithArguments(
            "com.sun.star.configuration.ConfigurationUpdateAccess",
            (PropertyValue(Name="nodepath", Value="/org.openoffice.Office.Common/Appearance"),))
        access.setPropertyValue("ApplicationAppearance", {"light": 1, "dark": 2}[theme])
        access.commitChanges()
        collector = load("collect-windows-start-center")
        root = os.path.join(args.out, "samples")
        samples = collector.make_samples(office, root, redesign.SAMPLES, redesign.prop)
        extra = []
        import uno
        for i in range(35):
            name, url = samples[i % len(samples)]
            src = uno.fileUrlToSystemPath(url)
            stem, ext = os.path.splitext(os.path.basename(src))
            dst = os.path.join(root, "Lưu trữ", "%s (bản %02d)%s" % (stem, i + 1, ext))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if not os.path.exists(dst):
                shutil.copyfile(src, dst)
            extra.append((os.path.basename(dst), uno.systemPathToFileUrl(dst)))
        hist = provider.createInstanceWithArguments(
            "com.sun.star.configuration.ConfigurationUpdateAccess",
            (PropertyValue(Name="nodepath", Value="/org.openoffice.Office.Common/History"),))
        try:
            hist.setPropertyValue("PickListSize", 100)
            hist.commitChanges()
        except Exception as error:  # noqa: BLE001
            print("PickListSize not set:", error)
        redesign.seed_history(office, samples + extra)
    finally:
        office.stop()


def main():
    global ARGS
    ap = argparse.ArgumentParser()
    ap.add_argument("--install", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--runtime", required=True)
    ap.add_argument("--port", type=int, default=2141)
    ap.add_argument("--warm", type=int, default=7)
    ap.add_argument("--themes", default="light,dark")
    ap.add_argument("--skip-prepare", action="store_true")
    ap.add_argument("--printwindow", action="store_true", help="read pixels from the window, not the screen")
    ARGS = args = ap.parse_args()
    sys.path.insert(0, args.runtime)
    os.makedirs(args.out, exist_ok=True)
    report = {"machine": os.environ.get("COMPUTERNAME"), "themes": {}}
    out_json = os.path.join(args.out, "measure.json")

    def save():
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
    for theme in args.themes.split(","):
        profile = os.path.join(args.out, "profile-" + theme)
        res = report["themes"][theme] = {}
        try:
            if not args.skip_prepare:
                prepare_profile(args, profile, theme)
            starts = []
            for i in range(args.warm if theme == "light" else 3):
                proc, hwnd, pid, r = timed_start(args, profile, theme, i)
                print(json.dumps(r), flush=True)
                starts.append(r)
                last = i == (args.warm if theme == "light" else 3) - 1
                if not last:
                    stop_office(proc, args)
                    time.sleep(2)
            res["starts"] = starts
            save()
            # the last start stays up for the interactions
            p = Proc(pid)
            time.sleep(4)
            res["memory_idle"] = p.memory()
            ctx = connect(args)
            window, nodes = start_center_items(ctx)
            window.IsMaximized = True
            time.sleep(3)
            window, nodes = start_center_items(ctx)
            res["nodes"] = nodes
            wake_display()
            res["front"] = bring_front(hwnd, profile)
            cr = client_rect(hwnd)
            navs = [n["box"] for n in nodes if n["role"] in ("PUSH_BUTTON", "LIST_ITEM") and n["name"]
                    and 10 < n["box"][2] < 700 and 10 < n["box"][3] < 200]
            res["screen_alive"] = bool(navs) and screen_alive(navs[0], (cr[0] + cr[2] - 30, cr[1] + 30))
            g = Grabber((cr[0] + 10, cr[1] + 10, 200, 60))
            t = time.perf_counter()
            for _ in range(20):
                g.grab()
            res["grab_cost_ms"] = round((time.perf_counter() - t) * 1000 / 20, 2)
            g.close()
            res["ours_at_centre"] = ours_at(hwnd, cr[0] + cr[2] // 2, cr[1] + cr[3] // 2)
            if not (res["screen_alive"] and res["ours_at_centre"]):
                raise RuntimeError("screen not composing or Start Center not on top: %s" % {
                    k: res[k] for k in ("front", "screen_alive", "ours_at_centre")})
            user32.SetCursorPos(cr[0] + cr[2] - 4, cr[1] + cr[3] - 4)
            time.sleep(1.5)
            screenshot(os.path.join(args.out, "start-center-%s-1920x1080-100.png" % theme))
            canvas = max((n for n in nodes if n["box"][2] > 600), key=lambda n: n["box"][2] * n["box"][3])["box"]
            pick = []
            for n in nodes:
                x, y, w, h = n["box"]
                if n["role"] in ("PUSH_BUTTON", "LIST_ITEM") and 10 < w < 700 and 10 < h < 200 and n["name"]:
                    pick.append((n["role"] + ":" + n["name"][:40], n["box"]))
            res["hover_items"] = len(pick)
            neutral = (canvas[0] + canvas[2] - 30, canvas[1] + 30)
            if theme == "light":
                res["hover"] = hover_test(hwnd, p, pick[:24], neutral)
                save()
                res["sweep"] = sweep_test(hwnd, p, canvas)
                save()
                lists = [n["box"] for n in nodes if n["role"] == "LIST" and n["box"][3] > 120]
                if lists:
                    res["scroll_recent"] = scroll_test(hwnd, p, max(lists, key=lambda b: b[2]))
                save()
                res["memory_after_interaction"] = p.memory()
                res["resize_wide"] = resize_test(hwnd, p, [1700, 1680, 1660, 1640, 1620, 1600, 1580, 1560, 1540,
                                                           1520, 1500], 1000)
                save()
                res["resize_narrow"] = resize_test(hwnd, p, [1250, 1230, 1210, 1190, 1170, 1150, 1130, 1110,
                                                             1090, 1070, 1050], 680)
                save()
                res["drag_resize"] = drag_resize_test(hwnd, p)
                save()
                res["memory_after_resize"] = p.memory()
            else:
                res["sweep"] = sweep_test(hwnd, p, canvas, seconds=3.0)
            res["skia_log"] = skia_log(profile)
            save()
            stop_office(proc, args)
        except Exception as error:  # noqa: BLE001 - keep the other theme's numbers
            import traceback
            res["error"] = traceback.format_exc()
            print(res["error"], flush=True)
            try:
                stop_office(proc, args)
            except Exception:  # noqa: BLE001 - nothing started yet
                pass
        save()
    print("DONE", out_json, flush=True)


ARGS = None
if __name__ == "__main__":
    main()
