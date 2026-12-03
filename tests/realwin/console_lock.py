#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Console (GUI) lock of the shared Windows test PCs HST3 and HST5. Every agent that drives the desktop of these
machines holds this lock for the whole run; when it cannot get it, it stops and runs nothing.

  console_lock.py acquire HOST OWNER [WAIT]   take the lock, waiting up to WAIT (default 30m; 90s, 10m, 1h, 0 = once)
  console_lock.py run HOST OWNER [WAIT] -- COMMAND...
                                              take the lock, run COMMAND locally (for example `remote.py HOST ui ...`),
                                              release it afterwards even when COMMAND fails or this process gets
                                              SIGINT/SIGTERM/SIGHUP
  console_lock.py refresh HOST OWNER          after `acquire`: touch the HST5 desktop lock, at least every 10 minutes
  console_lock.py release HOST OWNER          release locks held by OWNER (never anybody else's)
  console_lock.py status HOST                 who holds the locks and since when

HOST is hst3 or hst5 (HST1 and HST4 are not GUI test machines for this project). OWNER is the agent name,
[A-Za-z0-9._-], up to 64 characters. The lock is C:\\hst-test\\console-lock.txt, created atomically by
hst-console-lock.ps1. On HST5, whose console is shared with the hst-office-ba project, the desktop lock of that project
(desktop-lock.ps1 next to this file, or HST_DESKTOP_LOCK_PS1) is taken as well, after the console lock; when it is busy
the console lock is given back and both are retried. `run` refreshes the desktop lock every 10 minutes while COMMAND
runs. A lock older than 2 hours (desktop: not refreshed for 2 hours) is reported as stale but never removed.

Exit codes: 0 done; 2 usage; 4 lock not acquired within WAIT (nothing ran); 5 release or refresh refused or failed;
`run` otherwise returns the exit code of COMMAND (128 + signal number when interrupted).
HST_CONSOLE_LOCK_SIMULATE=DIR replaces the test PCs by lock files under DIR (dry runs and unit tests);
HST_CONSOLE_LOCK_POLL_SECONDS sets the retry interval (default 60), HST_CONSOLE_LOCK_REFRESH_SECONDS the refresh one.
"""
import os
import re
import signal
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling modules, also under python -I
from console_lock_backends import backend  # noqa: E402
from console_lock_session import DESKTOP_LOCK_HOSTS, LockSession, describe_holder, log, warn_if_stale  # noqa: E402

HOSTS = ("hst3", "hst5")
OWNER_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
DEFAULT_WAIT = "30m"
EXIT_USAGE, EXIT_NOT_ACQUIRED, EXIT_RELEASE = 2, 4, 5


class UsageError(Exception):
    pass


class Interrupted(BaseException):
    """Raised from a signal handler so `finally` blocks release the locks."""

    def __init__(self, signum):
        super().__init__(signum)
        self.signum = signum


def parse_wait(text):
    match = re.fullmatch(r"(\d+)([smh]?)", text.strip().lower())
    if not match:
        raise UsageError(f"bad wait {text!r}: use N (minutes), Ns, Nm or Nh")
    return int(match.group(1)) * {"s": 1, "": 60, "m": 60, "h": 3600}[match.group(2)]


def check_host(host):
    host = host.lower()
    if host not in HOSTS:
        raise UsageError(f"host {host!r} refused: GUI runs use only {', '.join(HOSTS)} (never hst1/hst4)")
    return host


def check_owner(owner):
    if not OWNER_RE.match(owner):
        raise UsageError(f"bad owner {owner!r}: [A-Za-z0-9._-], up to 64 characters")
    return owner


def release_owner(lock_backend, host, owner):
    session = LockSession(lock_backend, host, owner)
    session.assume_partially_held()
    if session.release() and not session.refused_by:
        log(f"{host}: nothing held by {owner} any more")
        return 0
    return EXIT_RELEASE


def status(lock_backend, host):
    rc, line = lock_backend.console(host, "status")
    if rc == 0 and line.startswith("LOCKED "):
        print(f"{host} console: LOCKED, {describe_holder(line)}")
    else:
        print(f"{host} console: {line}" if rc == 0 else f"{host} console: unknown ({line})")
    if rc == 0:
        warn_if_stale(host, line)
    if host in DESKTOP_LOCK_HOSTS:
        rc, text = lock_backend.desktop(host, "status")
        for row in text.splitlines():
            print(f"{host} desktop (hst-office-ba): {row}")
    return 0 if rc == 0 else 1


def _raise_interrupted(signum, _frame):
    raise Interrupted(signum)


SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)


def acquire_and_keep(session, wait_seconds, poll_seconds):
    """`acquire` verb: the lock stays held on success; an interruption mid-way gives back whatever was taken."""
    previous = {sig: signal.signal(sig, _raise_interrupted) for sig in SIGNALS}
    try:
        return 0 if session.acquire(wait_seconds, poll_seconds) else EXIT_NOT_ACQUIRED
    except Interrupted as stop:
        for sig in SIGNALS:
            signal.signal(sig, signal.SIG_IGN)
        log(f"{signal.Signals(stop.signum).name} received while acquiring: giving back what was taken")
        session.assume_partially_held()
        session.release()
        return 128 + stop.signum
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


def run_locked(session, wait_seconds, poll_seconds, command):
    """Acquire, run COMMAND, always release. Signals turn into Interrupted so `finally` still releases."""
    previous = {sig: signal.signal(sig, _raise_interrupted) for sig in SIGNALS}
    child = None
    try:
        if not session.acquire(wait_seconds, poll_seconds):
            return EXIT_NOT_ACQUIRED
        if not command:
            return 0
        env = dict(os.environ, HST_CONSOLE_LOCK_HOST=session.host, HST_CONSOLE_LOCK_OWNER=session.owner)
        try:
            child = subprocess.Popen(command, env=env)
        except OSError as error:
            log(f"ERROR cannot start {command[0]}: {error}")
            return 127
        return session.wait_refreshing(child)
    except Interrupted as stop:
        log(f"{signal.Signals(stop.signum).name} received: stopping and releasing the lock")
        if child is None:
            session.assume_partially_held()
        if child is not None and child.poll() is None:
            child.send_signal(stop.signum)
            try:
                child.wait(timeout=30)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        return 128 + stop.signum
    finally:
        for sig in previous:  # no second interruption while releasing
            signal.signal(sig, signal.SIG_IGN)
        if not session.release():
            log(f"ERROR {session.host}: lock of {session.owner} may still be held; run: console_lock.py release "
                f"{session.host} {session.owner}")
        for sig, handler in previous.items():
            signal.signal(sig, handler)


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) >= 2 else EXIT_USAGE
    verb, rest = argv[1], argv[2:]
    command = []
    if verb == "run":
        if "--" not in rest:
            raise UsageError("run needs `-- COMMAND...`")
        split = rest.index("--")
        rest, command = rest[:split], rest[split + 1:]
        if not command:
            raise UsageError("run needs a COMMAND after --")
    poll = float(os.environ.get("HST_CONSOLE_LOCK_POLL_SECONDS", "60"))
    lock_backend = backend()
    if verb == "status" and len(rest) == 1:
        return status(lock_backend, check_host(rest[0]))
    if verb == "release" and len(rest) == 2:
        return release_owner(lock_backend, check_host(rest[0]), check_owner(rest[1]))
    if verb == "refresh" and len(rest) == 2:  # the desktop lock is the only one that gets refreshed
        session = LockSession(lock_backend, check_host(rest[0]), check_owner(rest[1]), held_desktop=True)
        return 0 if session.refresh() else EXIT_RELEASE
    if verb in ("acquire", "run") and len(rest) in (2, 3):
        session = LockSession(lock_backend, check_host(rest[0]), check_owner(rest[1]))
        wait = parse_wait(rest[2] if len(rest) == 3 else DEFAULT_WAIT)
        if verb == "acquire":
            return acquire_and_keep(session, wait, poll)
        return run_locked(session, wait, poll, command)
    raise UsageError(f"bad arguments for {verb!r}; see --help")


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except UsageError as error:
        print(f"console_lock.py: {error}", file=sys.stderr)
        sys.exit(EXIT_USAGE)
