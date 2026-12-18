"""Start Center title bar, menu bar and search field on Windows, with real input (console session).

sc_chrome_check.py --instdir DIR --work DIR --out DIR --port N [--label NAME] [--no-input]
Writes OUT/LABEL-results.json, screen grabs OUT/LABEL-*.bmp and MSAA dumps OUT/LABEL-msaa-*.json.
--no-input: only what needs no keyboard or mouse (hit tests, title bar info, MSAA, window messages).
"""
import argparse
import ctypes
import json
import os
import struct
import subprocess
import sys
import time
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
kernel32 = ctypes.windll.kernel32
user32.SetProcessDpiAwarenessContext.restype = wintypes.BOOL
user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # per monitor v2: physical pixels everywhere
user32.SendMessageW.restype = ctypes.c_ssize_t
user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.GetClipboardData.restype = ctypes.c_void_p
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]

WM_NCHITTEST, WM_GETTITLEBARINFOEX = 0x84, 0x33F
HT = {1: "CLIENT", 2: "CAPTION", 8: "MINBUTTON", 9: "MAXBUTTON", 20: "CLOSE", 12: "TOP", 13: "TOPLEFT", 14: "TOPRIGHT",
      10: "LEFT", 11: "RIGHT", 15: "BOTTOM"}
NO_PROMPTS = [("/org.openoffice.Office.HSTUpdate", "AutoCheck", "false"),
              ("/org.hasontech.hstoffice.UpdateCheck", "AutoCheck", "false")]


class TITLEBARINFOEX(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcTitleBar", wintypes.RECT), ("rgstate", wintypes.DWORD * 6),
                ("rgrect", wintypes.RECT * 6)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class _U(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("pad", ctypes.c_byte * 32)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", _U)]


def send(*inputs):
    array = (INPUT * len(inputs))(*inputs)
    return user32.SendInput(len(inputs), array, ctypes.sizeof(INPUT))


def key(vk, up=False):
    i = INPUT(type=1)
    i.u.ki = KEYBDINPUT(wVk=vk, wScan=0, dwFlags=2 if up else 0, time=0, dwExtraInfo=0)
    return i


def char(c, up=False):
    i = INPUT(type=1)
    i.u.ki = KEYBDINPUT(wVk=0, wScan=ord(c), dwFlags=4 | (2 if up else 0), time=0, dwExtraInfo=0)  # UNICODE
    return i


def press(*vks):
    """vks held in order, released in reverse."""
    send(*[key(v) for v in vks], *[key(v, True) for v in reversed(vks)])
    time.sleep(0.35)


def type_text(text):
    for c in text:
        send(char(c), char(c, True))
        time.sleep(0.06)
    time.sleep(0.4)


def mouse_to(x, y):
    user32.SetCursorPos(int(x), int(y))
    time.sleep(0.25)


def click(x, y, double=False):
    mouse_to(x, y)
    for _ in range(2 if double else 1):
        down, up = INPUT(type=0), INPUT(type=0)
        down.u.mi = MOUSEINPUT(0, 0, 0, 0x2, 0, 0)
        up.u.mi = MOUSEINPUT(0, 0, 0, 0x4, 0, 0)
        send(down, up)
        time.sleep(0.08)
    time.sleep(0.6)


def drag(x0, y0, x1, y1):
    mouse_to(x0, y0)
    down, up = INPUT(type=0), INPUT(type=0)
    down.u.mi = MOUSEINPUT(0, 0, 0, 0x2, 0, 0)
    up.u.mi = MOUSEINPUT(0, 0, 0, 0x4, 0, 0)
    send(down)
    time.sleep(0.3)
    for step in range(1, 11):
        mouse_to(x0 + (x1 - x0) * step / 10, y0 + (y1 - y0) * step / 10)
    send(up)
    time.sleep(0.8)


def rect(hwnd):
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    return [r.left, r.top, r.right, r.bottom]


def client_origin(hwnd):
    p = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(p))
    r = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(r))
    return p.x, p.y, r.right, r.bottom


def hit(hwnd, x, y):
    lparam = ((int(y) & 0xFFFF) << 16) | (int(x) & 0xFFFF)
    code = user32.SendMessageW(hwnd, WM_NCHITTEST, 0, lparam)
    return HT.get(code, str(code))


def titlebar_info(hwnd):
    info = TITLEBARINFOEX()
    info.cbSize = ctypes.sizeof(TITLEBARINFOEX)
    user32.SendMessageW(hwnd, WM_GETTITLEBARINFOEX, 0, ctypes.addressof(info))
    rr = lambda r: [r.left, r.top, r.right, r.bottom]  # noqa: E731
    return {"titlebar": rr(info.rcTitleBar), "states": list(info.rgstate),
            "min": rr(info.rgrect[2]), "max": rr(info.rgrect[3]), "close": rr(info.rgrect[5])}


def grab(path, box):
    """Screen pixels of box (left, top, right, bottom) as a 24-bit BMP."""
    left, top, right, bottom = box
    width, height = right - left, bottom - top
    screen = user32.GetDC(None)
    memory = gdi32.CreateCompatibleDC(screen)
    bitmap = gdi32.CreateCompatibleBitmap(screen, width, height)
    gdi32.SelectObject(memory, bitmap)
    gdi32.BitBlt(memory, 0, 0, width, height, screen, left, top, 0x00CC0020 | 0x40000000)
    stride = (width * 3 + 3) & ~3
    header = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, stride * height, 0, 0, 0, 0)
    buffer = ctypes.create_string_buffer(stride * height)
    bmi = ctypes.create_string_buffer(header + b"\0" * 16)
    gdi32.GetDIBits(memory, bitmap, 0, height, buffer, bmi, 0)
    with open(path, "wb") as handle:
        handle.write(b"BM" + struct.pack("<IHHI", 54 + len(buffer.raw), 0, 0, 54) + header + buffer.raw)
    gdi32.DeleteObject(bitmap)
    gdi32.DeleteDC(memory)
    user32.ReleaseDC(None, screen)


def clipboard_text():
    for _ in range(10):
        if user32.OpenClipboard(None):
            break
        time.sleep(0.1)
    try:
        handle = user32.GetClipboardData(13)  # CF_UNICODETEXT
        if not handle:
            return None
        pointer = kernel32.GlobalLock(handle)
        try:
            return ctypes.wstring_at(pointer)
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()


def msaa(hwnd, path):
    done = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                           os.path.join(HERE, "sc-msaa.ps1"), "-Hwnd", str(hwnd)],
                          capture_output=True, timeout=180)
    text = done.stdout.decode("utf-8", "replace").strip()
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text or done.stderr.decode("utf-8", "replace"))
    try:
        return json.loads(text)
    except ValueError:
        return {"titlebar": [], "client": []}


def a11y_nodes(window):
    """The UNO accessible contexts below window (a toolkit window hands its XAccessible out as a property)."""
    stack = [window.getProperty("XAccessible").getAccessibleContext()]
    while stack:
        context = stack.pop()
        if context is None:
            continue
        yield context
        try:
            for i in range(min(context.getAccessibleChildCount(), 400)):
                child = context.getAccessibleChild(i)
                if child is not None:
                    stack.append(child.getAccessibleContext())
        except Exception:  # noqa: BLE001
            continue


def front(hwnd):
    """The office window on top of everything (the console has other windows open), and active."""
    import windows_gui_input
    user32.SetWindowPos(hwnd, wintypes.HWND(-1), 0, 0, 0, 0, 0x3 | 0x10)  # topmost, no move or size, no activate
    windows_gui_input.foreground(hwnd)
    time.sleep(0.6)
    return user32.GetForegroundWindow() == hwnd


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--instdir", required=True)
    parser.add_argument("--work", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--port", type=int, default=2600)
    parser.add_argument("--label", default="sc")
    parser.add_argument("--no-input", action="store_true")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    import hst_gui_windows
    import windows_gui_dialogs
    import uno
    TEXT = uno.getConstantByName("com.sun.star.accessibility.AccessibleRole.TEXT")
    results = {"label": args.label, "checks": []}
    stem = os.path.join(args.out, args.label)

    def check(name, ok, detail=None):
        results["checks"].append({"name": name, "ok": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + name + ("" if detail is None else f"  {detail}"), flush=True)

    office = hst_gui_windows.Office(args.instdir, args.work, args.port, config=NO_PROMPTS, ui=True)
    office.start()
    try:
        frame = office.desktop().findFrame("_blank", 0)
        container = frame.getContainerWindow()
        module = office.smgr.createInstanceWithArgumentsAndContext("com.sun.star.frame.StartModule", (container,),
                                                                   office.ctx)
        frame.setComponent(module, module)
        module.attachFrame(frame)
        container.setVisible(True)
        time.sleep(3)
        hwnd = windows_gui_dialogs.dialog_hwnd(container)
        results["hwnd"] = hwnd
        dpi = user32.GetDpiForWindow(hwnd) or 96
        scale = dpi / 96.0
        results["scale"] = scale
        user32.ShowWindow(hwnd, 9)  # restore
        user32.SetWindowPos(hwnd, None, int(40 * scale), int(10 * scale), int(1100 * scale), int(680 * scale), 0x14)
        time.sleep(2)
        check("the Start Center is in front", front(hwnd))

        # the title row: the caption, the three buttons, the top sizing edge, the canvas below
        ox, oy, cw, ch = client_origin(hwnd)
        win = rect(hwnd)
        results["window"] = win
        results["client"] = [ox, oy, cw, ch]
        row = round(32 * scale)
        button = round(46 * scale)
        expect = [("caption", ox + cw // 2, oy + row // 2, "CAPTION"),
                  ("minimize", ox + cw - button * 5 // 2, oy + row // 2, "MINBUTTON"),
                  ("maximize", ox + cw - button * 3 // 2, oy + row // 2, "MAXBUTTON"),
                  ("close", ox + cw - button // 2, oy + row // 2, "CLOSE"),
                  ("top edge", ox + cw // 2, oy + 1, "TOP"),
                  ("canvas", ox + cw // 2, oy + row + round(200 * scale), "CLIENT"),
                  ("logo", ox + round(60 * scale), oy + row + round(30 * scale), "CLIENT")]
        for name, x, y, want in expect:
            got = hit(hwnd, x, y)
            check(f"NCHITTEST {name}", got == want, f"{got} at {x},{y}")
        check("client starts at the window's top (no system caption)", oy - win[1] <= round(2 * scale),
              f"client top {oy}, window top {win[1]}")
        info = titlebar_info(hwnd)
        results["titlebarinfo"] = info
        check("WM_GETTITLEBARINFOEX: the row and the buttons where they are drawn",
              info["titlebar"][3] - info["titlebar"][1] == row and info["close"][2] == ox + cw
              and info["close"][0] == ox + cw - button, info)
        grab(stem + "-normal.bmp", win)
        tree = msaa(hwnd, stem + "-msaa-normal.json")
        names = [(n.get("Role"), n.get("Name")) for n in tree.get("titlebar", [])]
        check("MSAA title bar has the caption buttons", sum(1 for role, _ in names if role == 43) >= 3, names)
        search = [n for n in tree.get("client", []) if n.get("Role") == 42]
        check("MSAA: one editable text (the search field) with its name", len(search) == 1, search)
        menubars = [n for n in tree.get("client", []) if n.get("Role") == 2 and n.get("H", 0) > 0
                    and not (n.get("State", 0) & 0x8000)]
        check("MSAA: no menu bar shown", not menubars, menubars)

        if not args.no_input:
            # hover: the close button turns red; the maximize button (Windows 11 shows Snap Layouts)
            mouse_to(ox + cw - button // 2, oy + row // 2)
            time.sleep(0.8)
            grab(stem + "-hover-close.bmp", [ox + cw - 3 * button, oy, ox + cw, oy + row])
            mouse_to(ox + cw - button * 3 // 2, oy + row // 2)
            time.sleep(2.0)
            grab(stem + "-hover-max-flyout.bmp", [max(0, ox + cw - round(420 * scale)), oy, ox + cw + round(60 * scale),
                                                   oy + round(260 * scale)])
            mouse_to(ox + cw // 2, oy + round(300 * scale))
            time.sleep(0.6)

            # maximize and restore with the drawn buttons
            click(ox + cw - button * 3 // 2, oy + row // 2)
            time.sleep(1.5)
            zoomed = bool(user32.IsZoomed(hwnd))
            check("maximize button maximizes", zoomed)
            mx, my, mw, mh = client_origin(hwnd)
            grab(stem + "-maximized-top.bmp", [mx, my, mx + mw, my + round(120 * scale)])
            check("maximized: the row stays on screen", my >= 0, [mx, my])
            check("NCHITTEST maximized restore button", hit(hwnd, mx + mw - button * 3 // 2, my + row // 2) == "MAXBUTTON")
            click(mx + mw - button * 3 // 2, my + row // 2)
            time.sleep(1.5)
            check("restore button restores", not user32.IsZoomed(hwnd))

            # the caption drags the window; a double-click maximizes and restores
            before = rect(hwnd)
            ox, oy, cw, ch = client_origin(hwnd)
            drag(ox + cw // 2, oy + row // 2, ox + cw // 2 + round(120 * scale), oy + row // 2 + round(60 * scale))
            after = rect(hwnd)
            check("dragging the caption moves the window",
                  after[0] - before[0] > round(100 * scale) and after[1] - before[1] > round(40 * scale), [before, after])
            ox, oy, cw, ch = client_origin(hwnd)
            click(ox + cw // 2, oy + row // 2, double=True)
            time.sleep(1.2)
            check("double-click on the caption maximizes", user32.IsZoomed(hwnd))
            mx, my, mw, mh = client_origin(hwnd)
            click(mx + mw // 2, my + row // 2, double=True)
            time.sleep(1.2)
            check("double-click again restores", not user32.IsZoomed(hwnd))

            # Aero Snap: Win+Left puts the window on the left half of the work area
            front(hwnd)
            press(0x5B, 0x25)
            time.sleep(1.5)
            snapped = rect(hwnd)
            work = wintypes.RECT()
            user32.SystemParametersInfoW(0x30, 0, ctypes.byref(work), 0)
            half = (work.right - work.left) // 2
            check("Win+Left snaps to the left half", abs(snapped[0] - work.left) <= round(10 * scale)
                  and abs((snapped[2] - snapped[0]) - half) <= round(24 * scale), [snapped, [work.left, work.right]])
            grab(stem + "-snapped.bmp", [work.left, work.top, work.right, work.bottom])
            user32.ShowWindow(hwnd, 9)
            user32.SetWindowPos(hwnd, None, int(40 * scale), int(10 * scale), int(1100 * scale), int(680 * scale), 0x14)
            time.sleep(1.5)
            front(hwnd)
            ox, oy, cw, ch = client_origin(hwnd)

            # the menu bar: F10 shows it with its first menu highlighted, Escape hides it again
            click(ox + cw // 2, oy + row + round(8 * scale))  # the empty band below the caption
            press(0x79)  # F10
            time.sleep(0.8)
            grab(stem + "-menu-f10.bmp", [ox, oy, ox + cw, oy + round(140 * scale)])
            tree = msaa(hwnd, stem + "-msaa-menu.json")
            bars = [n for n in tree.get("client", []) if n.get("Role") == 2 and n.get("H", 0) > 0]
            items = [n.get("Name") for n in tree.get("client", []) if n.get("Role") == 12 and n.get("H", 0) > 0]
            check("F10 shows the menu bar, its menus readable", bars and len(items) >= 4, items[:12])
            press(0x28)  # Down: the first menu opens
            time.sleep(0.8)
            grab(stem + "-menu-open.bmp", [ox, oy, ox + round(520 * scale), oy + round(520 * scale)])
            press(0x1B)
            press(0x1B)
            press(0x1B)
            time.sleep(1.0)
            tree = msaa(hwnd, stem + "-msaa-after-escape.json")
            bars = [n for n in tree.get("client", []) if n.get("Role") == 2 and n.get("H", 0) > 0
                    and not (n.get("State", 0) & 0x8000)]
            check("Escape hides the menu bar again", not bars, bars)
            press(0x12)  # Alt alone
            time.sleep(0.8)
            tree = msaa(hwnd, stem + "-msaa-alt.json")
            bars = [n for n in tree.get("client", []) if n.get("Role") == 2 and n.get("H", 0) > 0]
            check("Alt shows the menu bar", bool(bars))
            press(0x1B)
            press(0x1B)
            time.sleep(0.8)

            # the search field: Telex as Unikey and EVKey type it (the letter taken back with Backspace and
            # sent with its mark), then the clipboard keys
            field = None
            for context in a11y_nodes(container):
                try:
                    if context.getAccessibleRole() == TEXT:
                        field = context
                        break
                except Exception:  # noqa: BLE001
                    continue
            check("the search field is in the accessible tree", field is not None)
            if field is not None:
                box = field.getLocationOnScreen()
                size = field.getSize()
                click(box.X + size.Width // 2, box.Y + size.Height // 2)
                for text, backs in (("Tie", 0), ("ê", 1), ("ế", 1), ("ng Vie", 0), ("ê", 1),
                                    ("ệ", 1), ("t", 0)):
                    for _ in range(backs):
                        press(0x08)
                    type_text(text)
                value = field.getText()
                check("Telex as Unikey types it: Tiếng Việt", value == "Tiếng Việt", value)
                grab(stem + "-search-typed.bmp", [box.X - round(60 * scale), box.Y - round(14 * scale),
                                                  box.X + size.Width + round(14 * scale),
                                                  box.Y + size.Height + round(14 * scale)])
                press(0x11, 0x41)  # Ctrl+A
                grab(stem + "-search-selected.bmp", [box.X - round(60 * scale), box.Y - round(14 * scale),
                                                     box.X + size.Width + round(14 * scale),
                                                     box.Y + size.Height + round(14 * scale)])
                press(0x11, 0x43)  # Ctrl+C
                check("Ctrl+A, Ctrl+C copies the text", clipboard_text() == value, clipboard_text())
                press(0x11, 0x58)  # Ctrl+X
                check("Ctrl+X empties the field", field.getText() == "", field.getText())
                press(0x11, 0x56)  # Ctrl+V
                check("Ctrl+V puts it back", field.getText() == value, field.getText())
                press(0x11, 0x5A)  # Ctrl+Z
                check("Ctrl+Z undoes the paste", field.getText() == "", field.getText())
                press(0x11, 0x56)
                tree = msaa(hwnd, stem + "-msaa-search.json")
                search = [n for n in tree.get("client", []) if n.get("Role") == 42]
                check("MSAA value of the search field (what NVDA reads)",
                      bool(search) and search[0].get("Value") == value, search[:1])
        user32.SetWindowPos(hwnd, wintypes.HWND(-2), 0, 0, 0, 0, 0x3 | 0x10)  # not topmost any more
        with open(stem + "-results.json", "w", encoding="utf-8") as handle:
            json.dump(results, handle, ensure_ascii=False, indent=1)
    finally:
        office.stop()
    failed = [c["name"] for c in results["checks"] if not c["ok"]]
    print(f"{len(results['checks']) - len(failed)} passed, {len(failed)} failed", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
