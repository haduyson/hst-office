#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Light appearance by default, and once for every updated profile, on an INSTALLED office (or a build's instdir).

Run with the office's own interpreter (Windows) or with the instdir's Python-UNO (Linux):
    "<install>\\program\\python.exe" tests/runtime/check-light-appearance-default.py --install "<install>" --out <dir>
    python3 tests/runtime/check-light-appearance-default.py --install upstream/libreoffice/instdir --out <dir>

Every case uses its own new profile under --out (the user's own profile is never touched) and headless starts:
  new            a new profile opens Light: ApplicationAppearance 1, CurrentColorScheme ..._LIGHT, flag set.
  update-*       a profile left by an earlier version (no HstLightAppearanceApplied, appearance as stored by that
                 version: nothing stored = Automatic by default, Automatic chosen, Dark chosen, Light chosen) is Light
                 after the first start of this version, and the flag is written to the profile.
  keep-options   after that start the user picks Dark the way Tools > Options > Appearance writes it: still Dark
                 after the next start.
  keep-button    the same with the View tab button (.uno:ChangeTheme on a document frame): still Dark after the
                 next start.
Exit 1 when a check fails. Evidence: <out>/light-appearance.json and one soffice log per start.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # the Windows console is cp1252

APPEARANCE = "/org.openoffice.Office.Common/Appearance"
SCHEME = "/org.openoffice.Office.UI/ColorScheme"
FLAG = "HstLightAppearanceApplied"
AUTO, LIGHT, DARK = 0, 1, 2
SCHEMES = {AUTO: "COLOR_SCHEME_LIBREOFFICE_AUTOMATIC", LIGHT: "COLOR_SCHEME_LIBREOFFICE_LIGHT",
           DARK: "COLOR_SCHEME_LIBREOFFICE_DARK"}
# (label, appearance stored by the earlier version or None when it stored nothing)
UPDATES = (("update-auto-default", None), ("update-auto-chosen", AUTO), ("update-dark", DARK),
           ("update-light", LIGHT))
OWN_ITEMS = re.compile(r'<item oor:path="(?:%s|%s)"><prop oor:name="(?:ApplicationAppearance|CurrentColorScheme|%s)"'
                       r'[^>]*>.*?</prop></item>\n?' % (re.escape(APPEARANCE), re.escape(SCHEME), FLAG), re.S)


def xcu(profile):
    return Path(profile) / "user" / "registrymodifications.xcu"


def earlier_version_profile(profile, mode):
    """Turn a profile this version created into one an earlier version left: no flag, `mode` as that version wrote
    it (Tools > Options > Appearance writes both values), or nothing stored for a mode never changed (pure)."""
    text = OWN_ITEMS.sub("", xcu(profile).read_text(encoding="utf-8"))
    if mode is not None:
        items = (f'<item oor:path="{APPEARANCE}"><prop oor:name="ApplicationAppearance" oor:op="fuse">'
                 f'<value>{mode}</value></prop></item>\n'
                 f'<item oor:path="{SCHEME}"><prop oor:name="CurrentColorScheme" oor:op="fuse">'
                 f'<value>{SCHEMES[mode]}</value></prop></item>\n')
        text = text.replace("</oor:items>", items + "</oor:items>")
    xcu(profile).write_text(text, encoding="utf-8")


def stored_flag(profile):
    """True when the profile file records the flag as set."""
    path = xcu(profile)
    return path.exists() and (f'<prop oor:name="{FLAG}" oor:op="fuse"><value>true</value></prop>'
                              in path.read_text(encoding="utf-8"))


def node(ctx, path, writable=False):
    import uno
    provider = ctx.ServiceManager.createInstanceWithContext("com.sun.star.configuration.ConfigurationProvider", ctx)
    arg = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
    arg.Name, arg.Value = "nodepath", path
    kind = "ConfigurationUpdateAccess" if writable else "ConfigurationAccess"
    return provider.createInstanceWithArguments("com.sun.star.configuration." + kind, (arg,))


class Office:
    """One headless start of the office on a profile, with a UNO bridge."""

    def __init__(self, program, profile, port, log):
        self.program, self.profile, self.port, self.log = program, profile, port, log
        self.proc = self.ctx = None

    def __enter__(self):
        import uno
        name = "soffice.exe" if os.name == "nt" else "soffice"
        cmd = [os.path.join(self.program, name), "--headless", "--norestore", "--nologo", "--nodefault",
               "-env:UserInstallation=" + Path(self.profile).resolve().as_uri(),
               f"--accept=socket,host=127.0.0.1,port={self.port};urp;"]
        self.proc = subprocess.Popen(cmd, stdout=open(self.log + ".out", "w"), stderr=open(self.log, "w"))
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
        end = time.monotonic() + 180  # a new profile restarts the office once before the socket opens
        while True:
            try:
                self.ctx = resolver.resolve(f"uno:socket,host=127.0.0.1,port={self.port};urp;"
                                            "StarOffice.ComponentContext")
                time.sleep(2)
                return self
            except Exception:  # noqa: BLE001 - not listening yet
                if self.proc.poll() is not None or time.monotonic() > end:
                    self._kill()
                    raise RuntimeError(f"no UNO connection (soffice exit {self.proc.poll()}, log {self.log})")
                time.sleep(1)

    def state(self):
        return dict(mode=node(self.ctx, APPEARANCE).getPropertyValue("ApplicationAppearance"),
                    scheme=node(self.ctx, SCHEME).getPropertyValue("CurrentColorScheme"),
                    flag=node(self.ctx, APPEARANCE).getPropertyValue(FLAG))

    def choose_dark_in_options(self):
        """What Tools > Options > Appearance writes when the user picks Dark."""
        appearance = node(self.ctx, APPEARANCE, True)
        appearance.setPropertyValue("ApplicationAppearance", DARK)
        appearance.commitChanges()
        scheme = node(self.ctx, SCHEME, True)
        scheme.setPropertyValue("CurrentColorScheme", SCHEMES[DARK])
        scheme.commitChanges()

    def press_view_tab_button(self):
        """The View tab's appearance button: .uno:ChangeTheme on a document frame (Light -> Dark)."""
        import uno
        smgr = self.ctx.ServiceManager
        desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)
        hidden = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
        hidden.Name, hidden.Value = "Hidden", True
        doc = desktop.loadComponentFromURL("private:factory/swriter", "_blank", 0, (hidden,))
        try:
            helper = smgr.createInstanceWithContext("com.sun.star.frame.DispatchHelper", self.ctx)
            helper.executeDispatch(doc.getCurrentController().getFrame(), ".uno:ChangeTheme", "", 0, ())
        finally:
            doc.close(True)

    def _kill(self):
        if self.proc is not None and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait(30)

    def __exit__(self, *exc):
        try:
            desktop = self.ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)
            desktop.terminate()
        except Exception:  # noqa: BLE001 - the bridge closes while the office quits
            pass
        try:
            self.proc.wait(120)
        except subprocess.TimeoutExpired:
            self._kill()
        return False


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--install", required=True, help="installation (or instdir) holding program/")
    ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=2119)
    args = ap.parse_args()
    program = os.path.join(os.path.abspath(args.install), "program")
    if os.path.exists(os.path.join(program, "uno.py")) and program not in sys.path:  # Linux instdir
        sys.path.insert(0, program)
        os.environ.setdefault("URE_BOOTSTRAP", "vnd.sun.star.pathname:" + os.path.join(program, "fundamentalrc"))
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    results, checks = {}, []

    def check(case, name, ok, detail):
        checks.append(dict(case=case, check=name, ok=bool(ok), detail=detail))
        print(f"{'PASS' if ok else 'FAIL'}  [{case}] {name}  {detail}", flush=True)

    def run(case, profile, step, action=None):
        with Office(program, str(profile), args.port, str(out / f"soffice-{case}-{step}.err")) as office:
            seen = office.state()
            if action:
                action(office)
        results.setdefault(case, {})[step] = seen
        return seen

    def light(case, seen, profile):
        check(case, "Light", seen["mode"] == LIGHT and seen["scheme"] == SCHEMES[LIGHT], seen)
        check(case, "flag set", seen["flag"] is True, seen["flag"])
        check(case, "flag written to the profile", stored_flag(profile), xcu(profile))

    def fresh(case):
        profile = out / "profiles" / case
        shutil.rmtree(profile, ignore_errors=True)
        return profile

    try:
        profile = fresh("new")
        light("new", run("new", profile, "first"), profile)

        for case, mode in UPDATES:
            profile = fresh(case)
            run(case, profile, "create")
            earlier_version_profile(profile, mode)
            light(case, run(case, profile, "first-after-update"), profile)
            again = run(case, profile, "second")
            check(case, "second start still Light", again["mode"] == LIGHT and again["scheme"] == SCHEMES[LIGHT], again)

        for case, choose in (("keep-options", Office.choose_dark_in_options),
                             ("keep-button", Office.press_view_tab_button)):
            profile = fresh(case)
            run(case, profile, "create")
            earlier_version_profile(profile, None)
            light(case, run(case, profile, "first-after-update", choose), profile)
            kept = run(case, profile, "after-choosing-dark")
            check(case, "Dark chosen by the user is kept", kept["mode"] == DARK and kept["scheme"] == SCHEMES[DARK],
                  kept)
            kept = run(case, profile, "third")
            check(case, "still Dark at the next start", kept["mode"] == DARK and kept["flag"] is True, kept)
    except Exception as error:  # noqa: BLE001 - record and fail
        check("run", "office run", False, f"{type(error).__name__}: {error}")
    (out / "light-appearance.json").write_text(json.dumps(dict(results=results, checks=checks), ensure_ascii=False,
                                                          indent=2), encoding="utf-8")
    return 0 if checks and all(c["ok"] for c in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
