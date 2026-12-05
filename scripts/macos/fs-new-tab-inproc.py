# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""In-process probe script (profile Scripts/python). Every function runs its work on the main thread
(AsyncCallback) and writes JSON to `path`: NSWindows (Space, full screen, native tabs, parent, key), the
office frames (title, visible, enabled, active), a main-thread document load / new-tab dispatch, and
switching the macOS full screen dialog adopter (hst_office.mac_full_screen_dialogs) off, a dispatch on the active
frame after the callback returned (dialogs run their own loop) and a copy of a Writer document. Evidence only."""
import ctypes
import json
import sys

import unohelper
from com.sun.star.awt import XCallback
from com.sun.star.beans import PropertyValue

_objc = ctypes.cdll.LoadLibrary("/usr/lib/libobjc.A.dylib")
ctypes.cdll.LoadLibrary("/System/Library/Frameworks/AppKit.framework/AppKit")
_objc.objc_getClass.restype = ctypes.c_void_p
_objc.objc_getClass.argtypes = [ctypes.c_char_p]
_objc.sel_registerName.restype = ctypes.c_void_p
_objc.sel_registerName.argtypes = [ctypes.c_char_p]
_SEND = ctypes.cast(_objc.objc_msgSend, ctypes.c_void_p).value


def _send(obj, sel, restype=ctypes.c_void_p, argtypes=(), *args):
    if not obj:
        return None
    fn = ctypes.CFUNCTYPE(restype, ctypes.c_void_p, ctypes.c_void_p, *argtypes)(_SEND)
    return fn(obj, _objc.sel_registerName(sel.encode()), *args)


def _text(ns):
    raw = _send(ns, "UTF8String", ctypes.c_char_p)
    return raw.decode("utf-8", "replace") if raw else ""


def _num(w):
    return _send(w, "windowNumber", ctypes.c_long) if w else None


def _numbers(array):
    n = _send(array, "count", ctypes.c_ulong) or 0
    return [_num(_send(array, "objectAtIndex:", ctypes.c_void_p, (ctypes.c_ulong,), i)) for i in range(n)]


def nswindows_rows():
    app = _send(_objc.objc_getClass(b"NSApplication"), "sharedApplication")
    windows = _send(app, "windows")
    rows = []
    for i in range(_send(windows, "count", ctypes.c_ulong) or 0):
        w = _send(windows, "objectAtIndex:", ctypes.c_void_p, (ctypes.c_ulong,), i)
        group = _send(w, "tabGroup")
        tabbed = _send(w, "tabbedWindows")
        cls = _text(_send(_send(w, "className"), "description")) if w else ""
        row = {
            "n": _num(w), "class": cls, "title": _text(_send(w, "title")),
            "visible": bool(_send(w, "isVisible", ctypes.c_bool)),
            "key": bool(_send(w, "isKeyWindow", ctypes.c_bool)),
            "main": bool(_send(w, "isMainWindow", ctypes.c_bool)),
            "active_space": bool(_send(w, "isOnActiveSpace", ctypes.c_bool)),
            "mask": _send(w, "styleMask", ctypes.c_ulong),
            "fullscreen": bool((_send(w, "styleMask", ctypes.c_ulong) or 0) & (1 << 14)),
            "level": _send(w, "level", ctypes.c_long),
            "tabbed": _numbers(tabbed) if tabbed else [],
            "tab_selected": _num(_send(group, "selectedWindow")) if group else None,
            "tabbar": bool(_send(group, "isTabBarVisible", ctypes.c_bool)) if group else None,
            "parent": _num(_send(w, "parentWindow")),
            "children": _numbers(_send(w, "childWindows")) if _send(w, "childWindows") else [],
            "frame": frame_of(w),
        }
        rows.append(row)
    app_info = {"key": _num(_send(app, "keyWindow")), "main": _num(_send(app, "mainWindow")),
                "modal": _num(_send(app, "modalWindow")), "active": bool(_send(app, "isActive", ctypes.c_bool))}
    return {"app": app_info, "windows": rows}


def frames_rows(ctx):
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    frames = desktop.getFrames()
    out = []
    for i in range(frames.getCount()):
        f = frames.getByIndex(i)
        w = f.getContainerWindow()
        text = None
        try:
            model = f.getController().getModel()
            if model.supportsService("com.sun.star.text.TextDocument"):
                text = model.getText().getString()[-40:]
            elif model.supportsService("com.sun.star.sheet.SpreadsheetDocument"):
                sel = f.getController().getSelection()
                text = "cell:" + (sel.getString() if hasattr(sel, "getString") else "?")
        except Exception:  # noqa: BLE001
            pass
        out.append({"title": f.getTitle(), "visible": w.isVisible(), "enabled": w.isEnabled(),
                    "active": f.isActive(), "text": text})
    return out


def _adopter():
    for name, mod in list(sys.modules.items()):
        if name.endswith("mac_full_screen_dialogs") and hasattr(mod, "_STATE"):
            return mod
    return None


class _Rect(ctypes.Structure):
    _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double), ("w", ctypes.c_double), ("h", ctypes.c_double)]


def frame_of(w):
    """[NSWindow frame] (arm64: a struct of four doubles comes back in registers, plain objc_msgSend)."""
    r = _send(w, "frame", _Rect)
    return [round(r.x), round(r.y), round(r.w), round(r.h)] if r else None


class _CB(unohelper.Base, XCallback):
    def __init__(self, ctx, path, work):
        self.ctx, self.path, self.work = ctx, path, work

    def notify(self, data):
        try:
            result = self.work(self.ctx)
        except Exception as error:  # noqa: BLE001
            result = {"error": repr(error)}
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=1)


def _post(path, work):
    ctx = XSCRIPTCONTEXT.getComponentContext()  # noqa: F821 - provided by the script framework
    ctx.ServiceManager.createInstanceWithContext("com.sun.star.awt.AsyncCallback", ctx).addCallback(
        _CB(ctx, path, work), None)


def state(path):
    _post(path, lambda ctx: {"ns": nswindows_rows(), "frames": frames_rows(ctx),
                             "adopter": None if _adopter() is None else repr(_adopter()._STATE.get("listener"))})


def load(path, url):
    def work(ctx):
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        desktop.loadComponentFromURL(url, "_blank", 0, ())
        return {"loaded": url}
    _post(path, work)


def new_tab(path, title_part):
    """What the tab strip "+" ends in (DocumentTabGroup::DispatchHdl): the factory URL into _blank from the frame."""
    def work(ctx):
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        frames = desktop.getFrames()
        for i in range(frames.getCount()):
            f = frames.getByIndex(i)
            if title_part in f.getTitle() and f.getContainerWindow().isVisible():
                model = f.getController().getModel()
                url = "private:factory/scalc" if model.supportsService(
                    "com.sun.star.sheet.SpreadsheetDocument") else "private:factory/swriter"
                helper = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.DispatchHelper", ctx)
                helper.executeDispatch(f, url, "_blank", 0, ())
                return {"dispatched": url, "from": f.getTitle()}
        return {"error": "no frame " + title_part}
    _post(path, work)


def to_front(path, title_part):
    def work(ctx):
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        frames = desktop.getFrames()
        for i in range(frames.getCount()):
            f = frames.getByIndex(i)
            if title_part in f.getTitle() and f.getContainerWindow().isVisible():
                f.getContainerWindow().toFront()
                f.activate()
                return {"front": f.getTitle()}
        return {"error": "no frame " + title_part}
    _post(path, work)


def disable_adopter(path):
    def work(ctx):
        mod = _adopter()
        if mod is None:
            return {"adopter": "not loaded (1.0.3 has none)"}
        listener = mod._STATE.get("listener")
        if listener is not None:
            ctx.getValueByName("/singletons/com.sun.star.frame.theGlobalEventBroadcaster") \
                .removeDocumentEventListener(listener)
        mod._STATE["listener"] = object()  # start() must not add it again
        return {"adopter": "removed" if listener is not None else "was not listening"}
    _post(path, work)


def watch(path, seconds, fix=0):
    """Every 100 ms on the main thread: a compact NSWindow row set; only changes are kept (JSON list)."""
    import threading
    import time
    ctx = XSCRIPTCONTEXT.getComponentContext()  # noqa: F821
    end = time.time() + float(seconds)
    log = []

    def snap():
        app = _send(_objc.objc_getClass(b"NSApplication"), "sharedApplication")
        rows = []
        for w in nswindows_rows()["windows"]:
            if w["title"] and "ImplGetDef" not in w["title"] or w["visible"]:
                rows.append("%s:%s%s%s%s t%s%s%s %s" % (w["n"], "V" if w["visible"] else "h", "F" if w["fullscreen"] else "",
                                                       "S" if w["active_space"] else "o", "K" if w["key"] else "",
                                                       w["tabbed"], " sel%s" % w["tab_selected"] if w["tabbed"] else "",
                                                       " BAR" if w.get("tabbar") else "",
                                                       w.get("frame")))
        fixed = []
        if int(fix):
            # Hypothesis check: the new tab joined the native full screen tab group but the previous tab is
            # still the group's selected window; select the key window (the new tab) like a fix in vcl would.
            key = _send(app, "keyWindow")
            group = _send(key, "tabGroup") if key else None
            if group and _send(key, "tabbedWindows"):
                sel = _send(group, "selectedWindow")
                if sel and sel != key:
                    _send(group, "setSelectedWindow:", None, (ctypes.c_void_p,), key)
                    fixed.append([_num(sel), _num(key)])
        return {"key": _num(_send(app, "keyWindow")), "rows": rows, "fixed": fixed}

    class _W(unohelper.Base, XCallback):
        def notify(self, data):
            try:
                s = snap()
                if not log or log[-1]["s"] != s:
                    log.append({"t": round(time.time(), 2), "s": s})
            except Exception as error:  # noqa: BLE001
                log.append({"t": round(time.time(), 2), "error": repr(error)})
            if time.time() < end:
                threading.Timer(0.02 if int(fix) else 0.1, post).start()
            else:
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(log, f, ensure_ascii=False, indent=1)

    def post():
        ctx.ServiceManager.createInstanceWithContext("com.sun.star.awt.AsyncCallback", ctx).addCallback(_W(), None)
    post()


class _Later(unohelper.Base, XCallback):
    def __init__(self, ctx, work):
        self.ctx, self.work = ctx, work

    def notify(self, data):
        try:
            self.work(self.ctx)
        except Exception:  # noqa: BLE001
            pass


def _active_frame(ctx):
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    frames = desktop.getFrames()
    for i in range(frames.getCount()):
        f = frames.getByIndex(i)
        if f.isActive() and f.getContainerWindow().isVisible():
            return f
    return desktop.getCurrentFrame()


def dispatch(path, url):
    """Dispatch url on the active frame in a later callback: a modal dialog it opens must not hold this one."""
    def run(ctx):
        helper = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.DispatchHelper", ctx)
        helper.executeDispatch(_active_frame(ctx), url, "", 0, ())

    def work(ctx):
        ctx.ServiceManager.createInstanceWithContext("com.sun.star.awt.AsyncCallback", ctx).addCallback(
            _Later(ctx, run), None)
        frame = _active_frame(ctx)
        return {"dispatching": url, "frame": frame.getTitle() if frame else None}
    _post(path, work)


def save_copy(path, url):
    """storeToURL of a Writer document (the document keeps its own location and modified state)."""
    def work(ctx):
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        frames = desktop.getFrames()
        for i in range(frames.getCount()):
            controller = frames.getByIndex(i).getController()
            model = controller.getModel() if controller is not None else None
            if model is not None and model.supportsService("com.sun.star.text.TextDocument"):
                arg = PropertyValue()
                arg.Name, arg.Value = "FilterName", "writer8"
                model.storeToURL(url, (arg,))
                return {"saved": url, "from": frames.getByIndex(i).getTitle()}
        return {"error": "no Writer document"}
    _post(path, work)
