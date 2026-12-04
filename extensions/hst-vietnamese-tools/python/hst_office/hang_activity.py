# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The last document operations (load, save, print, close) in memory, for the hang diagnostics.

A frozen main thread cannot be asked what it was doing. The office announces every document operation on its global
event broadcaster on the main thread before it starts and after it ends (OnSave ... OnSaveDone), so the last few
announcements tell whether the freeze came while a document was loading, saving or printing. Only the event name, the
app of the document and the time are kept, in memory (RECENT); nothing is written until a hang is captured
(hang_capture), and never a document name or location.
"""
import collections
import threading
import time

from . import diag_log
from .error_report_info import app_of_module

KEEP = 12
EVENTS = frozenset((
    "OnNew", "OnLoad", "OnLoadFinished", "OnSave", "OnSaveDone", "OnSaveFailed", "OnSaveAs", "OnSaveAsDone",
    "OnSaveAsFailed", "OnCopyTo", "OnCopyToDone", "OnCopyToFailed", "OnPrint", "OnPrepareUnload", "OnUnload",
    "OnViewCreated", "OnViewClosed", "OnMailMerge", "OnMailMergeFinished", "OnStorageChanged"))
RECENT = collections.deque(maxlen=KEEP)
_LOCK = threading.Lock()
_STATE = {"listener": None}


def note(name, app, now=None):
    """Remember one document event (pure apart from the clock); other events are not kept."""
    if name in EVENTS:
        with _LOCK:
            RECENT.append((time.time() if now is None else now, name, app))


def recent():
    """[(epoch, event name, app key)] oldest first."""
    with _LOCK:
        return list(RECENT)


def lines(events, now):
    """Report lines for `events` as recent() returns them (pure): newest first, with their age."""
    if not events:
        return ["Recent document operations: none since the start"]
    out = ["Recent document operations (newest first):"]
    for when, name, app in reversed(events):
        out.append("  %s %s, %d s before this capture" % (name, app or "unknown", max(0, now - when)))
    return out


def _app(model):
    try:
        return app_of_module(model.getIdentifier())
    except Exception:  # noqa: BLE001 - a model being closed, or one without an identifier
        return "unknown"


def start(ctx):
    """OnStartApp: listen to the global event broadcaster (once per process)."""
    if _STATE["listener"] is not None:
        return
    import unohelper
    from com.sun.star.document import XDocumentEventListener

    class _Listener(unohelper.Base, XDocumentEventListener):
        def documentEventOccured(self, event):  # noqa: N802 - UNO method name (sic)
            try:
                if event.EventName in EVENTS:
                    note(event.EventName, _app(event.Source))
            except Exception:  # noqa: BLE001 - never raise into the office's event broadcast
                pass

        def disposing(self, event):
            pass
    try:
        listener = _Listener()
        broadcaster = ctx.getValueByName("/singletons/com.sun.star.frame.theGlobalEventBroadcaster")
        broadcaster.addDocumentEventListener(listener)
        _STATE["listener"] = listener
    except Exception:  # noqa: BLE001 - no broadcaster: the capture goes without this part
        diag_log.exception("hang_activity", print_too=False)
