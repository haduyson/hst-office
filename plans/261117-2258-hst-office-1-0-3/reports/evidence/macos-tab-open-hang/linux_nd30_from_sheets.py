#!/usr/bin/env python3
"""Probe: HST menubar > "Văn bản hành chính" from a Sheets tab of the HST Office window (real menu path =
MenuBarManager::Select -> AsyncMenuExecute -> Python Handler). Records windows/frames before and after."""
import json, os, subprocess, sys, time
sys.path.insert(0, "/home/office/tests/runtime")
import hst_gui
from nd30_entry_gui import office_app, walk

INST = sys.argv[1]; OUT = sys.argv[2]; DISPLAY = sys.argv[3]; PORT = int(sys.argv[4])
os.makedirs(OUT, exist_ok=True)
os.environ.update(NO_AT_BRIDGE="0", GTK_MODULES="gail:atk-bridge")
hst_gui.setup_uno(INST)
log = []
def note(tag, **kw):
    kw["t"] = round(time.time(), 2); kw["tag"] = tag; log.append(kw); print(json.dumps(kw, ensure_ascii=False), flush=True)

def top_windows(office):
    tk = office.service("com.sun.star.awt.Toolkit")
    res = []
    for i in range(tk.getTopWindowCount()):
        w = tk.getTopWindow(i)
        try:
            ps = w.getPosSize(); name = w.AccessibleContext.getAccessibleName() if hasattr(w, "AccessibleContext") else "?"
            res.append(dict(name=name, vis=w.isVisible(), active=w.isActive(), pos=(ps.X, ps.Y, ps.Width, ps.Height)))
        except Exception as e:
            res.append(dict(err=str(e)))
    return res

def frames(office):
    fr = office.desktop().getFrames(); out = []
    for i in range(fr.getCount()):
        f = fr.getByIndex(i); c = f.getController(); m = c.getModel() if c else None
        w = f.getContainerWindow()
        out.append(dict(title=f.Title, vis=w.isVisible(), active=f.isActive(), model=bool(m)))
    return out

def xinfo(wid):
    import re
    info = subprocess.run(["xwininfo", "-display", DISPLAY, "-id", wid], capture_output=True, text=True).stdout
    geo = [re.search(l + r":\s+(-?\d+)", info).group(1) for l in ("Absolute upper-left X", "Absolute upper-left Y", "Width", "Height")]
    tr = subprocess.run(["xprop", "-display", DISPLAY, "-id", wid, "WM_TRANSIENT_FOR"], capture_output=True, text=True).stdout.strip()
    return geo, tr.split()[-1] if "window id" in tr else None

def snap(office, tag):
    tl = hst_gui.toplevels(DISPLAY, office.pid)
    note(tag, x11=[(w, n, *xinfo(w)) for w, n in tl], frames=frames(office))

PROBE_SCRIPT = """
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
"""

def trigger(office, url):
    """Main-thread user event -> frame dispatch of url (what AsyncMenuExecute does for a menu item)."""
    d = os.path.join(OUT, "work", "profile", "user", "Scripts", "python")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "hstprobe.py"), "w").write(PROBE_SCRIPT)
    factory = office.ctx.getValueByName("/singletons/com.sun.star.script.provider.theMasterScriptProviderFactory")
    provider = factory.createScriptProvider("")
    script = provider.getScript("vnd.sun.star.script:hstprobe.py$trigger?language=Python&location=user")
    script.invoke((url,), (), ())

def find_menu_item(app, menu_name, prefix):
    """BFS down to the frame's menu bar only (the ribbon tree is huge), then the named menu and item."""
    queue = [(app, 0)]
    while queue:
        node, depth = queue.pop(0)
        try:
            role = node.getRoleName()
        except Exception:
            continue
        if role == "menu bar":
            for i in range(node.childCount):
                menu = node.getChildAtIndex(i)
                if menu.name == menu_name:
                    for j in range(menu.childCount):
                        it = menu.getChildAtIndex(j)
                        if it.name and it.name.startswith(prefix):
                            return it
            continue
        if depth < 4 and role in ("application", "frame", "root pane", "filler", "panel", "layered pane", "window"):
            for i in range(min(node.childCount, 30)):
                queue.append((node.getChildAtIndex(i), depth + 1))
    return None

subprocess.run(["xprop", "-display", DISPLAY, "-root", "-remove", "AT_SPI_BUS"], check=False)
print("starting", flush=True)
office = hst_gui.Office(INST, os.path.join(OUT, "work"), PORT, DISPLAY, "vi_VN.UTF-8", nodefault=False).start()
try:
    time.sleep(6)
    snap(office, "start-center")
    sc = office.desktop().getCurrentFrame()
    office.dispatch(sc, "private:factory/scalc")  # Sheets into the HST Office window (replaces the Start Center)
    time.sleep(6)
    snap(office, "sheets-tab")
    if os.environ.get("BASELINE"):
        office.load("private:factory/swriter", "_default"); time.sleep(6); snap(office, "writer-tab")
    trigger(office, sys.argv[5] if len(sys.argv) > 5 else "org.hst.office.vi:Nd30Wizard")
    note("triggered")
    for k in range(3):
        time.sleep(2)
        snap(office, "after-%ds" % (2 * k + 2))
    office.desktop().loadComponentFromURL("private:factory/swriter", "_blank", 0, ())  # another tab while it runs
    note("new-tab-loaded")
    for k in range(2):
        time.sleep(2)
        snap(office, "after-new-tab-%ds" % (2 * k + 2))
    log_tail = subprocess.run("tail -5 $(find %s -name 'hst-diag*' -o -name 'hst-office.log' | head -1)" % os.path.join(OUT, "work"),
                              shell=True, capture_output=True, text=True).stdout
    note("diag-tail", text=log_tail)
    hst_gui.screenshot(os.path.join(OUT, "after.png"), DISPLAY)
finally:
    json.dump(log, open(os.path.join(OUT, "log.json"), "w"), ensure_ascii=False, indent=1)
    office.stop()
