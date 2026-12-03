# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Taking and giving back the locks of one test PC for one owner (console lock, plus the shared desktop lock of the
hst-office-ba project on HST5), on top of a backend from console_lock_backends.py. Used by console_lock.py."""
from datetime import datetime
import sys
import time

DESKTOP_LOCK_HOSTS = ("hst5",)
STALE_MINUTES = 120
# desktop-lock.ps1 (hst-office-ba) deletes a desktop lock older than 45 minutes inside its own acquire. Calling acquire
# then would remove someone else's lock, so past this age (5 minutes of margin for clock skew) it is not called at all.
DESKTOP_HANDS_OFF_MINUTES = 40


def log(message):
    print(f"{time.strftime('%H:%M:%S')} {message}", file=sys.stderr, flush=True)


def describe_holder(line):
    """`BUSY|LOCKED holder age-minutes since` -> `held by holder since since (age min)`."""
    parts = line.split(None, 3)
    if len(parts) == 4 and parts[2].isdigit():
        return f"held by {parts[1]} since {parts[3]} ({parts[2]} min)"
    return line


def warn_if_stale(host, line):
    """`BUSY|LOCKED holder age-minutes since`: warn, never remove, when the holder is past STALE_MINUTES."""
    parts = line.split(None, 3)
    if len(parts) == 4 and parts[0] in ("BUSY", "LOCKED") and parts[2].isdigit() and int(parts[2]) >= STALE_MINUTES:
        age = int(parts[2])
        log(f"WARNING {host}: console lock held by {parts[1]} since {parts[3]} ({age // 60} h {age % 60} min). "
            "Not removed: ask that agent or the owner to release it.")


class LockSession:
    """Acquire/release of every lock of one host for one owner; remembers what it holds so release is exact."""

    def __init__(self, lock_backend, host, owner):
        self.backend, self.host, self.owner = lock_backend, host, owner
        self.held_console = self.held_desktop = False
        self.refused_by = None

    def _try_once(self):
        rc, line = self.backend.console(self.host, "acquire", self.owner)
        if rc == 0 and line.startswith(f"ACQUIRED {self.owner} "):
            self.held_console = True
        elif rc == 3 and line.startswith("BUSY "):
            warn_if_stale(self.host, line)
            return f"console lock busy: {describe_holder(line)}"
        else:
            # Unknown answer (ssh dropped, script error): the lock may or may not exist; removing our own is safe.
            self.backend.console(self.host, "release", self.owner)
            return f"console lock call failed: {line}"
        if self.host not in DESKTOP_LOCK_HOSTS:
            return None
        old_holder = self._old_desktop_holder()
        if old_holder:
            self.release()
            return f"desktop lock (hst-office-ba) {old_holder}: left untouched, waiting for its holder to release it"
        rc, text = self.backend.desktop(self.host, "acquire", self.owner)
        if rc == 0 and text.splitlines()[-1].startswith(f"ACQUIRED {self.owner}"):
            self.held_desktop = True
            return None
        # Never hold the console lock while waiting for the shared desktop lock. The desktop release also covers an
        # unknown answer that may have created the lock; that script only ever removes the owner's own lock.
        self.held_desktop = True
        self.release()
        return f"desktop lock (hst-office-ba) not taken: {text.splitlines()[-1] if text else rc}"

    def _old_desktop_holder(self):
        """'held by X since T' when another owner's desktop lock is too old (or of unknown age) to call acquire."""
        rc, text = self.backend.desktop(self.host, "status")
        parts = text.splitlines()[0].split() if rc == 0 and text else []
        if len(parts) < 2 or parts[0] != "LOCKED" or parts[1] == self.owner:
            return None
        try:
            age = (datetime.now() - datetime.fromisoformat(parts[2])).total_seconds() / 60
        except (IndexError, ValueError):
            age = None
        if age is not None and age < DESKTOP_HANDS_OFF_MINUTES:
            return None
        return f"held by {parts[1]} since {parts[2] if len(parts) > 2 else '?'} (older than {DESKTOP_HANDS_OFF_MINUTES} min)"

    def acquire(self, wait_seconds, poll_seconds):
        deadline = time.monotonic() + wait_seconds
        while True:
            problem = self._try_once()
            if problem is None:
                log(f"{self.host}: lock held by {self.owner}" + (" (console + desktop)" if self.held_desktop else ""))
                return True
            log(f"{self.host}: {problem}")
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                log(f"STOP {self.host}: lock not acquired within {wait_seconds} s; nothing was run")
                return False
            time.sleep(min(poll_seconds, remaining))

    def assume_partially_held(self):
        """After an interruption in the middle of a lock call: either lock may exist. Releasing is safe because the
        scripts only ever remove a lock that names this owner."""
        self.held_console, self.held_desktop = True, self.host in DESKTOP_LOCK_HOSTS

    def release(self):
        """Release what this session holds. True when nothing of the owner's is left; a console lock that now
        belongs to someone else is left alone and recorded in `refused_by`."""
        ok = True
        if self.held_desktop:
            rc, text = self.backend.desktop(self.host, "release", self.owner)
            last = text.splitlines()[-1] if text else ""
            self.held_desktop = not (rc == 0 and last in ("RELEASED", "NOT-OWNER"))
            if self.held_desktop:
                log(f"ERROR {self.host}: desktop lock release failed: {text}")
                ok = False
        if self.held_console:
            rc, line = self.backend.console(self.host, "release", self.owner)
            if rc == 4 and line.startswith("NOT-OWNER "):
                self.refused_by = line[10:]
                log(f"WARNING {self.host}: console lock belongs to {self.refused_by}, not {self.owner}; left untouched")
                self.held_console = False
            elif rc == 0 and line.startswith(("RELEASED", "FREE")):
                self.held_console = False
            else:
                log(f"ERROR {self.host}: console lock release failed: {line}")
                ok = False
        return ok
