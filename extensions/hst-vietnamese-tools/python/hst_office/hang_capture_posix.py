# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Linux: what the frozen main thread is doing, from /proc of this process (no debugger, no extra permission).

A process may read its own threads' /proc entries: the scheduler state and CPU time (stat), the kernel function the
thread sleeps in (wchan) and the system call it is in with its user-mode instruction pointer (syscall), which
/proc/self/maps turns into "module +offset". A full native stack would need a debugger attached from outside
(ptrace), which a desktop's security settings often forbid: Linux gets this top frame only. macOS has no /proc and its
thread inspection needs task ports: there the capture holds the Python stacks and the document operations only.
"""
import os
import platform

# the system calls a frozen GUI thread is usually found in, x86_64 and aarch64 numbers
SYSCALLS = {"x86_64": {0: "read", 1: "write", 7: "poll", 23: "select", 35: "nanosleep", 47: "recvmsg",
                       61: "wait4", 202: "futex", 230: "clock_nanosleep", 232: "epoll_wait", 270: "pselect6",
                       271: "ppoll", 281: "epoll_pwait"},
            "aarch64": {22: "epoll_pwait", 63: "read", 64: "write", 72: "pselect6", 73: "ppoll", 98: "futex",
                        101: "nanosleep", 115: "clock_nanosleep", 212: "recvmsg", 260: "wait4"}}
STATES = {"R": "running", "S": "sleeping", "D": "waiting in the kernel (uninterruptible)", "T": "stopped",
          "t": "stopped by a debugger", "Z": "zombie"}


def _read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read()
    except OSError:
        return ""


def module_of(maps_text, address):
    """"libc.so.6 +0x9a7c1" for `address` in /proc/self/maps text (pure); "" when it is in no mapped file."""
    for line in maps_text.splitlines():
        parts = line.split(None, 5)
        if len(parts) < 6 or not parts[5].startswith("/"):
            continue
        low, high = (int(value, 16) for value in parts[0].split("-"))
        if low <= address < high:
            offset = address - low + int(parts[2], 16)  # file offset of the mapping
            return "%s +0x%x" % (os.path.basename(parts[5].strip()), offset)
    return ""


def syscall_line(text, maps_text, machine):
    """The /proc/<tid>/syscall text as a line (pure): the call's name and where it was made from."""
    fields = (text or "").split()
    if not fields:
        return "System call: unknown"
    if fields[0] == "running":
        return "System call: none (running in user mode)"
    if fields[0] == "-1":
        return "System call: none (blocked in the kernel without one)"
    try:
        number, pc = int(fields[0]), int(fields[-1], 16)
    except ValueError:
        return "System call: unknown"
    name = SYSCALLS.get(machine, {}).get(number, "number %d" % number)
    where = module_of(maps_text, pc)
    return "System call: %s, made from %s" % (name, where or "an address outside every module")


def state_line(stat_text, ticks_per_second):
    """Scheduler state and CPU time from /proc/<tid>/stat (pure)."""
    tail = (stat_text or "").rsplit(")", 1)[-1].split()
    if len(tail) < 13:
        return "Thread state: unknown"
    state, cpu = tail[0], (int(tail[11]) + int(tail[12])) * 1000 // max(ticks_per_second, 1)
    return "Thread state: %s; CPU time %d ms" % (STATES.get(state, state), cpu)


def capture(main_tid):
    """Lines about the main thread (Linux), or the note that the platform gives nothing more (macOS)."""
    task = "/proc/self/task/%d/" % main_tid
    if not os.path.isdir(task):
        return ["Native state of the main thread: not available on this system (Python stacks only)"]
    lines = [state_line(_read(task + "stat"), os.sysconf("SC_CLK_TCK"))]
    wchan = _read(task + "wchan").strip()
    lines.append("Kernel wait: %s" % (wchan if wchan and wchan != "0" else "none"))
    lines.append(syscall_line(_read(task + "syscall"), _read("/proc/self/maps"), platform.machine()))
    return lines
