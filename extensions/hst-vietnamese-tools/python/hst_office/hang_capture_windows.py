# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Windows: what the frozen main thread is doing, read from the watching thread (ctypes; never a UNO call).

  * the wait chain (GetThreadWaitChain, hang_wait_chain formats it);
  * the native stack as "module +offset" (hang_native_stack_windows);
  * the top-level windows the main thread owns: class name, size, visible, enabled (a disabled document window
    and an owned visible window mean a modal dialog). Never a window title: reading one would also send a message
    to the frozen thread;
  * the main thread's CPU time (busy in a loop, or blocked).

hang_win32_api.prepare() loads every entry point beforehand on the watching thread.
"""
import ctypes
import os
from ctypes import wintypes as wt

from . import hang_wait_chain
from .hang_native_stack_windows import native_stack
from .hang_win32_api import (API, PROCESS_QUERY_LIMITED, THREAD_QUERY_LIMITED, WCT_FLAGS, WCT_MAX_NODES, WNDENUMPROC,
                             Node, open_thread)

MAX_WINDOWS = 12


def wait_chain(tid):
    """(nodes, cycle) of thread `tid`; ([], False) when Windows cannot say."""
    session = API["OpenWct"](0, None)
    if not session:
        return [], False
    try:
        nodes, count, cycle = (Node * WCT_MAX_NODES)(), wt.DWORD(WCT_MAX_NODES), wt.BOOL(False)
        if not API["GetWct"](session, 0, WCT_FLAGS, tid, ctypes.byref(count), nodes, ctypes.byref(cycle)):
            return [], False
        out = []
        for node in nodes[:min(count.value, WCT_MAX_NODES)]:
            item = {"type": node.ObjectType, "status": node.ObjectStatus}
            if node.ObjectType == hang_wait_chain.THREAD:
                thread = node.u.ThreadObject
                item.update(pid=thread.ProcessId, tid=thread.ThreadId, switches=thread.ContextSwitches)
            out.append(item)
        return out, bool(cycle.value)
    finally:
        API["CloseWct"](session)


def process_name(pid):
    """The program file name of process `pid` (no folder); "" when it cannot be opened."""
    handle = API["OpenProcess"](PROCESS_QUERY_LIMITED, False, pid)
    if not handle:
        return ""
    try:
        buffer, length = ctypes.create_unicode_buffer(1024), wt.DWORD(1024)
        if not API["QueryFullProcessImageNameW"](handle, 0, buffer, ctypes.byref(length)):
            return ""
        return hang_wait_chain.safe_name(buffer.value)
    finally:
        API["CloseHandle"](handle)


def thread_description(tid):
    """The name a thread of this process gave itself (SetThreadDescription), else ""."""
    if "GetThreadDescription" not in API:
        return ""
    handle = open_thread(tid, THREAD_QUERY_LIMITED)
    if not handle:
        return ""
    try:
        text = ctypes.c_void_p()
        if API["GetThreadDescription"](handle, ctypes.byref(text)) < 0 or not text.value:
            return ""
        try:
            return ctypes.wstring_at(text.value)
        finally:
            API["LocalFree"](text)
    finally:
        API["CloseHandle"](handle)


def thread_cpu_ms(tid):
    """User plus kernel CPU time of thread `tid` in milliseconds; None when unreadable."""
    handle = open_thread(tid, THREAD_QUERY_LIMITED)
    if not handle:
        return None
    try:
        times = [ctypes.c_ulonglong() for _ in range(4)]
        if not API["GetThreadTimes"](handle, *[ctypes.byref(t) for t in times]):
            return None
        return (times[2].value + times[3].value) // 10000
    finally:
        API["CloseHandle"](handle)


def windows_of(tid):
    """Lines about the top-level windows thread `tid` owns: class, size, visible, enabled, owned (no titles)."""
    found = []
    callback = WNDENUMPROC(lambda hwnd, _param: found.append(hwnd) or len(found) < 64)
    API["EnumThreadWindows"](tid, callback, 0)
    shown, hidden = [], 0
    for hwnd in found:
        if not API["IsWindowVisible"](hwnd):
            hidden += 1
            continue
        name, rect = ctypes.create_unicode_buffer(64), wt.RECT()
        API["GetClassNameW"](hwnd, name, 64)
        API["GetWindowRect"](hwnd, ctypes.byref(rect))
        shown.append("  %s %dx%d%s%s" % (hang_wait_chain.safe_name(name.value) or "?", rect.right - rect.left,
                                         rect.bottom - rect.top,
                                         "" if API["IsWindowEnabled"](hwnd) else ", disabled (a modal dialog runs)",
                                         ", owned (dialog)" if API["GetWindow"](hwnd, 4) else ""))
    out = ["Visible top-level windows of the main thread: %d (and %d hidden)" % (len(shown), hidden)]
    return out + shown[:MAX_WINDOWS]


def capture(main_tid, python_threads, previous_cpu=None):
    """(lines, main thread CPU ms) for the hang capture. `python_threads` maps native thread id -> Python name."""
    def thread_name(tid):
        return python_threads.get(tid) or thread_description(tid)
    nodes, cycle = wait_chain(main_tid)
    lines = hang_wait_chain.lines(nodes, cycle, os.getpid(), main_tid, thread_name, process_name)
    lines.append("Native stack of the main thread (top first):")
    lines += ["  " + frame for frame in native_stack(main_tid)]
    cpu = thread_cpu_ms(main_tid)
    if cpu is not None:
        used = "" if previous_cpu is None else "; %d ms since the previous capture" % max(0, cpu - previous_cpu)
        lines.append("Main thread CPU time: %d ms%s" % (cpu, used))
    lines += windows_of(main_tid)
    for tid in hang_wait_chain.blocking_threads(nodes, os.getpid(), main_tid):
        lines.append("Native stack of thread %d, which the main thread waits for:" % tid)
        lines += ["  " + frame for frame in native_stack(tid)[:24]]
    if API.get("windows"):
        lines.append("Windows %s" % API["windows"])
    return lines, cpu
