"""Office python: start an install with a prepared profile, size its Start Center window and save PrintWindow
captures (the HST5 console display does not compose, so screen grabs are stale): resting, a hovered solution card,
a hovered tile. Usage: scm_shots.py INSTALL PROFILE OUTDIR WIDTH HEIGHT LABEL"""
import ctypes, ctypes.wintypes as wt, os, struct, sys, time
sys.path.insert(0, r"C:\hst-test\scm\repo")
import scm_measure as m
u, g = m.user32, ctypes.windll.gdi32
u.PrintWindow.argtypes = [wt.HWND, wt.HDC, wt.UINT]
u.PostMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
g.CreateCompatibleDC.argtypes = [wt.HDC]
g.CreateCompatibleDC.restype = wt.HDC
g.CreateCompatibleBitmap.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int]
g.CreateCompatibleBitmap.restype = wt.HBITMAP
g.SelectObject.argtypes = [wt.HDC, wt.HGDIOBJ]
g.GetDIBits.argtypes = [wt.HDC, wt.HBITMAP, wt.UINT, wt.UINT, ctypes.c_void_p, ctypes.c_void_p, wt.UINT]
u.GetWindowDC.restype = wt.HDC
u.GetWindowDC.argtypes = [wt.HWND]
u.ReleaseDC.argtypes = [wt.HWND, wt.HDC]
g.DeleteObject.argtypes = [wt.HGDIOBJ]
g.DeleteDC.argtypes = [wt.HDC]


def capture(hwnd, path):
    r = wt.RECT()
    u.GetWindowRect(hwnd, ctypes.byref(r))
    w, h = r.right - r.left, r.bottom - r.top
    wdc = u.GetWindowDC(hwnd)
    dc = g.CreateCompatibleDC(wdc)
    bmp = g.CreateCompatibleBitmap(wdc, w, h)
    g.SelectObject(dc, bmp)
    u.PrintWindow(hwnd, dc, 2)  # PW_RENDERFULLCONTENT
    header = struct.pack("<IiiHHIIiiII", 40, w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    bits = ctypes.create_string_buffer(w * h * 4)
    g.GetDIBits(dc, bmp, 0, h, bits, header, 0)
    with open(path, "wb") as f:
        f.write(struct.pack("<2sIHHI", b"BM", 54 + len(bits), 0, 0, 54) + header + bits.raw)
    g.DeleteObject(bmp)
    g.DeleteDC(dc)
    u.ReleaseDC(hwnd, wdc)


def hover(hwnd, sx, sy):
    pt = wt.POINT(sx, sy)
    u.ScreenToClient(hwnd, ctypes.byref(pt))
    u.PostMessageW(hwnd, 0x0200, 0, (pt.y & 0xFFFF) << 16 | (pt.x & 0xFFFF))


def main():
    install, profile, out, width, height, label = sys.argv[1:7]
    os.makedirs(out, exist_ok=True)
    m.ARGS = type("A", (), {"install": install, "runtime": r"C:\hst-test\scm\repo\tests\runtime",
                            "port": 2141, "printwindow": True})()
    sys.path.insert(0, m.ARGS.runtime)
    proc, hwnd, pid, _ = m.timed_start(m.ARGS, profile, label, 0)
    try:
        u.ShowWindow(hwnd, 9)
        time.sleep(0.5)
        u.SetWindowPos(hwnd, None, 0, 0, int(width), int(height), 0x14)
        time.sleep(3)
        capture(hwnd, os.path.join(out, "%s-rest.bmp" % label))
        ctx = m.connect(m.ARGS)
        _, nodes = m.start_center_items(ctx)
        buttons = [n["box"] for n in nodes if n["role"] == "PUSH_BUTTON" and n["name"] and 60 < n["box"][2] < 400]
        for i, (x, y, w, h) in enumerate(buttons[:1] + [b for b in buttons if b[3] > 60][:1]):
            hover(hwnd, x + w // 2, y + h // 2)
            time.sleep(0.6)
            capture(hwnd, os.path.join(out, "%s-hover%d.bmp" % (label, i)))
    finally:
        m.stop_office(proc, m.ARGS)



def peek(pid, path):
    """Capture the Start Center window of an office already running as soffice.bin PID."""
    for w in m.windows_of_pid(pid):
        if w[3] == "SALFRAME" and w[4][2] > 400:
            capture(w[0], path)
            return w[2]
    return None


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "peek":
        print(peek(int(sys.argv[2]), sys.argv[3]))
    else:
        main()
