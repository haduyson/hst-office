"""Office python: place the Start Center window of the office on PORT: scene-pos.py PORT X Y W H [STEPS DW DH]
With STEPS, after placing it, resize it STEPS times by (DW, DH) 30 ms apart (a drag resize)."""
import sys, time
import uno
port, x, y, w, h = (int(v) for v in sys.argv[1:6])
local = uno.getComponentContext()
res = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
for _ in range(60):
    try:
        ctx = res.resolve("uno:socket,host=127.0.0.1,port=%d;urp;StarOffice.ComponentContext" % port)
        break
    except Exception:
        time.sleep(1)
desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
frames = desktop.getFrames()
win = None
for i in range(frames.getCount()):
    f = frames.getByIndex(i)
    if f.getController() and f.getController().getImplementationName() == "com.sun.star.comp.sfx2.BackingComp":
        win = f.getContainerWindow()
if win is None:
    sys.exit("no Start Center")
win.setPosSize(x, y, w, h, 15)
if len(sys.argv) > 6:
    steps, dw, dh = (int(v) for v in sys.argv[6:9])
    for k in range(1, steps + 1):
        win.setPosSize(x, y, w + dw * k, h + dh * k, 15)
        time.sleep(0.03)
