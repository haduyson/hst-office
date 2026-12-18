"""Office python: frames of the Start Center while the recent list scrolls and the window is resized, for a video.

Starts INSTALL with PROFILE (a profile prepared by scm_measure, with its long recent list), sizes the window to
1366 x 768 and captures it with PrintWindow every FRAME seconds on a second thread while the main thread turns the
wheel over the recent list (six notches down, six up, 250 ms apart) and then narrows and widens the window in 40 px
steps 50 ms apart. Frames go to OUTDIR as LABEL-NNNN.bmp with their times in LABEL-frames.txt.
Usage: scm_video.py INSTALL PROFILE OUTDIR LABEL"""
import ctypes
import os
import sys
import threading
import time

sys.path.insert(0, r"C:\hst-test\scm\repo")
import scm_measure as m  # noqa: E402
import scm_shots as s  # noqa: E402

FRAME = 0.04
u = m.user32


def recorder(hwnd, out, label, stop, times):
    start = time.perf_counter()
    while not stop.is_set():
        t = time.perf_counter()
        s.capture(hwnd, os.path.join(out, "%s-%04d.bmp" % (label, len(times))))
        times.append(round(t - start, 3))
        time.sleep(max(0.0, FRAME - (time.perf_counter() - t)))


def main():
    install, profile, out, label = sys.argv[1:5]
    os.makedirs(out, exist_ok=True)
    m.ARGS = type("A", (), {"install": install, "runtime": r"C:\hst-test\scm\repo\tests\runtime",
                            "port": 2151, "printwindow": True})()
    sys.path.insert(0, m.ARGS.runtime)
    proc, hwnd, _, _ = m.timed_start(m.ARGS, profile, label, 0)
    stop, times, thread = threading.Event(), [], None
    try:
        u.ShowWindow(hwnd, 9)
        time.sleep(0.5)
        u.SetWindowPos(hwnd, None, 0, 0, 1366, 768, 0x14)
        time.sleep(3)
        ctx = m.connect(m.ARGS)
        _, nodes = m.start_center_items(ctx)
        lists = [n["box"] for n in nodes if n["role"] == "LIST" and n["box"][3] > 120]
        x, y, w, h = max(lists, key=lambda b: b[2]) if lists else (500, 400, 600, 200)
        m.wake_display()
        m.bring_front(hwnd, profile)
        time.sleep(0.5)
        thread = threading.Thread(target=recorder, args=(hwnd, out, label, stop, times))
        thread.start()
        time.sleep(0.5)
        cx, cy = x + w // 2, y + h // 2
        u.SetCursorPos(cx, cy)
        s.hover(hwnd, cx, cy)
        time.sleep(0.5)
        for i in range(12):
            # WM_MOUSEWHEEL posted to the frame at the list: input injection does not reach a session
            # without a console
            delta = -120 if i < 6 else 120
            u.PostMessageW(hwnd, 0x020A, (delta & 0xFFFF) << 16, (cy & 0xFFFF) << 16 | (cx & 0xFFFF))
            time.sleep(0.25)
        time.sleep(0.5)
        for width in list(range(1366, 1005, -40)) + list(range(1006, 1367, 40)):
            u.SetWindowPos(hwnd, None, 0, 0, width, 768, 0x14)
            time.sleep(0.05)
        time.sleep(0.8)
    finally:
        stop.set()
        if thread:
            thread.join()
        with open(os.path.join(out, "%s-frames.txt" % label), "w") as handle:
            handle.write("\n".join(str(t) for t in times))
        m.stop_office(proc, m.ARGS)


if __name__ == "__main__":
    main()
