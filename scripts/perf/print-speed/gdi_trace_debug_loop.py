# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Start a program under the Win32 debug API and feed its debug events to a gdi-call-tracer.py Tracer."""
import ctypes
import ctypes.wintypes as wt
import os
import subprocess
import time

from gdi_trace_win32 import DBG_CONTINUE, DBG_NOT_HANDLED, EXC_BREAKPOINT, EXC_SINGLE_STEP, k32


class StartupInfo(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("r1", wt.LPWSTR), ("desktop", wt.LPWSTR), ("title", wt.LPWSTR),
                ("x", wt.DWORD), ("y", wt.DWORD), ("xs", wt.DWORD), ("ys", wt.DWORD), ("xc", wt.DWORD),
                ("yc", wt.DWORD), ("fill", wt.DWORD), ("flags", wt.DWORD), ("show", wt.WORD),
                ("r2", wt.WORD), ("r3", ctypes.c_void_p), ("i", wt.HANDLE), ("o", wt.HANDLE),
                ("e", wt.HANDLE)]


class ProcessInfo(ctypes.Structure):
    _fields_ = [("process", wt.HANDLE), ("thread", wt.HANDLE), ("pid", wt.DWORD), ("tid", wt.DWORD)]


def start_debugged(command, env):
    """CreateProcessW with DEBUG_ONLY_THIS_PROCESS, without the bootstrap variables of the office whose python runs
    this (another office must not inherit them) and without other offices' program folders on PATH."""
    for key, value in env.items():
        os.environ[key] = value
    for key in ("URE_BOOTSTRAP", "UNO_PATH", "PYTHONHOME", "PYTHONPATH"):
        os.environ.pop(key, None)
    target = os.path.dirname(os.path.abspath(command[0])).lower()
    os.environ["PATH"] = ";".join(p for p in os.environ.get("PATH", "").split(";")
                                  if "\\program" not in p.lower() or p.lower().startswith(target))
    start, info = StartupInfo(), ProcessInfo()
    start.cb = ctypes.sizeof(start)
    line = ctypes.create_unicode_buffer(subprocess.list2cmdline(command))
    if not k32.CreateProcessW(None, line, None, None, False, 0x2, None, None, ctypes.byref(start),
                              ctypes.byref(info)):
        raise OSError(ctypes.get_last_error(), "CreateProcessW")


def run(tracer, command, env):
    """Run command to its end under tracer; returns (seconds, exit code)."""
    start_debugged(command, env)
    tracer.t0 = time.perf_counter()
    event = ctypes.create_string_buffer(200)
    first_break = True
    exit_code = None
    u32 = lambda o: int.from_bytes(event.raw[o:o + 4], "little")  # noqa: E731
    u64 = lambda o: int.from_bytes(event.raw[o:o + 8], "little")  # noqa: E731
    while True:
        if not k32.WaitForDebugEvent(event, 0xFFFFFFFF):
            raise OSError(ctypes.get_last_error(), "WaitForDebugEvent")
        code, pid, tid = u32(0), u32(4), u32(8)
        status = DBG_CONTINUE
        if code == 3:      # CREATE_PROCESS_DEBUG_EVENT
            tracer.proc = u64(24)
            tracer.threads[tid] = u64(32)
            tracer.add_module(u64(16), u64(40))
            tracer.arm_pending()
        elif code == 2:    # CREATE_THREAD_DEBUG_EVENT
            tracer.threads[tid] = u64(16)
        elif code == 4:    # EXIT_THREAD_DEBUG_EVENT
            tracer.threads.pop(tid, None)
        elif code == 6:    # LOAD_DLL_DEBUG_EVENT
            tracer.add_module(u64(16), u64(24))
            tracer.arm_pending()
        elif code == 5:    # EXIT_PROCESS_DEBUG_EVENT
            exit_code = u32(16)
        elif code == 1:    # EXCEPTION_DEBUG_EVENT
            exc, address = u32(16), u64(32)
            if exc == EXC_BREAKPOINT and address in tracer.armed:
                tracer.on_breakpoint(tid, address)
            elif exc == EXC_BREAKPOINT and first_break:
                first_break = False
            elif exc == EXC_SINGLE_STEP and tid in tracer.stepping:
                tracer.on_single_step(tid)
            else:
                tracer.other_exceptions[f"0x{exc:x}"] += 1
                status = DBG_NOT_HANDLED
        k32.ContinueDebugEvent(pid, tid, status)
        if code == 5:
            break
    return time.perf_counter() - tracer.t0, exit_code
