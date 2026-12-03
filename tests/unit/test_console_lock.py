# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Console lock of the GUI test PCs (tests/realwin/console_lock.py), end to end through the CLI against the simulated
backend (HST_CONSOLE_LOCK_SIMULATE): duplicate locks are refused, the lock is released when the command fails or is
interrupted, a wait that runs out exits non-zero without running anything, HST5 also needs the shared desktop lock,
and stale or foreign locks are reported but never removed."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tests/realwin/console_lock.py"


class ConsoleLockCliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.env = dict(os.environ, HST_CONSOLE_LOCK_SIMULATE=str(self.root / "pcs"),
                        HST_CONSOLE_LOCK_POLL_SECONDS="0.2")

    def cli(self, *args, timeout=30):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], env=self.env, capture_output=True,
                              text=True, timeout=timeout)

    def spawn(self, *args):
        return subprocess.Popen([sys.executable, "-I", str(SCRIPT), *args], env=self.env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)

    def lock_file(self, host="hst3", name="console-lock.txt"):
        return self.root / "pcs" / host / name

    def holder(self, host="hst3", name="console-lock.txt"):
        path = self.lock_file(host, name)
        return path.read_text().split()[0] if path.exists() else None

    def test_acquire_then_duplicate_is_refused_and_lock_kept(self):
        self.assertEqual(self.cli("acquire", "hst3", "agent-a", "0").returncode, 0)
        second = self.cli("acquire", "hst3", "agent-b", "0")
        self.assertEqual(second.returncode, 4)
        self.assertIn("console lock busy: held by agent-a since", second.stderr)
        self.assertIn("STOP hst3", second.stderr)
        self.assertEqual(self.holder(), "agent-a")
        # Same owner twice is refused as well: a second process of one agent must not share the desktop.
        self.assertEqual(self.cli("acquire", "hst3", "agent-a", "0").returncode, 4)

    def test_wait_runs_out_with_non_zero_exit_and_nothing_runs(self):
        self.cli("acquire", "hst3", "agent-a", "0")
        marker = self.root / "ran"
        started = time.monotonic()
        done = self.cli("run", "hst3", "agent-b", "2s", "--", "touch", str(marker))
        self.assertEqual(done.returncode, 4)
        self.assertGreaterEqual(time.monotonic() - started, 1.9)
        self.assertFalse(marker.exists())
        self.assertEqual(self.holder(), "agent-a")

    def test_waiter_gets_the_lock_when_it_is_released_in_time(self):
        self.cli("acquire", "hst3", "agent-a", "0")
        waiter = self.spawn("run", "hst3", "agent-b", "20s", "--", "true")
        time.sleep(1)
        self.assertEqual(self.cli("release", "hst3", "agent-a").returncode, 0)
        self.assertEqual(waiter.wait(timeout=20), 0)
        waiter.communicate()
        self.assertIsNone(self.holder())

    def test_run_releases_when_the_command_fails(self):
        done = self.cli("run", "hst3", "agent-a", "0", "--", sys.executable, "-c",
                        "import os,sys; print(os.environ['HST_CONSOLE_LOCK_OWNER'], os.environ['HST_CONSOLE_LOCK_HOST']);"
                        " sys.exit(7)")
        self.assertEqual(done.returncode, 7)
        self.assertEqual(done.stdout.strip(), "agent-a hst3")
        self.assertIsNone(self.holder())

    def test_run_releases_when_the_command_cannot_start(self):
        done = self.cli("run", "hst3", "agent-a", "0", "--", str(self.root / "missing-program"))
        self.assertEqual(done.returncode, 127)
        self.assertIsNone(self.holder())

    def test_run_releases_and_stops_the_command_on_sigterm(self):
        child_pid = self.root / "child.pid"
        runner = self.spawn("run", "hst3", "agent-a", "0", "--", sys.executable, "-c",
                            f"import os,time; open({str(child_pid)!r},'w').write(str(os.getpid())); time.sleep(60)")
        for _ in range(100):
            if child_pid.exists() and child_pid.read_text():
                break
            time.sleep(0.1)
        self.assertEqual(self.holder(), "agent-a")
        runner.send_signal(signal.SIGTERM)
        self.assertEqual(runner.wait(timeout=40), 128 + signal.SIGTERM)
        runner.communicate()
        self.assertIsNone(self.holder())
        with self.assertRaises(ProcessLookupError):
            os.kill(int(child_pid.read_text()), 0)

    def test_sigterm_while_waiting_exits_without_holding_anything(self):
        self.cli("acquire", "hst3", "agent-a", "0")
        waiter = self.spawn("acquire", "hst3", "agent-b", "30s")
        time.sleep(1)
        waiter.send_signal(signal.SIGTERM)
        self.assertEqual(waiter.wait(timeout=20), 128 + signal.SIGTERM)
        waiter.communicate()
        self.assertEqual(self.holder(), "agent-a")

    def test_hst5_needs_the_desktop_lock_too_and_gives_the_console_back_while_waiting(self):
        desktop = self.lock_file("hst5", "desktop.lock")
        desktop.parent.mkdir(parents=True)
        desktop.write_text(f"codex-ba {time.strftime('%Y-%m-%dT%H:%M:%S')}")
        busy = self.cli("acquire", "hst5", "agent-a", "1s")
        self.assertEqual(busy.returncode, 4)
        self.assertIn("desktop lock (hst-office-ba) not taken", busy.stderr)
        self.assertIsNone(self.holder("hst5"))
        self.assertEqual(self.holder("hst5", "desktop.lock"), "codex-ba")
        desktop.unlink()
        done = self.cli("run", "hst5", "agent-a", "0", "--", sys.executable, "-c",
                        f"import sys; sys.exit(0 if open({str(desktop)!r}).read().startswith('agent-a ') else 9)")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIsNone(self.holder("hst5"))
        self.assertIsNone(self.holder("hst5", "desktop.lock"))

    def test_old_desktop_lock_of_someone_else_is_never_replaced(self):
        # desktop-lock.ps1 would delete a lock older than 45 minutes inside its acquire, so acquire is not even called.
        desktop = self.lock_file("hst5", "desktop.lock")
        desktop.parent.mkdir(parents=True)
        desktop.write_text("codex-ba 2026-12-02T19:30:00")
        an_hour_ago = time.time() - 3600
        os.utime(desktop, (an_hour_ago, an_hour_ago))
        done = self.cli("run", "hst5", "agent-a", "1s", "--", "true")
        self.assertEqual(done.returncode, 4)
        self.assertIn("held by codex-ba since 2026-12-02T19:30:00 (older than 40 min): left untouched", done.stderr)
        self.assertEqual(desktop.read_text(), "codex-ba 2026-12-02T19:30:00")
        self.assertIsNone(self.holder("hst5"))

    def test_release_never_touches_someone_elses_lock(self):
        self.cli("acquire", "hst5", "agent-a", "0")
        refused = self.cli("release", "hst5", "agent-b")
        self.assertEqual(refused.returncode, 5)
        self.assertIn("belongs to agent-a", refused.stderr)
        self.assertEqual(self.holder("hst5"), "agent-a")
        self.assertEqual(self.holder("hst5", "desktop.lock"), "agent-a")
        self.assertEqual(self.cli("release", "hst5", "agent-a").returncode, 0)
        self.assertIsNone(self.holder("hst5"))
        self.assertIsNone(self.holder("hst5", "desktop.lock"))

    def test_stale_lock_is_reported_but_not_removed(self):
        self.cli("acquire", "hst3", "agent-old", "0")
        three_hours_ago = time.time() - 3 * 3600
        os.utime(self.lock_file(), (three_hours_ago, three_hours_ago))
        status = self.cli("status", "hst3")
        self.assertEqual(status.returncode, 0)
        self.assertRegex(status.stdout, r"^hst3 console: LOCKED, held by agent-old since \S+ \(18\d min\)$")
        self.assertIn("WARNING hst3: console lock held by agent-old", status.stderr)
        busy = self.cli("acquire", "hst3", "agent-b", "0")
        self.assertEqual(busy.returncode, 4)
        self.assertIn("Not removed", busy.stderr)
        self.assertEqual(self.holder(), "agent-old")

    def test_status_of_free_machines(self):
        self.assertEqual(self.cli("status", "hst3").stdout, "hst3 console: FREE\n")
        self.assertEqual(self.cli("status", "hst5").stdout,
                         "hst5 console: FREE\nhst5 desktop (hst-office-ba): FREE\n")

    def test_unreachable_machine_is_not_acquired(self):
        (self.root / "pcs" / "hst3").mkdir(parents=True)
        (self.root / "pcs" / "hst3" / "down").touch()
        done = self.cli("run", "hst3", "agent-a", "0", "--", "true")
        self.assertEqual(done.returncode, 4)
        self.assertIn("call failed", done.stderr)

    def test_only_hst3_and_hst5_and_valid_arguments(self):
        for host in ("hst1", "hst4", "hst9"):
            done = self.cli("acquire", host, "agent-a", "0")
            self.assertEqual(done.returncode, 2)
            self.assertIn("never hst1/hst4", done.stderr)
        for args in (("acquire", "hst3", "bad owner", "0"), ("acquire", "hst3", "a*", "0"),
                     ("acquire", "hst3", "agent-a", "soon"), ("run", "hst3", "agent-a", "0"),
                     ("run", "hst3", "agent-a", "--"), ("release", "hst3")):
            self.assertEqual(self.cli(*args).returncode, 2, args)
        self.assertFalse(self.lock_file().exists())


if __name__ == "__main__":
    unittest.main()
