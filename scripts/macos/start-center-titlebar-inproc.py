# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""In-process part of the macOS Start Center title bar probe (copied into the profile's Scripts/python).

Every function runs its work on the main thread (AsyncCallback) and writes JSON to `path`:
  state(path)              the NSWindows (style mask, full size content, transparent title bar, title shown, frame,
                           content layout rectangle) and the office frames (controller, client rectangle of the
                           container window, visible)
  load(path, url)          loads url into the frame that shows the Start Center (target _self), as the Start Center
                           opens a document
  close_document(path)     closes the document of the active frame (.uno:CloseDoc)
  new_start_center(path)   opens the Start Center in a new window
Evidence only."""
import ctypes
import json
import platform

import unohelper
from com.sun.star.awt import XCallback

_objc = ctypes.cdll.LoadLibrary("/usr/lib/libobjc.A.dylib")
ctypes.cdll.LoadLibrary("/System/Library/Frameworks/AppKit.framework/AppKit")
_objc.objc_getClass.restype = ctypes.c_void_p
_objc.objc_getClass.argtypes = [ctypes.c_char_p]
_objc.sel_registerName.restype = ctypes.c_void_p
_objc.sel_registerName.argtypes = [ctypes.c_char_p]
_SEND = ctypes.cast(_objc.objc_msgSend, ctypes.c_void_p).value
# x86_64 returns a structure of four doubles through memory: objc_msgSend_stret (ctypes passes the hidden pointer)
_SEND_RECT = (ctypes.cast(_objc.objc_msgSend_stret, ctypes.c_void_p).value if platform.machine() == "x86_64"
              else _SEND)
FULL_SCREEN = 1 << 14
FULL_SIZE_CONTENT = 1 << 15
START_CENTER = "com.sun.star.comp.sfx2.BackingComp"


class _Rect(ctypes.Structure):
    _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double), ("w", ctypes.c_double), ("h", ctypes.c_double)]


def _send(obj, sel, restype=ctypes.c_void_p, argtypes=(), *args):
    if not obj:
        return None
    fn = ctypes.CFUNCTYPE(restype, ctypes.c_void_p, ctypes.c_void_p, *argtypes)(_SEND)
    return fn(obj, _objc.sel_registerName(sel.encode()), *args)


def _text(ns):
    raw = _send(ns, "UTF8String", ctypes.c_char_p)
    return raw.decode("utf-8", "replace") if raw else ""


def _rect(obj, sel):
    """An NSRect result, [x, y, width, height] in screen points (origin at the bottom left)."""
    if not obj:
        return None
    fn = ctypes.CFUNCTYPE(_Rect, ctypes.c_void_p, ctypes.c_void_p)(_SEND_RECT)
    r = fn(obj, _objc.sel_registerName(sel.encode()))
    return [round(r.x), round(r.y), round(r.w), round(r.h)]


def nswindows():
    app = _send(_objc.objc_getClass(b"NSApplication"), "sharedApplication")
    windows = _send(app, "windows")
    rows = []
    for i in range(_send(windows, "count", ctypes.c_ulong) or 0):
        w = _send(windows, "objectAtIndex:", ctypes.c_void_p, (ctypes.c_ulong,), i)
        if not _send(w, "isVisible", ctypes.c_bool):
            continue
        mask = _send(w, "styleMask", ctypes.c_ulong) or 0
        frame = _rect(w, "frame")
        if not frame or frame[2] < 300 or frame[3] < 200:  # popups, tooltips
            continue
        rows.append({
            "n": _send(w, "windowNumber", ctypes.c_long), "title": _text(_send(w, "title")),
            "key": bool(_send(w, "isKeyWindow", ctypes.c_bool)), "mask": mask,
            "full_size_content": bool(mask & FULL_SIZE_CONTENT), "full_screen": bool(mask & FULL_SCREEN),
            "transparent_title_bar": bool(_send(w, "titlebarAppearsTransparent", ctypes.c_bool)),
            "title_hidden": _send(w, "titleVisibility", ctypes.c_long) == 1,
            "zoomed": bool(_send(w, "isZoomed", ctypes.c_bool)),
            "frame": frame, "content_layout": _rect(w, "contentLayoutRect"),
        })
    return rows


def frames(ctx):
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    found = desktop.getFrames()
    out = []
    for i in range(found.getCount()):
        f = found.getByIndex(i)
        window = f.getContainerWindow()
        controller = f.getController()
        rect = window.getPosSize()
        out.append({"title": f.getTitle(), "visible": window.isVisible(), "active": f.isActive(),
                    "controller": controller.getImplementationName() if controller is not None else None,
                    "client": [rect.X, rect.Y, rect.Width, rect.Height]})
    return out


class _CB(unohelper.Base, XCallback):
    def __init__(self, ctx, path, work):
        self.ctx, self.path, self.work = ctx, path, work

    def notify(self, data):
        try:
            result = self.work(self.ctx)
        except Exception as error:  # noqa: BLE001 - evidence: the error is the result
            result = {"error": repr(error)}
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=1)


def _post(path, work):
    ctx = XSCRIPTCONTEXT.getComponentContext()  # noqa: F821 - provided by the script framework
    ctx.ServiceManager.createInstanceWithContext("com.sun.star.awt.AsyncCallback", ctx).addCallback(
        _CB(ctx, path, work), None)


def _start_center(ctx):
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    found = desktop.getFrames()
    for i in range(found.getCount()):
        f = found.getByIndex(i)
        controller = f.getController()
        if controller is not None and controller.getImplementationName() == START_CENTER \
                and f.getContainerWindow().isVisible():
            return f
    return None


def state(path):
    _post(path, lambda ctx: {"ns": nswindows(), "frames": frames(ctx)})


def load(path, url):
    def work(ctx):
        frame = _start_center(ctx)
        if frame is None:
            return {"error": "no Start Center frame"}
        frame.loadComponentFromURL(url, "_self", 0, ())
        return {"loaded": url}
    _post(path, work)


def close_document(path):
    def work(ctx):
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        frame = desktop.getActiveFrame()
        if frame is None:
            return {"error": "no active frame"}
        helper = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.DispatchHelper", ctx)
        helper.executeDispatch(frame, ".uno:CloseDoc", "", 0, ())
        return {"closed": frame.getTitle()}
    _post(path, work)


def new_start_center(path):
    def work(ctx):
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        desktop.loadComponentFromURL("private:factory/startmodule", "_blank", 0, ())
        return {"opened": "private:factory/startmodule"}
    _post(path, work)


g_exportedScripts = (state, load, close_document, new_start_center)
