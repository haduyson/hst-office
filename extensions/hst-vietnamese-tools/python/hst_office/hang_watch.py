# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Notice a frozen main thread from the heartbeat thread and capture what it is doing, for the next start's report.

The heartbeat (session_heartbeat) posts one callback to the main thread every BEAT seconds and never a second one
while the first waits. The office runs posted callbacks from every event loop, also from the loop of a modal dialog
(the office's own, HST's and Windows' file or print dialogs), so a callback that waits means the main thread is not
handling events at all. When the one posted waits HANG_AFTER seconds, the heartbeat thread captures what the main
thread is doing (hang_capture), and once more after LATE seconds if it still waits: stuck in the same place, or
moving. Each capture is stored at once in the session marker (diag_crash.update_marker): a session the user ends
from Task Manager or "not responding" leaves it for the next start, whose crash report shows it in diagnostics.crash
(session_facts.hang_facts). When the main thread answers again the episode gets its length ("answered_after") and
a log line; a later episode replaces it. A normal exit removes the marker, so a slow operation that recovered is never
reported on its own.

Measured on Windows 11 (a 14-core test PC, 1.0.4 with this module, a callback posted every 0.2 s): opening a 358-page
.docx kept one waiting 6.2 s at most, saving it as .docx 0.6 s, Tools > Options open for 12 s 0.1 s. HANG_AFTER keeps
a wide margin above that; a longer operation that ends is only logged. The heartbeat thread sleeps between beats
and wakes only at the capture times while a callback waits: no cost while the office answers.
"""
import threading
import time

from . import diag_crash, diag_log

HANG_AFTER = 15.0
LATE = 60.0
MAX_CAPTURES = 20  # per session: an office that is often slow stays cheap
KEY = "unresponsive"
STATE = {"main": None, "posted": None, "posted_wall": None, "answered": None, "episode": None, "captures": 0,
         "cpu": None, "take": None}


def prepare():
    """Heartbeat thread, at its first wake: load the capture code now, not while the main thread is frozen (an import
    or a library load then could wait for a lock the frozen thread holds)."""
    from . import hang_capture
    STATE["take"] = hang_capture.capture
    hang_capture.prepare()


def note_main_thread():
    """On the main thread: remember its Python and OS thread ids (the heartbeat callback calls it every beat)."""
    STATE["main"] = {"ident": threading.get_ident(), "native": threading.get_native_id()}


def posted(now=None, wall=None):
    """Heartbeat thread, right before it posts a callback."""
    STATE["posted"] = time.monotonic() if now is None else now
    STATE["posted_wall"] = time.time() if wall is None else wall
    STATE["answered"] = None


def answered(now=None):
    """Main thread, in the callback: only the time (the heartbeat thread does the rest)."""
    STATE["answered"] = time.monotonic() if now is None else now


def _current():
    """The episode of the callback now posted, else None."""
    episode = STATE["episode"]
    return episode if episode is not None and episode["posted"] == STATE["posted"] else None


def next_wait(beat, waiting, now=None):
    """Seconds the heartbeat thread may sleep: `beat`, or less while a callback waits and a capture is due."""
    if not waiting or STATE["posted"] is None:
        return beat
    now = time.monotonic() if now is None else now
    episode = _current()
    done = len(episode["record"]["captures"]) if episode else 0
    due = (HANG_AFTER, LATE)[done:] if STATE["captures"] < MAX_CAPTURES else ()
    if not due:
        return beat
    return max(0.2, min(beat, due[0] - (now - STATE["posted"])))


def check(waiting, now=None, take=None, store=diag_crash.update_marker):
    """Heartbeat thread, every wake: close an episode the main thread answered, or capture a due one."""
    now = time.monotonic() if now is None else now
    episode = STATE["episode"]
    if episode is not None and not episode.get("closed") and (not waiting or episode is not _current()):
        episode["closed"] = True
        if STATE["answered"] is not None and episode is _current():
            length = max(0, STATE["answered"] - episode["posted"])
            episode["record"]["answered_after"] = int(length)
            store({KEY: episode["record"]})
            diag_log.info("hang", "the main thread answered again after %d s" % length)
        return
    if not waiting or STATE["posted"] is None or STATE["main"] is None or STATE["captures"] >= MAX_CAPTURES:
        return
    episode = _current()
    index = len(episode["record"]["captures"]) if episode else 0
    age = now - STATE["posted"]
    if index >= 2 or age < (HANG_AFTER, LATE)[index]:
        return
    take = take or STATE["take"]
    if take is None:
        return  # prepare() failed: nothing to capture with
    lines, STATE["cpu"] = take(STATE["main"], age, index, STATE["cpu"] if index else None)
    if episode is not None and episode["record"]["captures"]:
        from .hang_capture import collapse
        lines = collapse(episode["record"]["captures"][0]["lines"], lines)
    if episode is None:
        episode = {"posted": STATE["posted"], "record": {"since": int(STATE["posted_wall"]), "captures": []}}
        STATE["episode"] = episode
    episode["record"]["captures"].append({"after": int(age), "lines": lines})
    STATE["captures"] += 1
    store({KEY: episode["record"]})
    if index == 0:
        diag_log.warning("hang", "the main thread has not answered for %d s; diagnostics kept for the next start" % age)
