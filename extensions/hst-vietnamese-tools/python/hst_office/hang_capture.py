# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""One capture of a frozen main thread, as privacy-filtered lines within a byte budget (hang_watch decides when).

Order is by value, so a cut loses the least useful part: what the main thread waits for and its native stack
(platform modules), the Python stacks, the last document operations (hang_activity), the last HST log entries, the
system version. Every line passes the same privacy filter as the log (error_report_filter.scrub) and the whole
capture is cut to a fixed size: it lands in the session marker and, at the next start, in diagnostics.crash of the
crash report, which the user sees in full before sending (schema 1, at most 16 KiB).
"""
import os
import platform
import sys
import threading
import time

from . import diag_log, hang_activity, hang_python_stacks
from .error_report_filter import personal_strings, scrub

BUDGET = (6000, 4000)  # UTF-8 bytes of the first capture and of the later one
LOG_HEADS = 4
LOG_TAIL = 8192
CUT = "[… cut]"


def fit(lines, budget):
    """The first lines that fit `budget` UTF-8 bytes (newlines included); CUT marks a cut (pure)."""
    out, used = [], 0
    room = budget - len(CUT.encode("utf-8")) - 1
    for line in lines:
        size = len(line.encode("utf-8")) + 1
        if used + size > room:
            out.append(CUT)
            break
        out.append(line)
        used += size
    return out


def sections(lines):
    """[(head, [indented lines])] (pure): a line that does not start with a space opens a section."""
    out = []
    for line in lines:
        if line.startswith(" ") and out:
            out[-1][1].append(line)
        else:
            out.append((line, []))
    return out


def collapse(first, later):
    """`later` with every section that has the same head and body as in `first` reduced to one line (pure): a main
    thread stuck in one place shows that once, and the budget goes to what changed."""
    seen = {head: body for head, body in sections(first)}
    out = []
    for head, body in sections(later):
        if body and seen.get(head) == body:
            out.append("%s same as capture 1" % head.rstrip(":"))
        else:
            out += [head] + body
    return out


def log_heads(text, count=LOG_HEADS):
    """The header lines (time, level, component, message) of the last `count` log entries (pure); the log is already
    filtered on disk (diag_log)."""
    heads = [line for line in text.splitlines() if line[:2] == "20" and "Z " in line[:22]]
    return [("  " + line)[:160] for line in heads[-count:]]


def _log_tail():
    directory = diag_log.known_dir()
    if not directory:
        return ""
    path = os.path.join(directory, diag_log.LOG_NAME)
    try:
        with open(path, "rb") as handle:
            handle.seek(max(0, os.path.getsize(path) - LOG_TAIL))
            return handle.read().decode("utf-8", "replace")
    except OSError:
        return ""


def system_line():
    if sys.platform == "darwin":
        return "System: macOS %s" % platform.mac_ver()[0]
    if sys.platform.startswith("linux"):
        return "System: Linux kernel %s" % platform.release()
    return ""


def prepare():
    """Load the platform module and its entry points ahead of any capture (hang_watch.prepare)."""
    if sys.platform == "win32":
        from . import hang_capture_windows, hang_win32_api  # noqa: F401 - loaded now, used at capture time
        hang_win32_api.prepare()


def native_lines(main, previous_cpu):
    """(lines, cpu) from the platform module; never raises (a capture without them still has the rest)."""
    try:
        if sys.platform == "win32":
            from . import hang_capture_windows, hang_win32_api
            if not hang_win32_api.prepare():
                return ["Native state of the main thread: not available"], None
            names = {thread.native_id: thread.name for thread in threading.enumerate()
                     if getattr(thread, "native_id", None)}
            return hang_capture_windows.capture(main["native"], names, previous_cpu)
        from . import hang_capture_posix
        return hang_capture_posix.capture(main["native"]), None
    except Exception as error:  # noqa: BLE001 - report what failed, keep the rest of the capture
        return ["Native state of the main thread: failed (%s)" % type(error).__name__], None


def capture(main, seconds, index, previous_cpu=None, now=None):
    """(lines, cpu) of capture number `index` (0, 1) after the main thread did not answer for `seconds`.
    `main` = {"ident": Python thread ident, "native": OS thread id} of the office's main thread."""
    now = time.time() if now is None else now
    lines = ["Main thread not answering for %d s (capture %d)" % (seconds, index + 1)]
    native, cpu = native_lines(main, previous_cpu)
    lines += native
    lines += hang_python_stacks.stacks(main["ident"], threading.get_ident())
    lines += hang_activity.lines(hang_activity.recent(), now)
    heads = log_heads(_log_tail())
    if heads:
        lines += ["Last HST log entries before the capture:"] + heads
    if system_line():
        lines.append(system_line())
    secrets = diag_log.known_secrets() or personal_strings()
    lines = [scrub(line, secrets) for line in lines]
    return fit(lines, BUDGET[min(index, len(BUDGET) - 1)]), cpu
