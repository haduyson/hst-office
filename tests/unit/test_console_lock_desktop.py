# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Console lock on HST5, where the desktop lock of the hst-office-ba project (desktop-lock.ps1) is taken too, through
the CLI against the simulated backend: the console lock is never held while waiting for the desktop, the waiting
marker stays while waiting and goes when giving up, the desktop lock is refreshed while a command runs and only by its
holder, and an old desktop lock of someone else is reported STALE but never replaced. desktop-lock.ps1 itself is
checked on Windows by tests/realwin/desktop-lock-selftest.ps1."""
import os
from pathlib import Path
import sys
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_console_lock import ConsoleLockHarness  # noqa: E402


class ConsoleLockDesktopTest(ConsoleLockHarness):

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
        # desktop-lock.ps1 no longer expires locks: past 2 hours without refresh it only warns STALE, still BUSY.
        desktop = self.lock_file("hst5", "desktop.lock")
        desktop.parent.mkdir(parents=True)
        desktop.write_text("codex-ba 2026-12-02T19:30:00")
        three_hours_ago = time.time() - 3 * 3600
        os.utime(desktop, (three_hours_ago, three_hours_ago))
        done = self.cli("run", "hst5", "agent-a", "1s", "--", "true")
        self.assertEqual(done.returncode, 4)
        self.assertIn("WARNING hst5: STALE desktop lock of codex-ba", done.stderr)
        self.assertIn("desktop lock (hst-office-ba) not taken: BUSY codex-ba 2026-12-02T19:30:00", done.stderr)
        self.assertEqual(desktop.read_text(), "codex-ba 2026-12-02T19:30:00")
        self.assertIsNone(self.holder("hst5"))
        self.assertIn("STALE desktop lock of codex-ba", self.cli("status", "hst5").stdout)

    def test_waiting_marker_stays_while_waiting_and_goes_when_giving_up_or_served(self):
        desktop = self.lock_file("hst5", "desktop.lock")
        marker = self.lock_file("hst5", "waiting-agent-a")
        desktop.parent.mkdir(parents=True)
        desktop.write_text("codex-ba 2026-12-03T10:00:00")
        self.assertEqual(self.cli("acquire", "hst5", "agent-a", "1s").returncode, 4)
        self.assertFalse(marker.exists())  # gave up: the other project must not keep yielding to nobody
        waiter = self.spawn("run", "hst5", "agent-a", "20s", "--", "true")
        for _ in range(50):
            if marker.exists():
                break
            time.sleep(0.1)
        self.assertTrue(marker.exists())
        self.assertIsNone(self.holder("hst5"))  # the console lock is not held while waiting for the desktop
        desktop.unlink()
        self.assertEqual(waiter.wait(timeout=20), 0)
        waiter.communicate()
        self.assertFalse(marker.exists())

    def test_run_refreshes_the_desktop_lock_while_the_command_runs(self):
        self.env["HST_CONSOLE_LOCK_REFRESH_SECONDS"] = "0.3"
        desktop = self.lock_file("hst5", "desktop.lock")
        check = (f"import os,sys,time; p={str(desktop)!r}; t=time.time()-3600; os.utime(p,(t,t)); time.sleep(1.5);"
                 " sys.exit(0 if time.time()-os.stat(p).st_mtime < 60 else 9)")
        done = self.cli("run", "hst5", "agent-a", "0", "--", sys.executable, "-c", check)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIsNone(self.holder("hst5", "desktop.lock"))

    def test_run_reports_a_desktop_lock_taken_away_and_keeps_the_new_holder(self):
        self.env["HST_CONSOLE_LOCK_REFRESH_SECONDS"] = "0.3"
        desktop = self.lock_file("hst5", "desktop.lock")
        steal = f"import time; open({str(desktop)!r},'w').write('codex-ba 2026-12-03T10:00:00'); time.sleep(1)"
        done = self.cli("run", "hst5", "agent-a", "0", "--", sys.executable, "-c", steal)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("ERROR hst5: desktop lock (hst-office-ba) is no longer held by agent-a: NOT-OWNER codex-ba",
                      done.stderr)
        self.assertEqual(self.holder("hst5", "desktop.lock"), "codex-ba")
        self.assertIsNone(self.holder("hst5"))

    def test_refresh_verb_only_for_the_holder(self):
        self.cli("acquire", "hst5", "agent-a", "0")
        desktop = self.lock_file("hst5", "desktop.lock")
        an_hour_ago = time.time() - 3600
        os.utime(desktop, (an_hour_ago, an_hour_ago))
        self.assertEqual(self.cli("refresh", "hst5", "agent-b").returncode, 5)
        self.assertLess(desktop.stat().st_mtime, time.time() - 3000)
        self.assertEqual(self.cli("refresh", "hst5", "agent-a").returncode, 0)
        self.assertGreater(desktop.stat().st_mtime, time.time() - 60)
        self.assertEqual(self.cli("refresh", "hst3", "agent-a").returncode, 0)  # HST3 has no desktop lock
        self.assertEqual(self.cli("release", "hst5", "agent-a").returncode, 0)


if __name__ == "__main__":
    unittest.main()
