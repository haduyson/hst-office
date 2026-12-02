# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Helpers of check-windows-sheets-developer-views.py (run with the office's python.exe on an interactive desktop):
a gated right click, the dispatch state of a command, the accessible root of a document window, its ribbon tabs and
named buttons, and the screen centre of the status bar's view buttons item."""
import os
import time

import windows_gui as wg
import windows_gui_guard as guard
import windows_gui_input as wi

_RIGHTDOWN, _RIGHTUP = 0x0008, 0x0010


def role(name):
    import uno
    return uno.getConstantByName("com.sun.star.accessibility.AccessibleRole." + name)


def right_click(x, y):
    """Right click at screen pixel (x, y), only on a window of the office the check started."""
    wi.mouse_move(x, y)
    guard.check_point(x, y)
    wi._send(wi._mouse(_RIGHTDOWN), wi._mouse(_RIGHTUP))  # noqa: SLF001 - the gated SendInput of windows_gui_input
    time.sleep(1.0)


def named_values(**values):
    import uno
    out = []
    for name, value in values.items():
        item = uno.createUnoStruct("com.sun.star.beans.NamedValue")
        item.Name, item.Value = name, value
        out.append(item)
    return tuple(out)


def command_state(office, frame, command):
    """(enabled, state) of a command in frame, None when the frame does not offer it (a status listener's first
    event, which the office sends while the listener is added)."""
    import unohelper
    from com.sun.star.frame import XStatusListener
    from com.sun.star.util import URL

    class Listener(unohelper.Base, XStatusListener):
        def __init__(self):
            self.seen = None

        def statusChanged(self, event):
            self.seen = (event.IsEnabled, event.State)

        def disposing(self, _event):
            pass

    url = URL()
    url.Complete = command
    _ok, url = office.service("com.sun.star.util.URLTransformer").parseStrict(url)
    dispatch = frame.queryDispatch(url, "", 0)
    if dispatch is None:
        return None
    listener = Listener()
    dispatch.addStatusListener(listener, url)
    dispatch.removeStatusListener(listener, url)
    return listener.seen


def view_of(office, frame):
    """"normal", "page-layout", "page-break" or "preview", as the dispatch states of the print preview, the Page
    Layout view and the page break mode tell."""
    preview = command_state(office, frame, ".uno:PrintPreview")
    if preview and preview[0] and preview[1] is True:
        return "preview"
    layout = command_state(office, frame, ".uno:PageLayoutMode")
    if layout and layout[0] and layout[1] is True:
        return "page-layout"
    breaks = command_state(office, frame, ".uno:PagebreakMode")
    return "page-break" if breaks and breaks[0] and breaks[1] is True else "normal"


def accessible_root(frame):
    """The accessible root of the frame's window: the ribbon sits in the window's border, beside the container
    window, so the container's accessible is followed up to the top."""
    window = frame.getContainerWindow()
    try:
        node = window if window.getAccessibleContext() else None
    except AttributeError:
        node = window.getProperty("XAccessible")
    while node is not None:
        parent = node.getAccessibleContext().getAccessibleParent()
        if parent is None:
            return node
        node = parent
    return window


def buttons(root):
    """Names of the showing buttons under root (evidence when a click finds nothing)."""
    roles, out = {role(r) for r in BUTTONS}, []
    for context, _depth in wg.walk(root, limit=24):
        try:
            if context.getAccessibleRole() in roles and wg.showing(context) and context.getAccessibleName():
                out.append(context.getAccessibleName())
        except Exception:  # noqa: BLE001
            continue
    return out


def tabs(root):
    """Names of the ribbon's page tabs that show, left to right."""
    found = []
    for context, _depth in wg.walk(root):
        try:
            if context.getAccessibleRole() == role("PAGE_TAB") and wg.showing(context) \
                    and context.getSize().Width > 1:
                found.append((context.getLocationOnScreen().X, context.getAccessibleName()))
        except Exception:  # noqa: BLE001 - widgets come and go
            continue
    return [name for _x, name in sorted(found)]


BUTTONS = ("PUSH_BUTTON", "BUTTON_MENU", "BUTTON_DROPDOWN", "TOGGLE_BUTTON")


def click_named(root, name, role_names=BUTTONS):
    """Clicks the centre of the first showing accessible `name` of one of `role_names` (a ribbon button of any kind by
    default); its screen position, or None."""
    roles = {role(r) for r in ((role_names,) if isinstance(role_names, str) else role_names)}
    for context, _depth in wg.walk(root, limit=24):
        try:
            if context.getAccessibleName() != name or context.getAccessibleRole() not in roles \
                    or not wg.showing(context):
                continue
            point, size = context.getLocationOnScreen(), context.getSize()
        except Exception:  # noqa: BLE001
            continue
        wg.click(point.X + size.Width // 2, point.Y + size.Height // 2)
        time.sleep(1.5)
        return point.X, point.Y
    return None


def view_item(root, from_end=3):
    """(x, y, width) of the status bar's view buttons item on screen: the third item from the end, before the zoom
    slider and the zoom percentage (`from_end` for another bar); None without a status bar."""
    for context, _depth in wg.walk(root):
        try:
            if context.getAccessibleRole() != role("STATUS_BAR"):
                continue
            item = context.getAccessibleChild(context.getAccessibleChildCount() - from_end).getAccessibleContext()
            point, size = item.getLocationOnScreen(), item.getSize()
            return point.X + size.Width // 2, point.Y + size.Height // 2, size.Width
        except Exception:  # noqa: BLE001
            continue
    return None


# A Sheets status bar customized before the view buttons existed: the size field dropped, the zoom percentage moved
# left of the slider (the migration must keep both choices and add the buttons once, left of the slider).
CUSTOM_STATUSBAR = """<?xml version="1.0" encoding="UTF-8"?>
<statusbar:statusbar xmlns:statusbar="http://openoffice.org/2001/statusbar" xmlns:xlink="http://www.w3.org/1999/xlink">
 <statusbar:statusbaritem xlink:href=".uno:StatusDocPos" statusbar:align="left" statusbar:autosize="true" \
statusbar:width="54"/>
 <statusbar:statusbaritem xlink:href=".uno:Zoom" statusbar:align="center" statusbar:width="35"/>
 <statusbar:statusbaritem xlink:href=".uno:ZoomSlider" statusbar:align="center" statusbar:ownerdraw="true" \
statusbar:width="130"/>
</statusbar:statusbar>
"""


def custom_statusbar_path(profile):
    return os.path.join(profile, "user", "config", "soffice.cfg", "modules", "scalc", "statusbar", "statusbar.xml")


def seed_custom_statusbar(profile):
    """A new profile holding only the customized Sheets status bar."""
    import shutil
    shutil.rmtree(profile, ignore_errors=True)
    path = custom_statusbar_path(profile)
    os.makedirs(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(CUSTOM_STATUSBAR)


def custom_statusbar_commands(profile):
    """The commands of the profile's Sheets status bar file, in order."""
    import re
    with open(custom_statusbar_path(profile), encoding="utf-8") as handle:
        return re.findall(r'xlink:href="([^"]+)"', handle.read())
