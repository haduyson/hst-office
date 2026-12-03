#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Windows: text_vcenter_shots.py at several display scales. Each scale is set for its own run, and the display goes
back to 100 % right after that run, also when the run fails (the restore is in a finally block).

  python.exe text_vcenter_scale_run.py --instdir DIR --work DIR --out DIR [--percent 100 125 150] [--wait S]
      [--width W] [--height H] [case ...]

Run it in the console user's session with the office's own python.exe (remote.py HOST ui ...). It needs its sibling
files in one folder: text_vcenter_shots.py and the harness modules it imports, plus flat copies of r1auto's scaling.py
and windows_dpi.py. The shots of each scale go to OUT/p<percent>/, labelled hst5-p<percent>.

This script stops no process. The office that text_vcenter_shots.py starts is stopped by its own harness, which ends
only the soffice.bin processes of its own profile. Exit status: 0 when every run and every restore is good; 1 when a
run failed; 3 when the display could not be set back to 100 % (then the display needs fixing by hand).
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scaling  # noqa: E402  (flat copy of r1auto/scaling.py next to this file)

RESTORE_FAILED, RUN_FAILED = 3, 1


def office_python():
    """The launcher python.exe next to this interpreter. An office's sys.executable is its core binary
    (python-core-3.13.18, no .exe), which cannot be started as a child process."""
    launcher = os.path.join(os.path.dirname(sys.executable), "python.exe")
    return launcher if os.path.exists(launcher) else sys.executable


def shoot_at(percent, args):
    """text_vcenter_shots.py at `percent`: its return code (0 when every shot was taken)."""
    out = os.path.join(args.out, f"p{percent}")
    os.makedirs(out, exist_ok=True)
    cmd = [office_python(), os.path.join(HERE, "text_vcenter_shots.py"), "--instdir", args.instdir,
           "--work", os.path.join(args.work, f"p{percent}"), "--out", out, "--label", f"hst5-p{percent}",
           "--wait", str(args.wait), "--width", str(args.width), "--height", str(args.height),
           "--scale", str(percent)] + args.cases
    print(f"[{percent} %] {' '.join(cmd)}", flush=True)
    return subprocess.run(cmd, timeout=3600, check=False).returncode


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--instdir", required=True)
    parser.add_argument("--work", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--percent", nargs="+", type=int, default=[100, 125, 150])
    parser.add_argument("--wait", type=float, default=6)
    parser.add_argument("--width", type=int, default=1366, help="window width of the document cases (pixels)")
    parser.add_argument("--height", type=int, default=768,
                        help="window height of the document cases: the sidebar's lower fields need more")
    parser.add_argument("cases", nargs="*")
    args = parser.parse_args(argv)
    status, restore_failed = 0, False
    for percent in args.percent:
        try:
            print(f"[{percent} %] set: {scaling.configure(percent)}", flush=True)
            if shoot_at(percent, args) != 0:
                print(f"[{percent} %] the shots reported failures", flush=True)
                status = RUN_FAILED
        except Exception as error:  # noqa: BLE001 - reported; the display is restored below anyway
            print(f"[{percent} %] ERROR: {error!r}", flush=True)
            status = RUN_FAILED
        finally:
            try:
                print(f"[{percent} %] back to 100 %: {scaling.configure(100)}", flush=True)
            except Exception as error:  # noqa: BLE001
                print(f"ERROR could not set the display back to 100 %: {error!r}", flush=True)
                restore_failed = True
    return RESTORE_FAILED if restore_failed else status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
