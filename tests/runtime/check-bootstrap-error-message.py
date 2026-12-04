#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""A broken UNO bootstrap must end the start with a message in Vietnamese and English, not a silent abort.

Before the fix, URE_BOOTSTRAP pointing to a file that does not exist made Desktop::Init throw DeploymentException
(no configuration service) and the office aborted: SIGABRT on Linux, fail-fast 0xc0000409 on Windows, no message.

Usage:
  Linux:   python3 tests/runtime/check-bootstrap-error-message.py --instdir <dir with program/> [--out DIR]
  Windows: python.exe check-bootstrap-error-message.py --install <dir with program\\> [--out DIR]
Headless only (no window, nothing to dismiss). Checks, with a fresh profile:
  1. URE_BOOTSTRAP to a missing file: the office ends within the timeout with exit code 77 (EXITHELPER_FATAL_ERROR),
     stderr carries the message in both languages and the URE_BOOTSTRAP hint, the profile's HST log
     (user/hst-office/hst-office.log) has an "ERROR startup:" entry, and no PDF is written.
  2. The same profile without the variable still converts a text file to PDF (exit 0).
On Linux as root the office runs as the build user (hstbuild). Exit 1 when a check fails.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FATAL_ERROR = 77
WINDOWS = os.name == "nt"
BUILD_USER = "hstbuild"
# Variables an office python.exe (or another image) may leak into the child; the checks set their own.
LEAKY = ("URE_BOOTSTRAP", "UNO_PATH", "PYTHONHOME", "PYTHONPATH")
RESULTS = []


def record(label, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%-4s %s%s" % ("PASS" if ok else "FAIL", label, " (%s)" % detail if detail else ""), flush=True)


def as_user():
    return ["runuser", "-u", BUILD_USER, "--"] if not WINDOWS and os.geteuid() == 0 else []


def run_office(program, profile, extra_env, args, timeout):
    """soffice (the launcher, as users start it) with a clean environment plus extra_env."""
    env = {k: v for k, v in os.environ.items() if k not in LEAKY}
    launcher = str(program / ("soffice.exe" if WINDOWS else "soffice"))
    command = [launcher, "-env:UserInstallation=" + profile.as_uri(), "--headless", "--norestore", *args]
    if WINDOWS:
        env.update(extra_env)
    else:  # runuser resets parts of the environment: give the variables to soffice itself
        command = as_user() + ["env", *("%s=%s" % kv for kv in extra_env.items())] + command
    try:
        done = subprocess.run(command, env=env, capture_output=True, timeout=timeout)
        return done.returncode, done.stderr.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired as exc:
        return None, (exc.stderr or b"").decode("utf-8", errors="replace")


def exit_text(code):
    if code is None:
        return "no exit before the timeout"
    if WINDOWS and code < 0:
        code &= 0xFFFFFFFF
    return "exit %s" % (hex(code) if code > 255 else code)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--instdir", help="Linux instdir (or an unpacked package's office directory)")
    group.add_argument("--install", help="Windows installation or administrative image (contains program\\)")
    ap.add_argument("--out", default=None, help="work directory (default: a temporary one, removed afterwards)")
    ap.add_argument("--timeout", type=int, default=180)
    args = ap.parse_args()
    program = Path(args.instdir or args.install).resolve() / "program"
    if not program.is_dir():
        ap.error("no program directory under %s" % program.parent)

    work = Path(args.out).resolve() if args.out else Path(tempfile.mkdtemp(prefix="hst-bootstrap-"))
    shutil.rmtree(work, ignore_errors=True)
    profile, outdir = work / "profile", work / "pdf"
    outdir.mkdir(parents=True)
    profile.mkdir()
    doc = work / "doc.txt"
    doc.write_text("HST Office bootstrap check\n", encoding="utf-8")
    if as_user():
        subprocess.run(["chown", "-R", BUILD_USER, str(work)], check=True)
    convert = ["--convert-to", "pdf", "--outdir", str(outdir), str(doc)]
    pdf = outdir / "doc.pdf"

    missing = work / "no-such-dir" / ("fundamental.ini" if WINDOWS else "fundamentalrc")
    broken = {"URE_BOOTSTRAP": "vnd.sun.star.pathname:" + str(missing)}
    code, err = run_office(program, profile, broken, convert, args.timeout)
    (work / "broken-stderr.txt").write_text(err, encoding="utf-8")
    record("broken bootstrap: exit code %d" % FATAL_ERROR, code == FATAL_ERROR, exit_text(code))
    record("broken bootstrap: Vietnamese message on stderr", "HST Office không khởi động được" in err, err[-300:])
    record("broken bootstrap: English message on stderr", "HST Office cannot start" in err)
    record("broken bootstrap: URE_BOOTSTRAP hint on stderr", "URE_BOOTSTRAP" in err)
    record("broken bootstrap: exception detail on stderr", "Chi tiết / Details:" in err)
    log = profile / "user" / "hst-office" / "hst-office.log"
    entry = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    record("broken bootstrap: HST log entry", " ERROR startup: HST Office" in entry, str(log))
    record("broken bootstrap: no PDF written", not pdf.exists())

    code, err = run_office(program, profile, {}, convert, args.timeout)
    record("same profile, clean environment: conversion works", code == 0 and pdf.is_file(),
           "%s; %s" % (exit_text(code), err.strip()[-200:]))

    if not args.out:
        shutil.rmtree(work, ignore_errors=True)
    failed = RESULTS.count(False)
    print("%d checks, %d failed" % (len(RESULTS), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
