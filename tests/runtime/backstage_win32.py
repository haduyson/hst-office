# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Win32 helpers of the File panel checks on Windows (check-backstage-panel-visible.py,
check-backstage-print-dialogs-windows.py): the office window's handle and frame, its monitor's work area, bringing it
to the front, the process's top-level windows and a mouse drag. Physical pixels (the process is made DPI aware)."""
import ctypes
import sys
import time
from ctypes import wintypes

U = ctypes.windll.user32 if sys.platform == "win32" else None
if U:
    U.SetProcessDPIAware()
    U.GetWindow.restype = U.MonitorFromWindow.restype = wintypes.HWND  # handles, not 32-bit ints
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


class MonitorInfo(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT),
                ("dwFlags", wintypes.DWORD)]


def hwnd_of(container):
    """The top-level HWND of an office window (XSystemDependentWindowPeer, SYSTEM_WIN32: an int)."""
    import uno  # the office's, loaded by the caller
    peer = container.queryInterface(uno.getTypeByName("com.sun.star.awt.XSystemDependentWindowPeer"))
    return int(peer.getWindowHandle(uno.ByteSequence(bytes(16)), 1))


def rect_of(hwnd, visible=False):
    """[l, t, r, b]; visible: without the invisible resize borders of Windows 10/11 (DWMWA_EXTENDED_FRAME_BOUNDS)."""
    rect = wintypes.RECT()
    if not visible or ctypes.windll.dwmapi.DwmGetWindowAttribute(wintypes.HWND(hwnd), 9, ctypes.byref(rect),
                                                                  ctypes.sizeof(rect)):
        U.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(rect))
    return [rect.left, rect.top, rect.right, rect.bottom]


def area_of(hwnd):
    left, top, right, bottom = rect_of(hwnd)
    return max(0, right - left) * max(0, bottom - top)


def work_area(hwnd):
    info = MonitorInfo(ctypes.sizeof(MonitorInfo))
    U.GetMonitorInfoW(wintypes.HMONITOR(U.MonitorFromWindow(wintypes.HWND(hwnd), 2)), ctypes.byref(info))
    return [info.rcWork.left, info.rcWork.top, info.rcWork.right, info.rcWork.bottom]


def frame_and_work_area(container):
    """Windows: (the window's visible frame, its monitor's work area); elsewhere (None, None)."""
    if not U:
        return None, None
    hwnd = hwnd_of(container)
    return rect_of(hwnd, visible=True), work_area(hwnd)


def to_front(container):
    """Windows: the office window comes to the front of the desktop (the console may show other windows)."""
    if U:
        hwnd = wintypes.HWND(hwnd_of(container))
        U.keybd_event(0x12, 0, 0, 0)  # an Alt press lets this process set the foreground window
        U.keybd_event(0x12, 0, 2, 0)
        U.ShowWindow(hwnd, 5)  # SW_SHOW
        U.SetForegroundWindow(hwnd)
        time.sleep(0.5)


def focus_taskbar():
    """The shell's task bar takes the foreground: a switch to another application that opens no window."""
    U.keybd_event(0x12, 0, 0, 0)
    U.keybd_event(0x12, 0, 2, 0)
    U.SetForegroundWindow(U.FindWindowW("Shell_TrayWnd", None))


def pid_of(hwnd):
    pid = wintypes.DWORD()
    U.GetWindowThreadProcessId(wintypes.HWND(hwnd), ctypes.byref(pid))
    return pid.value


def windows_of(pid):
    """Visible top-level windows of the process, in z-order (topmost first)."""
    found = []
    U.EnumWindows(WNDENUMPROC(lambda h, _: (U.IsWindowVisible(h) and pid_of(h) == pid and found.append(h)) or True), 0)
    return found


def title_of(hwnd):
    buffer = ctypes.create_unicode_buffer(256)
    U.GetWindowTextW(wintypes.HWND(hwnd), buffer, 256)
    return buffer.value


def owner_chain(hwnd):
    """[(hwnd, class, title)] of the window's owners, nearest first (GW_OWNER)."""
    chain = []
    while (hwnd := U.GetWindow(wintypes.HWND(hwnd), 4)) and len(chain) < 8:
        name = ctypes.create_unicode_buffer(128)
        U.GetClassNameW(wintypes.HWND(hwnd), name, 128)
        chain.append((hwnd, name.value, title_of(hwnd)))
    return chain


def above(dialog, main):
    """True when dialog comes before main in the z-order."""
    hwnd = dialog
    while hwnd:
        hwnd = U.GetWindow(wintypes.HWND(hwnd), 2)  # GW_HWNDNEXT
        if hwnd == main:
            return True
    return False


def drag(hwnd, dx=150, dy=100):
    """Drags the title bar with the mouse (real input) and returns the window's move."""
    before = rect_of(hwnd)
    x, y = before[0] + 120, before[1] + 12  # on the caption, clear of the icon and the buttons
    U.SetForegroundWindow(wintypes.HWND(hwnd))
    U.SetCursorPos(x, y)
    time.sleep(0.3)
    U.mouse_event(0x0002, 0, 0, 0, 0)  # left down
    for step in range(1, 11):
        U.SetCursorPos(x + dx * step // 10, y + dy * step // 10)
        time.sleep(0.05)
    U.mouse_event(0x0004, 0, 0, 0, 0)  # left up
    time.sleep(0.5)
    after = rect_of(hwnd)
    return after[0] - before[0], after[1] - before[1]
