# SPDX-License-Identifier: AGPL-3.0-only
"""Windows: ND 30 wizard from a Sheets tab, then another tab in the same window; is the wizard window still shown?

Run with the office's own python.exe in the console session. No keyboard/mouse input: the command is dispatched from
a main-thread user event inside the office (profile Python script + AsyncCallback), windows are read with Win32.
  win_modal_probe.py <program-dir> <out.json> <port>
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import subprocess
import sys
import time

PROGRAM, OUT, PORT = sys.argv[1], sys.argv[2], int(sys.argv[3])
WIZARD = "Văn bản hành chính"
PROBE_SCRIPT = '''
import uno, unohelper
from com.sun.star.awt import XCallback
class _CB(unohelper.Base, XCallback):
    def __init__(self, ctx, url):
        self.ctx, self.url = ctx, url
    def notify(self, data):
        smgr = self.ctx.ServiceManager
        frame = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx).getCurrentFrame()
        url = uno.createUnoStruct("com.sun.star.util.URL"); url.Complete = self.url
        _, url = smgr.createInstanceWithContext("com.sun.star.util.URLTransformer", self.ctx).parseStrict(url)
        frame.queryDispatch(url, "_self", 0).dispatch(url, ())
def trigger(url):
    ctx = XSCRIPTCONTEXT.getComponentContext()
    ctx.ServiceManager.createInstanceWithContext("com.sun.star.awt.AsyncCallback", ctx).addCallback(_CB(ctx, url), None)
'''
log = []


def note(tag, **kw):
    kw.update(tag=tag, t=round(time.time(), 2))
    log.append(kw)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)


user32 = ctypes.windll.user32
EnumProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)


def windows(pid):
    rows = []

    def cb(hwnd, _):
        p = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        if p.value == pid:
            n = user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            r = wt.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            if buf.value:
                rows.append({"title": buf.value, "visible": bool(user32.IsWindowVisible(hwnd)),
                             "iconic": bool(user32.IsIconic(hwnd)), "rect": [r.left, r.top, r.right, r.bottom],
                             "owner": user32.GetWindow(hwnd, 4)})
        return True
    user32.EnumWindows(EnumProc(cb), 0)
    return rows


def main():
    import uno
    profile = os.path.join(os.path.dirname(OUT), "profile-%d" % PORT)
    os.makedirs(os.path.join(profile, "user", "Scripts", "python"), exist_ok=True)
    with open(os.path.join(profile, "user", "registrymodifications.xcu"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<oor:items xmlns:oor="http://openoffice.org/2001/registry" '
                'xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">\n'
                '<item oor:path="/org.hasontech.hstoffice.Welcome"><prop oor:name="Shown" oor:op="fuse"><value>true</value></prop></item>\n'
                '<item oor:path="/org.hasontech.hstoffice.DefaultApps"><prop oor:name="Ask" oor:op="fuse"><value>false</value></prop></item>\n'
                '</oor:items>\n')
    with open(os.path.join(profile, "user", "Scripts", "python", "hstprobe.py"), "w", encoding="utf-8") as f:
        f.write(PROBE_SCRIPT)
    url = "file:///" + profile.replace("\\", "/")
    proc = subprocess.Popen([os.path.join(PROGRAM, "soffice.exe"), "-env:UserInstallation=" + url, "--norestore",
                             "--nologo", "--accept=socket,host=127.0.0.1,port=%d;urp;" % PORT])
    note("started", launcher=proc.pid)
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    for _ in range(180):
        try:
            ctx = resolver.resolve("uno:socket,host=127.0.0.1,port=%d;urp;StarOffice.ComponentContext" % PORT)
            break
        except Exception:  # noqa: BLE001
            time.sleep(1)
    else:
        note("no-connection")
        return
    time.sleep(8)
    smgr = ctx.ServiceManager
    desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    pid = int(subprocess.run(["powershell", "-NoProfile", "-Command",
                              "(Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'soffice.bin' -and $_.CommandLine -like '*port=%d*' }).ProcessId" % PORT],
                             capture_output=True, text=True).stdout.split()[0])
    note("office", pid=pid)
    start = desktop.getCurrentFrame() or desktop.getFrames().getByIndex(0)
    helper = smgr.createInstanceWithContext("com.sun.star.frame.DispatchHelper", ctx)
    helper.executeDispatch(start, "private:factory/scalc", "_self", 0, ())
    time.sleep(6)
    note("sheets", windows=windows(pid))
    script = ctx.getValueByName("/singletons/com.sun.star.script.provider.theMasterScriptProviderFactory") \
        .createScriptProvider("").getScript("vnd.sun.star.script:hstprobe.py$trigger?language=Python&location=user")
    script.invoke(("org.hst.office.vi:Nd30Wizard",), (), ())
    for _ in range(40):
        time.sleep(0.5)
        if any(w["title"] == WIZARD and w["visible"] for w in windows(pid)):
            break
    time.sleep(2)
    note("wizard-opened", windows=windows(pid))
    desktop.loadComponentFromURL("private:factory/swriter", "_blank", 0, ())
    time.sleep(6)
    rows = windows(pid)
    note("after-new-tab", windows=rows, wizard_visible=any(w["title"] == WIZARD and w["visible"] for w in rows))
    tk = smgr.createInstanceWithContext("com.sun.star.awt.Toolkit", ctx)
    for i in range(tk.getTopWindowCount()):
        w = tk.getTopWindow(i)
        try:
            if hasattr(w, "getTitle") and w.getTitle() == WIZARD:
                w.endExecute()
                note("endExecute")
        except Exception as error:  # noqa: BLE001
            note("endExecute-failed", error=repr(error))
    time.sleep(3)
    try:
        desktop.setPropertyValue("SuspendQuickstartVeto", True)
        for i in range(desktop.getFrames().getCount() - 1, -1, -1):
            frame = desktop.getFrames().getByIndex(i)
            frame.getController().getModel().setModified(False) if frame.getController().getModel() else None
        desktop.terminate()
    except Exception:  # noqa: BLE001
        pass
    time.sleep(5)
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    note("done")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # noqa: BLE001
        note("error", error=repr(error))
