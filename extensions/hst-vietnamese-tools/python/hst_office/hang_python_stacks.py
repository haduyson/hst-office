# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The Python stack of every Python thread, as hang-capture lines (file base name, line, function; nothing else).

sys._current_frames() is read on the watching thread: it needs no help from the frozen main thread. A frozen main
thread with no Python frame was not running HST code at that moment, which is worth saying on its own. File names keep
their base name only (an extension lives under the user's profile folder); no local variable is ever read.
"""
import os
import sys
import threading

MAIN_FRAMES = 24
OTHER_FRAMES = 6
MAX_THREADS = 10


def frame_lines(frame, limit):
    """Innermost first: "  module.py:123 in function" (no locals, no source text)."""
    out = []
    while frame is not None and len(out) < limit:
        code = frame.f_code
        out.append("  %s:%d in %s" % (os.path.basename(code.co_filename.replace("\\", "/")), frame.f_lineno,
                                      code.co_name))
        frame = frame.f_back
    if frame is not None:
        out.append("  …")
    return out


def stacks(main_ident, skip_ident=None, frames=None, threads=None):
    """Lines for every Python thread, the main thread first. `frames`/`threads` default to the live ones."""
    frames = sys._current_frames() if frames is None else frames  # noqa: SLF001 - the documented way to read them
    threads = threading.enumerate() if threads is None else threads
    names = {thread.ident: (thread.name, getattr(thread, "native_id", None)) for thread in threads}
    out = []
    if main_ident in frames:
        out.append("Python on the main thread (innermost first):")
        out += frame_lines(frames[main_ident], MAIN_FRAMES)
    else:
        out.append("Python on the main thread: none (it was not running HST Python code)")
    others = [ident for ident in frames if ident not in (main_ident, skip_ident)]
    for ident in others[:MAX_THREADS]:
        name, native = names.get(ident, ("?", None))
        out.append("Python thread %s%s:" % (name, " (thread %d)" % native if native else ""))
        out += frame_lines(frames[ident], OTHER_FRAMES)
    if len(others) > MAX_THREADS:
        out.append("(%d more Python threads)" % (len(others) - MAX_THREADS))
    return out
