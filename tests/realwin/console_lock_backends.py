# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Where console_lock.py reads and writes the locks: the test PCs themselves (RemoteBackend, through remote.py) or
local files that answer exactly like the PowerShell lock scripts (SimulatedBackend, for dry runs and unit tests).
Both return (rc, text) per call; rc None means the call itself failed and nothing is known about the lock."""
import os
from pathlib import Path
import subprocess
import time

import remote

HERE = Path(__file__).resolve().parent
CONSOLE_PS1 = HERE / "hst-console-lock.ps1"
DESKTOP_PS1 = Path(os.environ.get("HST_DESKTOP_LOCK_PS1", HERE / "desktop-lock.ps1"))
CALL_TIMEOUT = 180


class RemoteBackend:
    """Runs the lock scripts on the test PC through remote.py. Returns (rc, last output line); rc None = call failed."""

    @staticmethod
    def _call(host, script, *args):
        try:
            done = remote.run_ps(host, script, *args, timeout=CALL_TIMEOUT, check=False)
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
            return None, f"call failed: {error}"
        lines = [line.strip() for line in done.stdout.replace("\r", "").splitlines() if line.strip()]
        if done.returncode == 255 or not lines:  # 255: ssh itself failed
            return None, f"call failed rc={done.returncode}: {done.stderr.strip()[-300:]}"
        return done.returncode, "\n".join(lines)

    def console(self, host, verb, owner=""):
        rc, text = self._call(host, CONSOLE_PS1, verb, *([owner] if owner else []))
        return rc, text.splitlines()[-1] if rc is not None else text

    def desktop(self, host, verb, owner=""):
        if not DESKTOP_PS1.is_file():
            return None, f"desktop lock script missing: {DESKTOP_PS1}"
        return self._call(host, DESKTOP_PS1, verb, *([owner] if owner else []))


class SimulatedBackend:
    """Same answers as hst-console-lock.ps1 / desktop-lock.ps1 (without the YIELD turn rule), on local files
    DIR/<host>/. A file DIR/<host>/down makes every call fail like an unreachable machine."""

    def __init__(self, root):
        self.root = Path(root)

    def _lock(self, host, name):
        directory = self.root / host
        directory.mkdir(parents=True, exist_ok=True)
        if (directory / "down").exists():
            return None
        return directory / name

    @staticmethod
    def _holder(path):
        try:
            text, mtime = path.read_text(), path.stat().st_mtime
        except FileNotFoundError:
            return None
        parts = text.strip().split(None, 1) + ["?", "?"]
        return parts[0], int((time.time() - mtime) // 60), parts[1]

    def console(self, host, verb, owner=""):
        path = self._lock(host, "console-lock.txt")
        if path is None:
            return None, "call failed: simulated machine down"
        held = self._holder(path)
        if verb == "status":
            return 0, f"LOCKED {held[0]} {held[1]} {held[2]}" if held else "FREE"
        if verb == "acquire":
            since = time.strftime("%Y-%m-%dT%H:%M:%S")
            try:
                fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                held = self._holder(path) or ("?", 0, "?")
                return 3, f"BUSY {held[0]} {held[1]} {held[2]}"
            with os.fdopen(fd, "w") as handle:
                handle.write(f"{owner} {since}")
            return 0, f"ACQUIRED {owner} {since}"
        if not held:
            return 0, "FREE"
        if held[0] != owner:
            return 4, f"NOT-OWNER {held[0]} {held[2]}"
        path.unlink()
        return 0, f"RELEASED {owner}"

    def desktop(self, host, verb, owner=""):
        path = self._lock(host, "desktop.lock")
        if path is None:
            return None, "call failed: simulated machine down"
        held, marker = self._holder(path), path.with_name(f"waiting-{owner}")
        stale = ([f"STALE desktop lock of {held[0]} ({held[0]} {held[2]}) not refreshed for {held[1]} min; not removed."]
                 if held and held[1] >= 120 else [])
        if verb == "status":
            return 0, "\n".join([f"LOCKED {held[0]} {held[2]}", *stale] if held else ["FREE"])
        if verb == "acquire":  # never removes a lock, however old
            try:
                fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                marker.touch()
                return 3, "\n".join([*stale, f"BUSY {path.read_text()}"])
            with os.fdopen(fd, "w") as handle:
                handle.write(f"{owner} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
            marker.unlink(missing_ok=True)
            return 0, f"ACQUIRED {owner}"
        if verb == "refresh":
            if not held:
                return 4, "FREE"
            if held[0] != owner:
                return 4, f"NOT-OWNER {held[0]} {held[2]}"
            os.utime(path)
            return 0, f"REFRESHED {owner}"
        marker.unlink(missing_ok=True)
        if held and held[0] == owner:
            path.unlink()
            return 0, "RELEASED"
        return 0, "NOT-OWNER"


def backend():
    simulated = os.environ.get("HST_CONSOLE_LOCK_SIMULATE")
    return SimulatedBackend(simulated) if simulated else RemoteBackend()
