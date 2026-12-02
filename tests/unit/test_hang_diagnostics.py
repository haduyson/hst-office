# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""What a frozen main thread leaves for the next start's crash report: when it is captured, what a capture holds,
what it must never hold, and how large it may grow.

The 1.0.4 Writer hangs on Windows reached HASON TECH as "Application Hang" without any stack: the user ended a "not
responding" office and nothing said where its main thread was. The heartbeat thread now captures the wait chain, the
native and Python stacks and the last document operations after HANG_AFTER seconds without an answer.
"""
import json
import os
import struct
import sys
import tempfile
import threading
import types
import unittest

import _paths  # noqa: F401


class _StubModule(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        value = type(name, (), {})
        setattr(self, name, value)
        return value


for _name in ("uno", "unohelper", "com", "com.sun", "com.sun.star", "com.sun.star.lang", "com.sun.star.task",
              "com.sun.star.awt", "com.sun.star.document"):
    sys.modules.setdefault(_name, _StubModule(_name))

from hst_office import diag_crash, diag_log, hang_activity, hang_capture, hang_capture_posix  # noqa: E402
from hst_office import hang_python_stacks, hang_unwind_x64 as unwind, hang_wait_chain, hang_watch  # noqa: E402
from hst_office import session_facts  # noqa: E402
from hst_office.error_report_payload import LIMITS, build_payload, schema_errors  # noqa: E402

BASE = 0x7FF600000000
STACK = 0x10000


class FakeImage:
    """A module with a .pdata of (begin, end, unwind rva) and UNWIND_INFO bytes at given rvas."""

    def __init__(self, name, functions, unwind_infos, size=0x10000):
        self.name, self.base, self.size = name, BASE, size
        self.pdata = b"".join(struct.pack("<III", *entry) for entry in sorted(functions))
        self.infos = unwind_infos

    def function(self, rva):
        return unwind.lookup(self.pdata, rva)

    def read(self, rva, size):
        for start, data in self.infos.items():
            if start <= rva and rva + size <= start + len(data):
                return data[rva - start:rva - start + size]
        return None


def info(codes, prolog, frame=0, flags=0, chained=None):
    """UNWIND_INFO bytes: version 1, the codes as (offset, op, op_info[, extra slots...])."""
    slots = []
    for code in codes:
        slots.append(struct.pack("<BB", code[0], code[1] | (code[2] << 4)))
        slots += [struct.pack("<H", extra) for extra in code[3:]]
    body = b"".join(slots)
    if len(slots) % 2:
        body += b"\0\0"
    data = struct.pack("<BBBB", 1 | (flags << 3), prolog, len(slots), frame) + body
    return data + (struct.pack("<III", *chained) if chained else b"")


def stack_of(*qwords):
    return unwind.StackCopy(STACK, b"".join(struct.pack("<Q", q) for q in qwords))


class UnwindTest(unittest.TestCase):
    def test_walks_push_and_alloc_then_a_leaf(self):
        # f: push rbp (ends at 1); sub rsp, 0x20 (ends at 5). Its caller g has no entry (a leaf), then main.
        image = FakeImage("mergedlo.dll", [(0x1000, 0x1100, 0x5000)],
                          {0x5000: info([(5, 2, 3), (1, 0, unwind.RBP)], prolog=5)})
        stack = stack_of(0, 0, 0, 0, 0xABCD, BASE + 0x2000, BASE + 0x3000)
        regs = {i: 0 for i in range(16)}
        regs.update({"rip": BASE + 0x1050, unwind.RSP: STACK})
        frames = unwind.walk(regs, stack, lambda address: image if BASE <= address < BASE + image.size else None)
        self.assertEqual([("mergedlo.dll", 0x1050), ("mergedlo.dll", 0x2000), ("mergedlo.dll", 0x3000)], frames)
        self.assertEqual(["mergedlo.dll +0x1050", "mergedlo.dll +0x2000", "mergedlo.dll +0x3000"],
                         unwind.format_frames(frames))

    def test_inside_the_prolog_only_the_steps_already_run_are_undone(self):
        image = FakeImage("a.dll", [(0x1000, 0x1100, 0x5000)],
                          {0x5000: info([(5, 2, 3), (1, 0, unwind.RBP)], prolog=5)})
        stack = stack_of(0x1234, BASE + 0x3000)  # only "push rbp" has run (rip at offset 1)
        regs = {"rip": BASE + 0x1001, unwind.RSP: STACK, unwind.RBP: 0}
        self.assertEqual(BASE + 0x3000, unwind.unwind_frame(regs, stack, image, 0x1001))
        self.assertEqual(0x1234, regs[unwind.RBP])
        self.assertEqual(STACK + 16, regs[unwind.RSP])

    def test_frame_pointer_and_chained_info(self):
        # child: lea rbp, [rsp+0x10] (SET_FPREG, frame register rbp, offset 1*16), chained to a parent that pushed rbx
        parent = info([(1, 0, 3)], prolog=1)
        child = info([(4, 3, 0)], prolog=4, frame=unwind.RBP | (1 << 4), flags=unwind.UNW_FLAG_CHAININFO,
                     chained=(0x1000, 0x1010, 0x5100))
        image = FakeImage("b.dll", [(0x1000, 0x1010, 0x5100), (0x1010, 0x1100, 0x5000)],
                          {0x5000: child, 0x5100: parent})
        stack = stack_of(0x77, BASE + 0x3000)
        regs = {"rip": BASE + 0x1050, unwind.RSP: STACK - 0x100, unwind.RBP: STACK + 0x10, 3: 0}
        self.assertEqual(BASE + 0x3000, unwind.unwind_frame(regs, stack, image, 0x1050))
        self.assertEqual(0x77, regs[3])

    def test_a_cut_or_garbage_stack_ends_the_walk_without_error(self):
        image = FakeImage("c.dll", [(0x1000, 0x1100, 0x5000)], {0x5000: info([(4, 1, 0, 0x4000)], prolog=4)})
        regs = {"rip": BASE + 0x1050, unwind.RSP: STACK}
        frames = unwind.walk(regs, stack_of(1, 2),
                             lambda address: image if BASE <= address < BASE + image.size else None)
        self.assertEqual([("c.dll", 0x1050)], frames)  # the frame size points past the copy: stop, no exception
        self.assertEqual([("?", 0x42)], unwind.walk({"rip": 0x42, unwind.RSP: STACK}, stack_of(), lambda a: None))

    def test_lookup_finds_the_function_or_none(self):
        entries = ((0x10, 0x20, 1), (0x20, 0x40, 2), (0x80, 0x90, 3))
        pdata = b"".join(struct.pack("<III", b, e, u) for b, e, u in entries)
        self.assertEqual((0x20, 0x40, 2), unwind.lookup(pdata, 0x3F))
        self.assertIsNone(unwind.lookup(pdata, 0x50))
        self.assertIsNone(unwind.lookup(b"", 0x10))


class WaitChainTest(unittest.TestCase):
    NODES = [{"type": 8, "status": 3, "pid": 100, "tid": 7, "switches": 12},
             {"type": 2, "status": 6},
             {"type": 8, "status": 3, "pid": 4242, "tid": 9, "switches": 3},
             {"type": 4, "status": 6},
             {"type": 8, "status": 3, "pid": 100, "tid": 11, "switches": 40}]

    def test_names_another_program_by_its_file_name_only(self):
        asked = []

        def process_name(pid):
            asked.append(pid)
            return r"C:\Users\nguyenvana\AppData\Local\Tool\HoldClip.exe"
        lines = hang_wait_chain.lines(self.NODES, False, 100, 7, lambda tid: "", process_name)
        text = "\n".join(lines)
        self.assertEqual([4242], asked)  # only the process in the chain, never this one
        self.assertIn("thread 9 of another program: HoldClip.exe", text)
        self.assertNotIn("nguyenvana", text)
        self.assertNotIn("Users", text)
        self.assertIn("  main thread (blocked), 12 context switches", text)
        self.assertIn("SendMessage to a window of another thread (owned)", text)

    def test_cycle_unknown_access_and_threads_of_this_process(self):
        lines = hang_wait_chain.lines(self.NODES, True, 100, 7, lambda tid: "hst-worker<1>", lambda pid: "")
        self.assertIn("a deadlock cycle", lines[0])
        self.assertIn("thread 9 of another program: (no access)", "\n".join(lines))
        self.assertIn("thread 11 (hst-worker_1_) of this process", "\n".join(lines))
        self.assertEqual([11], hang_wait_chain.blocking_threads(self.NODES, 100, 7))
        self.assertEqual(["Wait chain of the main thread: not available"],
                         hang_wait_chain.lines([], False, 100, 7, None, None))

    def test_safe_name(self):
        self.assertEqual("spoolsv.exe", hang_wait_chain.safe_name(r"C:\Windows\System32\spoolsv.exe"))
        self.assertEqual("a_b.exe", hang_wait_chain.safe_name("/x/a\"b.exe"))
        self.assertEqual(64, len(hang_wait_chain.safe_name("x" * 200 + ".exe")))


class PythonStacksTest(unittest.TestCase):
    def test_base_names_and_main_thread_first(self):
        started, release = threading.Event(), threading.Event()

        def blocked_in_hst_code():
            started.set()
            release.wait(5)
        worker = threading.Thread(target=blocked_in_hst_code, name="hst-test-worker")
        worker.start()
        started.wait(5)
        try:
            lines = hang_python_stacks.stacks(worker.ident)
        finally:
            release.set()
            worker.join()
        self.assertEqual("Python on the main thread (innermost first):", lines[0])
        self.assertIn("  test_hang_diagnostics.py", "\n".join(lines[1:]))
        self.assertTrue(any("in blocked_in_hst_code" in line for line in lines[1:]), lines)
        self.assertTrue(all("/" not in line and "\\" not in line for line in lines), lines)
        self.assertTrue(any(line.startswith("Python thread MainThread") for line in lines), lines)

    def test_a_main_thread_outside_python_says_so(self):
        lines = hang_python_stacks.stacks(-1, frames={}, threads=[])
        self.assertEqual(["Python on the main thread: none (it was not running HST Python code)"], lines)


class CaptureTest(unittest.TestCase):
    def setUp(self):
        self.saved = hang_capture.native_lines
        hang_activity.RECENT.clear()

    def tearDown(self):
        hang_capture.native_lines = self.saved
        hang_activity.RECENT.clear()

    def test_every_line_passes_the_privacy_filter(self):
        hang_capture.native_lines = lambda main, cpu: ([
            r"  thread 9 of another program: C:\Users\nguyenvana\Desktop\Báo cáo.docx", "  mergedlo.dll +0x2284ecd"], 5)
        hang_activity.note("OnSave", "writer", now=1000)
        lines, cpu = hang_capture.capture({"ident": threading.get_ident(), "native": 1}, 15.4, 0, now=1003)
        text = "\n".join(lines)
        self.assertEqual(5, cpu)
        self.assertEqual("Main thread not answering for 15 s (capture 1)", lines[0])
        self.assertNotIn("nguyenvana", text)
        self.assertNotIn("Báo cáo", text)
        self.assertIn("mergedlo.dll +0x2284ecd", text)
        self.assertIn("  OnSave writer, 3 s before this capture", text)

    def test_a_capture_stays_within_its_budget(self):
        hang_capture.native_lines = lambda main, cpu: (["  frame %d" % i + " x" * 100 for i in range(500)], None)
        for index, budget in enumerate(hang_capture.BUDGET):
            lines, _cpu = hang_capture.capture({"ident": 0, "native": 1}, 61, index)
            self.assertLessEqual(len("\n".join(lines).encode("utf-8")), budget)
            self.assertEqual(hang_capture.CUT, lines[-1])

    def test_a_failing_platform_part_keeps_the_rest(self):
        def broken(*_args):
            raise OSError("no")
        saved = hang_capture_posix.capture
        hang_capture_posix.capture = broken
        try:
            lines, _cpu = hang_capture.native_lines({"native": 1}, None)
        finally:
            hang_capture_posix.capture = saved
        if sys.platform != "win32":
            self.assertEqual(["Native state of the main thread: failed (OSError)"], lines)

    def test_a_later_capture_keeps_only_what_changed(self):
        first = ["Main thread not answering for 15 s (capture 1)", "Wait chain of the main thread (1 nodes):",
                 "  main thread (blocked), 10 context switches", "Native stack of the main thread (top first):",
                 "  win32u.dll +0x15a7", "  mergedlo.dll +0x10", "Main thread CPU time: 5 ms"]
        later = ["Main thread not answering for 60 s (capture 2)", "Wait chain of the main thread (1 nodes):",
                 "  main thread (blocked), 12 context switches", "Native stack of the main thread (top first):",
                 "  win32u.dll +0x15a7", "  mergedlo.dll +0x10", "Main thread CPU time: 5 ms; 0 ms since the previous"]
        self.assertEqual(later[:3] + ["Native stack of the main thread (top first) same as capture 1", later[-1]],
                         hang_capture.collapse(first, later))

    def test_log_heads(self):
        text = ("2026-12-02T05:00:00Z INFO session: start 1.0.5\n2026-12-02T05:00:09Z ERROR dispatch: KeyError\n"
                "  Traceback (most recent call last):\n2026-12-02T05:00:10Z INFO dialog: modal\n")
        self.assertEqual(["  2026-12-02T05:00:09Z ERROR dispatch: KeyError",
                          "  2026-12-02T05:00:10Z INFO dialog: modal"],
                         hang_capture.log_heads(text, 2))


class PosixTest(unittest.TestCase):
    MAPS = ("55d0c0000000-55d0c0001000 r--p 00000000 08:01 1 /opt/hst/program/soffice.bin\n"
            "7f0000000000-7f0000100000 r-xp 00028000 08:01 2 /usr/lib/x86_64-linux-gnu/libc.so.6\n"
            "7f0000200000-7f0000201000 rw-p 00000000 00:00 0 \n")

    def test_syscall_and_module(self):
        line = hang_capture_posix.syscall_line("202 0x1 0x2 0x3 0x4 0x5 0x6 0x7ffd0000 0x7f0000000010", self.MAPS,
                                               "x86_64")
        self.assertEqual("System call: futex, made from libc.so.6 +0x28010", line)
        self.assertEqual("System call: none (running in user mode)",
                         hang_capture_posix.syscall_line("running", self.MAPS, "x86_64"))
        self.assertEqual("", hang_capture_posix.module_of(self.MAPS, 0x7F0000200010))

    def test_state(self):
        stat = "1234 (soffice.bin) S 1 2 3 4 5 6 7 8 9 10 250 50 0 0"
        self.assertEqual("Thread state: sleeping; CPU time 3000 ms", hang_capture_posix.state_line(stat, 100))

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux /proc")
    def test_live_thread(self):
        lines = hang_capture_posix.capture(threading.get_native_id())
        self.assertTrue(lines[0].startswith("Thread state: running"), lines)


class WatchTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(hang_watch.STATE)
        hang_watch.STATE.update(main={"ident": 1, "native": 2}, posted=None, episode=None, captures=0, cpu=None,
                                answered=None)
        self.stored, self.taken = [], []

    def tearDown(self):
        hang_watch.STATE.clear()
        hang_watch.STATE.update(self.saved)

    def take(self, main, seconds, index, previous_cpu):
        self.taken.append((int(seconds), index, previous_cpu))
        return ["capture %d" % index], 100 * (index + 1)

    def store(self, fields):
        self.stored.append(json.loads(json.dumps(fields)))
        return True

    def check(self, waiting, now):
        hang_watch.check(waiting, now=now, take=self.take, store=self.store)

    def test_captures_at_the_threshold_and_once_more_late(self):
        hang_watch.posted(now=0, wall=1000)
        self.assertEqual(10, hang_watch.next_wait(10, False, now=0))
        self.assertEqual(10, hang_watch.next_wait(10, True, now=0))
        self.assertAlmostEqual(5, hang_watch.next_wait(10, True, now=10))
        self.check(True, 14.9)
        self.assertEqual([], self.taken)
        self.check(True, 15.0)
        self.assertEqual([(15, 0, None)], self.taken)
        self.assertEqual({"since": 1000, "captures": [{"after": 15, "lines": ["capture 0"]}]},
                         self.stored[-1][hang_watch.KEY])
        self.assertAlmostEqual(10, hang_watch.next_wait(10, True, now=15))
        self.check(True, 59)
        self.check(True, 60)
        self.assertEqual([(15, 0, None), (60, 1, 100)], self.taken)
        self.assertEqual(10, hang_watch.next_wait(10, True, now=60))
        self.check(True, 200)
        self.assertEqual(2, len(self.taken))  # two per episode

    def test_an_answer_closes_the_episode_with_its_length(self):
        hang_watch.posted(now=0, wall=1000)
        self.check(True, 16)
        hang_watch.answered(now=23.5)
        self.check(False, 24)
        self.assertEqual(23, self.stored[-1][hang_watch.KEY]["answered_after"])
        self.check(False, 34)
        self.assertEqual(2, len(self.stored))
        hang_watch.posted(now=34, wall=1034)  # the next beat answers in time: no capture, nothing stored
        hang_watch.answered(now=34.1)
        self.check(False, 44)
        self.assertEqual(2, len(self.stored))

    def test_no_capture_without_the_main_thread_or_beyond_the_session_limit(self):
        hang_watch.STATE["main"] = None
        hang_watch.posted(now=0, wall=1000)
        self.check(True, 30)
        hang_watch.STATE.update(main={"ident": 1, "native": 2}, captures=hang_watch.MAX_CAPTURES)
        self.check(True, 30)
        self.assertEqual([], self.taken)
        self.assertEqual(10, hang_watch.next_wait(10, True, now=30))


class ReportTest(unittest.TestCase):
    def previous(self, captures, answered=None):
        record = {"since": 1794566000, "captures": captures}
        if answered is not None:
            record["answered_after"] = answered
        return {"ended": "hang", "started": 1794565990, "beat": 1794565995, "apps": ["writer"], "active": "writer",
                "modified": 0, "loading": 0, "signature": "", "session_end": "", "version": "1.0.5",
                "hang": {"time": 1794566070, "text": "Application Hang (soffice 1.0.5.10000)"}, "system": [],
                "unresponsive": record}

    def test_the_crash_report_shows_the_captures(self):
        lines = diag_crash.facts(self.previous([{"after": 15, "lines": ["Main thread not answering for 15 s",
                                                                        "  mergedlo.dll +0x10"]}]))
        text = "\n".join(lines)
        self.assertIn("Main thread stopped answering: 2026-11-13T10:33:20Z (10 s after the start); "
                      "not answering at the last capture", text)
        self.assertIn("  mergedlo.dll +0x10", text)
        recovered = session_facts.hang_facts(self.previous([], answered=42))
        self.assertIn("answered again after 42 s", recovered[0])

    def test_the_largest_captures_keep_the_report_within_schema_1(self):
        big = [{"after": 15, "lines": ["x" * 400] * 200}, {"after": 60, "lines": ["y" * 400] * 200}]
        lines = session_facts.hang_facts(self.previous(big))
        self.assertLessEqual(len("\n".join(lines).encode("utf-8")), session_facts.HANG_BYTES + 20)
        self.assertEqual("[… cut]", lines[-1])
        crash = "\n".join(["Previous session: ended abnormally"] + diag_crash.facts(self.previous(big)))
        payload = build_payload("3f2b8c1e-9a4d-4e6f-8b7a-0c1d2e3f4a5b", "crash", "2026-12-02T05:00:00Z",
                                {"version": "1.0.5", "build": "10000"},
                                {"family": "windows", "version": "Windows 11", "arch": "x86_64"}, "vi-VN", "writer",
                                diagnostics={"crash": crash})
        self.assertEqual([], schema_errors(payload))
        self.assertLessEqual(len(payload["diagnostics"]["crash"].encode("utf-8")), LIMITS["crash"])
        self.assertNotIn("[… đã cắt bớt", payload["diagnostics"]["crash"])

    def test_a_damaged_record_is_ignored(self):
        for record in (None, "x", {"captures": "x"}, {"captures": [None, 3]}, {"since": "x", "captures": []},
                       {"captures": [{"lines": "abc"}]}):
            previous = dict(self.previous([]), unresponsive=record)
            self.assertLessEqual(len(session_facts.hang_facts(previous)), 1)

    def test_the_marker_carries_the_record_to_the_next_start(self):
        with tempfile.TemporaryDirectory() as folder:
            diag_log.configure(folder, secrets=[])
            try:
                diag_crash.STATE["closed"] = False
                with open(os.path.join(folder, diag_crash.MARKER), "w", encoding="utf-8") as handle:
                    json.dump({"started": 1794565990, "pid": 1, "version": "1.0.5"}, handle)
                record = {"since": 1794566000, "captures": [{"after": 15, "lines": ["a"]}]}
                self.assertTrue(diag_crash.update_marker({hang_watch.KEY: record}))
                previous = diag_crash.previous_session(system="Plan9", boot=0)
                self.assertEqual(record, previous["unresponsive"])
            finally:
                diag_log.configure(None, None)


class ActivityTest(unittest.TestCase):
    def tearDown(self):
        hang_activity.RECENT.clear()

    def test_keeps_document_operations_only_and_a_bounded_number(self):
        hang_activity.note("OnFocus", "writer", now=1)
        for i in range(hang_activity.KEEP + 3):
            hang_activity.note("OnSave", "writer", now=10 + i)
        hang_activity.note("OnPrint", "calc", now=40)
        events = hang_activity.recent()
        self.assertEqual(hang_activity.KEEP, len(events))
        self.assertNotIn("OnFocus", [name for _when, name, _app in events])
        self.assertEqual("  OnPrint calc, 2 s before this capture", hang_activity.lines(events, 42)[1])
        self.assertEqual(["Recent document operations: none since the start"], hang_activity.lines([], 0))


if __name__ == "__main__":
    unittest.main()
