# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Test-only macro for check-hang-diagnostics.py: copied into a scratch profile's Scripts/python folder, never part of
the product. hang_sendmessage and hang_critical_section freeze the office's main thread on purpose; report writes the
crash report preview that the next start would offer, built by the dialog's own functions. Nothing is sent."""
import ctypes
import sys
import threading
import time
from ctypes import wintypes as wt

import unohelper
from com.sun.star.awt import XCallback

_HOLD = {}


def _ctx():
    return XSCRIPTCONTEXT.getComponentContext()  # noqa: F821 - provided by the office's script runtime


class _Run(unohelper.Base, XCallback):
    def __init__(self, fn):
        self.fn = fn

    def notify(self, data):
        try:
            self.fn()
        except Exception as error:  # noqa: BLE001 - kept for report() to write
            _HOLD["error"] = repr(error)


def _post(fn):
    """Runs fn on the main thread through the office's AsyncCallback queue."""
    ctx = _ctx()
    ctx.ServiceManager.createInstanceWithContext("com.sun.star.awt.AsyncCallback", ctx).addCallback(_Run(fn), None)


def _write(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def hang_sendmessage(*_args):
    """Main thread: SendMessage to a window of another program that stopped pumping messages."""
    def block():
        user32 = ctypes.WinDLL("user32")
        user32.FindWindowW.restype = wt.HWND
        hwnd = user32.FindWindowW(None, "hst-hang-test-target")
        user32.SendMessageW.argtypes = (wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)
        user32.SendMessageW(hwnd, 0x0000, 0, 0)
    _post(block)
    return "ok"


def hang_critical_section(*_args):
    """Main thread: EnterCriticalSection held by another thread of this process (an in-process lock hang)."""
    k32 = ctypes.WinDLL("kernel32")
    section = ctypes.create_string_buffer(64)
    k32.InitializeCriticalSection(section)
    _HOLD["section"] = section
    held = threading.Event()

    def holder():
        k32.EnterCriticalSection(section)
        held.set()
        time.sleep(3600)
    threading.Thread(target=holder, name="hang-test-holder", daemon=True).start()
    held.wait(5)
    _post(lambda: k32.EnterCriticalSection(section))
    return "ok"


def report(path, *_args):
    """The crash report the next start would offer, from the previous session's marker: the same functions as the
    dialog (crash_facts, build_payload, preview_text). Nothing is sent."""
    crash = sys.modules["hst_office.error_report_crash"]
    diag = sys.modules["hst_office.diag_crash"]
    payload_mod = sys.modules["hst_office.error_report_payload"]
    state = {"crashed": False, "session": False, "modules": [], "session_marker": diag.STATE["previous"]}
    text, app = crash.crash_facts(state)
    payload = payload_mod.build_payload(payload_mod.new_report_id(), "crash", payload_mod.utc_now(),
                                        {"version": "test", "build": "test"}, payload_mod.os_info(), "vi-VN", app,
                                        diagnostics={"crash": text})
    _write(path, payload_mod.preview_text(payload) + "\n\nschema_errors=" + repr(payload_mod.schema_errors(payload))
           + "\nmacro_error=" + repr(_HOLD.get("error")))
    return "ok"


g_exportedScripts = (hang_sendmessage, hang_critical_section, report)
