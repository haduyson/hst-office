# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Windows wait chain of the frozen main thread, as hang-capture lines (pure; hang_capture_windows reads the chain).

GetThreadWaitChain (Wait Chain Traversal) follows what a thread waits for: a critical section, a mutex, a SendMessage
to a window of another thread, an RPC/COM call into another process, and on to the thread that owns it, which may
itself wait. Windows called two of the 1.0.4 hangs "Cross-process": the end of the chain names the program the office
waited for. Privacy: a node keeps its kind and status, never the object's name (a mutex or ALPC port name can carry
anything); a thread of another process is named by the program's file name only ("spoolsv.exe": no folder, no user,
no window title), and only because that process is in the chain.
"""
import re

TYPES = {1: "critical section", 2: "SendMessage to a window of another thread", 3: "mutex",
         4: "ALPC (RPC or LPC call)", 5: "COM call", 6: "wait for a thread to end", 7: "wait for a process to end",
         8: "thread", 9: "COM activation", 10: "unknown wait", 11: "socket I/O", 12: "SMB (network file) I/O"}
STATUS = {1: "no access", 2: "running", 3: "blocked", 4: "process id only", 5: "process id only (RPCSS)",
          6: "owned", 7: "not owned", 8: "abandoned", 9: "unknown", 10: "error"}
THREAD = 8
MAX_NAME = 64
_UNSAFE = re.compile(r"[^\w.+\- ()]")


def safe_name(name):
    """A program's or thread's name reduced to its file name, at most MAX_NAME characters of a safe set (pure)."""
    base = re.split(r"[\\/]", name or "")[-1].strip()
    return _UNSAFE.sub("_", base)[:MAX_NAME]


def lines(nodes, cycle, own_pid, main_tid, thread_name, process_name):
    """Report lines (pure). `nodes`: dicts with type, status, and for a thread pid, tid, switches (the node's WaitTime
    is a tick count, not a length: it is left out).
    `thread_name(tid)` names a thread of this process ("" when unknown); `process_name(pid)` the program file of
    another process ("" when it cannot be opened): it is asked only for processes in the chain."""
    if not nodes:
        return ["Wait chain of the main thread: not available"]
    out = ["Wait chain of the main thread (%d nodes%s):" % (len(nodes), "; a deadlock cycle" if cycle else "")]
    for node in nodes:
        kind, status = TYPES.get(node["type"], "type %d" % node["type"]), STATUS.get(node["status"], "?")
        if node["type"] != THREAD:
            out.append("  %s (%s)" % (kind, status))
            continue
        if node["pid"] == own_pid:
            name = safe_name(thread_name(node["tid"]))
            who = "main thread" if node["tid"] == main_tid else "thread %d%s of this process" % (
                node["tid"], " (%s)" % name if name else "")
        else:
            name = safe_name(process_name(node["pid"]))
            who = "thread %d of another program: %s" % (node["tid"], name or "(no access)")
        out.append("  %s (%s), %d context switches" % (who, status, node["switches"]))
    return out


def blocking_threads(nodes, own_pid, main_tid, limit=2):
    """Thread ids of this process that the main thread waits for (their stacks are worth a look too), in chain order."""
    found = []
    for node in nodes:
        if node["type"] == THREAD and node["pid"] == own_pid and node["tid"] != main_tid and node["tid"] not in found:
            found.append(node["tid"])
    return found[:limit]
