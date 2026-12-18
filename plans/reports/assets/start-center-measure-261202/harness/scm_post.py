"""HST5 console display is off and synthetic input is not delivered: drive the Start Center with posted window
messages and measure, per interaction, the time until soffice.bin is idle again and its CPU (cycle counter)."""
import ctypes, ctypes.wintypes as wt, json, os, statistics, subprocess, sys, time
sys.path.insert(0, r"C:\hst-test\scm\repo")
import scm_measure as m
u, k32 = m.user32, m.kernel32
k32.QueryProcessCycleTime.argtypes = [wt.HANDLE, ctypes.POINTER(ctypes.c_uint64)]
u.PostMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
u.ChildWindowFromPointEx.argtypes = [wt.HWND, wt.POINT, wt.UINT]
u.ChildWindowFromPointEx.restype = wt.HWND
u.ScreenToClient.argtypes = [wt.HWND, ctypes.POINTER(wt.POINT)]
WM_MOUSEMOVE, WM_MOUSEWHEEL, WM_MOUSELEAVE = 0x0200, 0x020A, 0x02A3


def cycles(h):
    c = ctypes.c_uint64()
    k32.QueryProcessCycleTime(h, ctypes.byref(c))
    return c.value


def calibrate():
    own = k32.GetCurrentProcess()
    c0, t0 = cycles(own), time.perf_counter()
    while time.perf_counter() - t0 < 0.3:
        pass
    return (cycles(own) - c0) / ((time.perf_counter() - t0) * 1000)  # cycles per ms


def until_idle(h, quiet=0.04, timeout=3.0):
    """ms until the process stops consuming cycles for `quiet` s (minus the quiet time), and its cycles."""
    start = time.perf_counter()
    c_start = last = cycles(h)
    last_change = start
    while time.perf_counter() - start < timeout:
        time.sleep(0.002)
        c = cycles(h)
        now = time.perf_counter()
        if c != last:
            last, last_change = c, now
        elif now - last_change > quiet:
            break
    return (last_change - start) * 1000, last - c_start


def target_at(hwnd, sx, sy):
    """The deepest child window of the frame at a screen point and the point in its client coordinates."""
    w = hwnd
    while True:
        p = wt.POINT(sx, sy)
        u.ScreenToClient(w, ctypes.byref(p))
        c = u.ChildWindowFromPointEx(w, p, 1 | 4)  # skip invisible, transparent
        if not c or c == w:
            return w, p.x, p.y
        w = c


def post_move(hwnd, sx, sy):
    w, x, y = target_at(hwnd, sx, sy)
    u.PostMessageW(w, WM_MOUSEMOVE, 0, (y & 0xFFFF) << 16 | (x & 0xFFFF))
    return w


def main():
    out = sys.argv[1]
    profile = os.path.join(os.path.dirname(out), "profile-light")
    install = sys.argv[2] if len(sys.argv) > 2 else r"C:\Program Files\HSTOffice"
    m.ARGS = type("A", (), {"install": install, "runtime": r"C:\hst-test\scm\repo\tests\runtime",
                            "port": 2141, "printwindow": False})()
    sys.path.insert(0, m.ARGS.runtime)
    res = {"cycles_per_ms": round(calibrate())}
    proc, hwnd, pid, start = m.timed_start(m.ARGS, profile, "post", 0)
    res["start"] = start
    try:
        h = k32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        cpms = res["cycles_per_ms"]
        ctx = m.connect(m.ARGS)
        window, nodes = m.start_center_items(ctx)
        window.IsMaximized = True
        time.sleep(3)
        window, nodes = m.start_center_items(ctx)
        until_idle(h, quiet=0.5, timeout=10)
        items = [(n["role"] + ":" + n["name"][:30], n["box"]) for n in nodes
                 if n["role"] in ("PUSH_BUTTON", "LIST_ITEM") and n["name"] and 10 < n["box"][2] < 700 and 10 < n["box"][3] < 200]
        canvas = max((n for n in nodes if n["box"][2] > 600), key=lambda n: n["box"][2] * n["box"][3])["box"]
        neutral = (canvas[0] + canvas[2] - 30, canvas[1] + 30)
        # idle cost: nothing happens for 3 s
        c0 = cycles(h); time.sleep(3); res["idle_3s_cpu_ms"] = round((cycles(h) - c0) / cpms, 1)
        rows = []
        for name, (x, y, w, hh) in items[:24]:
            for _ in range(3):
                post_move(hwnd, *neutral); until_idle(h, quiet=0.15)
                t = post_move(hwnd, x + w // 2, y + hh // 2)
                busy_in, cyc_in = until_idle(h)
                time.sleep(0.1)
                post_move(hwnd, *neutral)
                busy_out, cyc_out = until_idle(h)
                rows.append({"item": name, "target_is_frame": t == hwnd, "busy_in_ms": round(busy_in, 1),
                             "cpu_in_ms": round(cyc_in / cpms, 2), "busy_out_ms": round(busy_out, 1),
                             "cpu_out_ms": round(cyc_out / cpms, 2)})
        res["hover"] = rows
        # moves inside one item (no hover change): the cost of a plain mouse move
        x, y, w, hh = items[0][1]
        post_move(hwnd, x + 5, y + hh // 2); until_idle(h, quiet=0.2)
        c0 = cycles(h)
        for i in range(100):
            post_move(hwnd, x + 5 + (i % 20), y + hh // 2); time.sleep(0.004)
        until_idle(h)
        res["plain_move_cpu_ms_each"] = round((cycles(h) - c0) / cpms / 100, 3)
        # wheel over the Recent list
        lists = [n["box"] for n in nodes if n["role"] == "LIST" and n["box"][3] > 120]
        if lists:
            lx, ly, lw, lh = max(lists, key=lambda b: b[2])
            sx, sy = lx + lw // 2, ly + lh // 2
            post_move(hwnd, sx, sy); until_idle(h, quiet=0.2)
            wheel = []
            for i in range(12):
                w_, _, _ = target_at(hwnd, sx, sy)
                delta = -120 if i < 6 else 120
                u.PostMessageW(w_, WM_MOUSEWHEEL, (delta & 0xFFFF) << 16, (sy & 0xFFFF) << 16 | (sx & 0xFFFF))
                busy, cyc = until_idle(h)
                wheel.append({"busy_ms": round(busy, 1), "cpu_ms": round(cyc / cpms, 2)})
                time.sleep(0.1)
            res["wheel"] = wheel
        # resize steps, CPU measured with cycles
        for label, widths, height in (("wide", range(1700, 1480, -20), 1000), ("narrow", range(1250, 1030, -20), 680)):
            u.ShowWindow(hwnd, 9); time.sleep(0.8)
            u.SetWindowPos(hwnd, None, 40, 20, widths[0], height, 0x14); until_idle(h, quiet=0.3)
            steps = []
            for wdt in list(widths)[1:]:
                c0, t = cycles(h), time.perf_counter()
                u.SetWindowPos(hwnd, None, 40, 20, wdt, height, 0x14)
                call = (time.perf_counter() - t) * 1000
                busy, cyc = until_idle(h)
                steps.append({"width": wdt, "setwindowpos_ms": round(call, 1), "busy_after_ms": round(busy, 1),
                              "cpu_ms": round((cycles(h) - c0) / cpms, 1)})
            res["resize_" + label] = steps
        res["memory_end"] = m.Proc(pid).memory()
    finally:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        m.stop_office(proc, m.ARGS)


main()
