"""Office python: size the Start Center window through UNO; resize steps with CPU of soffice.bin per step."""
import json, subprocess, sys, time
import uno
port, pid, mode = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
local = uno.getComponentContext()
res = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
for _ in range(60):
    try:
        ctx = res.resolve("uno:socket,host=127.0.0.1,port=%d;urp;StarOffice.ComponentContext" % port); break
    except Exception: time.sleep(1)
desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
frames = desktop.getFrames(); win = None
for i in range(frames.getCount()):
    f = frames.getByIndex(i)
    if f.getController() and f.getController().getImplementationName() == "com.sun.star.comp.sfx2.BackingComp":
        win = f.getContainerWindow()
def cpu():
    with open("/proc/%d/stat" % pid) as h: v = h.read().rsplit(")", 1)[1].split()
    return (int(v[11]) + int(v[12])) * 10
POS = 15  # PosSize.POSSIZE
if mode == "size":
    win.setPosSize(0, 0, int(sys.argv[4]), int(sys.argv[5]), POS); time.sleep(3); print("sized"); sys.exit()
rows = []
for start in (1900, 1250):
    win.setPosSize(0, 0, start, 1000, POS); time.sleep(2)
    c0 = cpu(); t0 = time.time()
    for k in range(1, 21):
        win.setPosSize(0, 0, start - 20 * k, 1000 - 10 * k, POS); time.sleep(0.03)
    time.sleep(1.0)
    rows.append({"from": start, "steps": 20, "cpu_ms": cpu() - c0})
print(json.dumps(rows))
