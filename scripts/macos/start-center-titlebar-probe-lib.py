# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Helpers of the macOS Start Center title bar probe (start-center-titlebar-probe.py): System Events (AX), cliclick,
screenshots, the in-process state script (start-center-titlebar-inproc.py) over UNO, and the checks of a state dump.
setup() first. Evidence only."""
import json
import os
import subprocess
import time

import uno

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
START_CENTER = "com.sun.star.comp.sfx2.BackingComp"
PID = OUT = PIPE = PROFILE = PROC = None


def setup(pid, out, pipe, profile):
    global PID, OUT, PIPE, PROFILE, PROC
    PID, OUT, PIPE, PROFILE = int(pid), out, pipe, profile
    PROC = f"(first process whose unix id is {PID})"


def log(*a):
    print(f"[{time.time() - T0:7.2f}]", *a, flush=True)


def result(name, ok, detail):
    print(f"RESULT {name}: {'PASS' if ok else 'FAIL'} - {detail}", flush=True)


def osa(script, timeout=20):
    try:
        r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def shot(name):
    subprocess.run(["screencapture", "-x", os.path.join(OUT, f"titlebar-{name}.png")], check=False)


def front():
    osa(f'tell application "System Events" to set frontmost of {PROC} to true', 8)
    time.sleep(0.5)


def ax_frame():
    """[x, y, width, height] of the process's front window in screen points (origin at the top left), or None."""
    rc, out = osa(f'tell application "System Events" to tell {PROC} to get {{position, size}} of window 1', 10)
    try:
        values = [int(float(v)) for v in out.replace("{", "").replace("}", "").split(",")]
        return values if rc == 0 and len(values) == 4 else None
    except ValueError:
        return None


def set_full_screen(on):
    rc, out = osa(f'tell application "System Events" to tell {PROC} to set value of attribute "AXFullScreen" of '
                  f'window 1 to {"true" if on else "false"}')
    log("AXFullScreen", on, rc, out)
    time.sleep(6)


def click(*commands):
    subprocess.run(["cliclick", *commands], check=False, timeout=30)
    time.sleep(1.5)


class Office:
    def __init__(self):
        ctx = uno.getComponentContext()
        resolver = ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", ctx)
        for _ in range(90):
            try:
                self.ctx = resolver.resolve(f"uno:pipe,name={PIPE};urp;StarOffice.ComponentContext")
                break
            except Exception:  # noqa: BLE001 - the office is still starting
                time.sleep(1)
        else:
            raise SystemExit("no office")
        target = os.path.join(PROFILE, "user", "Scripts", "python")
        os.makedirs(target, exist_ok=True)
        with open(os.path.join(HERE, "start-center-titlebar-inproc.py"), encoding="utf-8") as source, \
                open(os.path.join(target, "hsttitlebarprobe.py"), "w", encoding="utf-8") as copy:
            copy.write(source.read())
        self.factory = self.ctx.getValueByName(
            "/singletons/com.sun.star.script.provider.theMasterScriptProviderFactory")
        self.n = 0

    def call(self, fn, *args, wait=10.0):
        self.n += 1
        path = os.path.join(OUT, f"titlebar-{self.n:02d}-{fn}.json")
        try:
            script = self.factory.createScriptProvider("").getScript(
                f"vnd.sun.star.script:hsttitlebarprobe.py${fn}?language=Python&location=user")
            script.invoke((path, *args), (), ())
        except Exception as error:  # noqa: BLE001 - evidence only
            log("call failed", fn, repr(error))
            return {"error": repr(error)}
        end = time.time() + wait
        while time.time() < end:
            if os.path.exists(path):
                time.sleep(0.2)
                with open(path, encoding="utf-8") as handle:
                    return json.load(handle)
            time.sleep(0.2)
        log("call timeout (the main thread did not run the callback)", fn)
        return {"error": "timeout " + fn}

    def state(self, tag):
        data = self.call("state")
        log("STATE", tag, json.dumps(data, ensure_ascii=False))
        return data


def front_window(data):
    """The key NSWindow of a state dump (else the first one) and the visible office frame shown in it."""
    rows = data.get("ns") or []
    window = next((w for w in rows if w["key"]), rows[0] if rows else None)
    shown = [f for f in data.get("frames") or [] if f["visible"]]
    frame = next((f for f in shown if f["active"]), shown[0] if shown else None)
    return window, frame


def own_row(data):
    """(own title row, detail): the NSWindow has full size content, a transparent title bar and no title, and the
    vcl client area of its office frame is the whole window."""
    window, frame = front_window(data)
    if not window or not frame:
        return False, f"no window in {json.dumps(data, ensure_ascii=False)[:300]}"
    whole = abs(frame["client"][3] - window["frame"][3]) <= 1
    own = window["full_size_content"] and window["transparent_title_bar"] and window["title_hidden"] and whole
    detail = (f"controller {frame['controller']}, full size content {window['full_size_content']}, transparent "
              f"{window['transparent_title_bar']}, title hidden {window['title_hidden']}, window "
              f"{window['frame'][2]}x{window['frame'][3]}, client {frame['client'][2]}x{frame['client'][3]}")
    return own, detail


def system_title_bar(data):
    window, frame = front_window(data)
    if not window or not frame:
        return False, "no window"
    plain = not window["full_size_content"] and not window["transparent_title_bar"] and not window["title_hidden"]
    below = frame["client"][3] < window["frame"][3]
    return plain and below, (f"controller {frame['controller']}, full size content {window['full_size_content']}, "
                             f"transparent {window['transparent_title_bar']}, title hidden {window['title_hidden']}, "
                             f"window {window['frame'][2]}x{window['frame'][3]}, client "
                             f"{frame['client'][2]}x{frame['client'][3]}")


def same(a, b, slack=2):
    return a is not None and b is not None and all(abs(x - y) <= slack for x, y in zip(a, b))


def row_point(frame):
    """A point of the title row in screen points: the middle of the window's width (away from the traffic
    lights), 12 points below the top edge."""
    return frame[0] + frame[2] // 2, frame[1] + 12


def dark_mode(on):
    rc, out = osa('tell application "System Events" to tell appearance preferences to set dark mode to '
                  + ("true" if on else "false"))
    log("dark mode", on, rc, out)
    time.sleep(4)
    return rc == 0
