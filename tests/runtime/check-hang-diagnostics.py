# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Hang diagnostics of an installed or extracted HST Office on Windows (item e of the 1.0.5 acceptance).

  check-hang-diagnostics.py --instdir <office folder> --out <folder> --kind sendmessage|section [--port 2197]

The main thread is frozen on purpose (hang_diagnostics_macro.py): a SendMessage to a window of another program that
stopped pumping (sendmessage), or a critical section held by another thread (section). After 85 s the office is
killed with taskkill, restarted on the same profile, and the crash report preview is built with the dialog's own
functions. Nothing is sent. Then hang_diagnostics_shot.py pictures each window by class name. Only the .exe names
of other programs are recorded; no title, document name, path or clipboard is read or written, and the checks
reject drive or user-folder paths. Run in the console session of a test PC, inside console_lock.py run.
Exit 1 when a check fails; the preview, the marker copy and the pictures stay in --out."""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MACRO, SHOT = "hang_diagnostics_macro.py", "hang_diagnostics_shot.py"  # copied / run beside this file
CREATE_NO_WINDOW, PREVIEW_LIMIT = 0x08000000, 16 * 1024  # PREVIEW_LIMIT: bytes the report budget allows
PATH_LIKE = re.compile(r"[A-Za-z]:\\|/home/|/Users/|\\Users\\")
STEPS = ("Main thread not answering for 15 s (capture 1)", "Main thread not answering for 60 s (capture 2)",
         "Wait chain of the main thread", "Native stack of the main thread", "Python on the main thread",
         "Recent document operations", "schema_errors=[]")
KIND_FACT = {"sendmessage": "SendMessage to a window of another thread", "section": "critical section (owned)"}


def say(out, text):
    with open(os.path.join(out, "drive.log"), "a", encoding="utf-8") as log:
        log.write(time.strftime("%H:%M:%S ") + text + "\n")


def url(path):
    import uno
    return uno.systemPathToFileUrl(path)


def office_pids(profile):
    """PIDs of the office processes whose command line names this profile (other profiles are not touched)."""
    script = ("Get-CimInstance Win32_Process -Filter \"name='soffice.bin' or name='soffice.exe'\" | "
              "ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.Name, $_.CommandLine }")
    text = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True,
                          creationflags=CREATE_NO_WINDOW).stdout
    found = {}
    for line in text.splitlines():
        parts = line.split("|", 2)
        if len(parts) == 3 and profile.replace("\\", "/").lower() in parts[2].replace("\\", "/").lower():
            found[parts[1].lower()] = int(parts[0])
    return found


def kill(out, profile):
    pids = office_pids(profile)
    for name in ("soffice.bin", "soffice.exe"):
        if name in pids:
            subprocess.run(["taskkill", "/F", "/PID", str(pids[name])], capture_output=True,
                           creationflags=CREATE_NO_WINDOW)
    time.sleep(3)
    say(out, f"killed {sorted(pids)}")


def start(instdir, profile, port):
    """Starts the office with the profile and a UNO socket; returns (component context, seconds to the context)."""
    import uno
    from com.sun.star.connection import NoConnectException
    started = time.perf_counter()
    subprocess.Popen([os.path.join(instdir, "program", "soffice.exe"), f"-env:UserInstallation={url(profile)}",
                      f"--accept=socket,host=127.0.0.1,port={port};urp;", "--nologo"])
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    while True:
        try:
            ctx = resolver.resolve(f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext")
            break
        except NoConnectException:
            if time.perf_counter() - started > 180:
                raise
            time.sleep(0.1)
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    while desktop.getFrames().getCount() == 0:
        time.sleep(0.05)
    return ctx, time.perf_counter() - started


def macro(ctx, name, *args):
    """Runs a function of the macro copied into the profile (location=user, Scripts/python)."""
    factory = ctx.ServiceManager.createInstanceWithContext(
        "com.sun.star.script.provider.MasterScriptProviderFactory", ctx)
    script = factory.createScriptProvider("").getScript(
        f"vnd.sun.star.script:{MACRO}${name}?language=Python&location=user")
    return script.invoke(tuple(args), (), ())[0]


def prepare_profile(profile):
    scripts = os.path.join(profile, "user", "Scripts", "python")
    os.makedirs(scripts, exist_ok=True)
    shutil.copy(os.path.join(HERE, MACRO), os.path.join(scripts, MACRO))


def stop_helper(helper):
    """Stops the helper and the interpreter it starts (the launcher alone leaves the child running)."""
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(helper.pid)], capture_output=True,
                   creationflags=CREATE_NO_WINDOW)


def target_window(instdir):
    """A helper process with one window that never pumps messages; the office's SendMessage waits for it."""
    code = ("import ctypes,time\nfrom ctypes import wintypes as wt\nu=ctypes.WinDLL('user32')\n"
            "u.CreateWindowExW.restype=wt.HWND\n"
            "u.CreateWindowExW.argtypes=[wt.DWORD,wt.LPCWSTR,wt.LPCWSTR,wt.DWORD,ctypes.c_int,ctypes.c_int,"
            "ctypes.c_int,ctypes.c_int,wt.HWND,wt.HMENU,wt.HINSTANCE,wt.LPVOID]\n"
            "h=u.CreateWindowExW(0,'STATIC','hst-hang-test-target',0,0,0,10,10,None,None,None,None)\n"
            "time.sleep(900)\n")
    return subprocess.Popen([os.path.join(instdir, "program", "python.exe"), "-c", code],
                            creationflags=CREATE_NO_WINDOW)


def preview_problems(text, kind):
    """Facts the preview must show, and what it must not show. Returns the failed names (empty when all pass)."""
    problems = [step for step in STEPS + (KIND_FACT[kind],) if step not in text]
    # The preview is JSON text: a line break is the two characters backslash-n, which must not be read as a
    # drive letter ("capture:" followed by a break) or as the start of a path.
    if PATH_LIKE.search(text.replace("\\n", "\n")):
        problems.append("path-like text in the preview")
    if len(text.encode("utf-8")) > PREVIEW_LIMIT:
        problems.append("preview larger than the 16 KiB report budget")
    return problems


def run(args, out, profile):
    """The steps of one run; the helper is stopped even when a step fails."""
    helper = target_window(args.instdir) if args.kind == "sendmessage" else None
    try:
        return run_steps(args, out, profile)
    finally:
        if helper:
            stop_helper(helper)


def run_steps(args, out, profile):
    kind = args.kind
    prepare_profile(profile)
    time.sleep(2)
    ctx, ready = start(args.instdir, profile, args.port)
    say(out, f"started {ready:.2f}")
    time.sleep(25)  # the first heartbeat (10 s) prepares the capture code
    say(out, "hang " + str(macro(ctx, "hang_sendmessage" if kind == "sendmessage" else "hang_critical_section")))
    time.sleep(85)  # captures at 15 s and 60 s
    kill(out, profile)
    with open(os.path.join(profile, "user", "hst-office", "session.json"), encoding="utf-8") as marker:
        with open(os.path.join(out, "marker-after-kill.json"), "w", encoding="utf-8") as copy:
            copy.write(marker.read())
    ctx, _ready = start(args.instdir, profile, args.port)
    time.sleep(15)
    preview = os.path.join(out, "report-preview.txt")
    say(out, "report " + str(macro(ctx, "report", preview)))
    shot_pids = ",".join(str(pid) for pid in office_pids(profile).values())
    say(out, "shots " + str(subprocess.run([os.path.join(args.instdir, "program", "python.exe"),
                                             os.path.join(HERE, SHOT), os.path.join(out, "shots"), shot_pids],
                                            creationflags=CREATE_NO_WINDOW).returncode))
    kill(out, profile)
    with open(preview, encoding="utf-8") as handle:
        return preview_problems(handle.read(), kind)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--instdir", required=True, help="office folder (with program/)")
    parser.add_argument("--out", required=True)
    parser.add_argument("--kind", required=True, choices=sorted(KIND_FACT))
    parser.add_argument("--port", type=int, default=2197, help="UNO port of this run; use a free one")
    args = parser.parse_args()
    out, instdir = os.path.abspath(args.out), os.path.abspath(args.instdir)
    args.instdir = instdir
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    profile = os.path.join(out, "profile")
    try:
        problems = run(args, out, profile)
    except Exception as error:  # noqa: BLE001 - recorded in the log, the office is stopped
        import traceback
        say(out, "FAILED " + traceback.format_exc())
        kill(out, profile)
        print(f"FAIL run completed: {type(error).__name__}: {error}")
        return 1
    for problem in problems:
        print(f"FAIL preview lacks or breaks: {problem}")
    print("PASS hang diagnostics preview" if not problems else f"{len(problems)} failed")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
