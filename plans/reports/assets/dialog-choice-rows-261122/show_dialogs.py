"""Open HST Python dialogs modally through the real Dialog.execute over URP, screenshot each, print geometry, close.
argv: <ext python dir> <port> <out prefix> <display> case...   cases: finish address greeting save"""
import os
import subprocess
import sys
import threading
import time

EXT, PORT, OUT, DISP = sys.argv[1:5]
CASES = sys.argv[5:]
sys.path.insert(0, EXT)
import uno  # noqa: E402
from hst_office import dialogs  # noqa: E402
from hst_office import mail_merge_table as mt, mail_merge_texts as tx  # noqa: E402

local = uno.getComponentContext()
res = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
for _ in range(90):
    try:
        ctx = res.resolve("uno:socket,host=127.0.0.1,port=%s;urp;StarOffice.ComponentContext" % PORT)
        break
    except Exception:
        time.sleep(1)
desk = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
doc = desk.loadComponentFromURL("private:factory/swriter", "_blank", 0, ())
time.sleep(2)
win = doc.CurrentController.Frame.ContainerWindow
win.setPosSize(0, 0, 1500, 950, 15)
time.sleep(1)
print("NEW_MODULE", hasattr(dialogs, "dialog_native_sizes"))

current = []
original = dialogs.Dialog.execute


def execute(self, parent_peer=None):
    current.append(self)
    return original(self, parent_peer)


dialogs.Dialog.execute = execute
table = mt.Table(["Họ và tên", "Năm sinh", "CCCD", "Email"], ["text", "text", "text", "text"],
                 [["Nguyễn Văn A", "1990", "001", "a@example.invalid"], ["Trần Thị B", "1991", "002", "b@example.invalid"]])


def open_case(case):
    if case == "finish":
        from hst_office import mail_merge_finish_dialog as fd

        class S:
            pass
        s = S()
        s.table, s.checked = table, (lambda: [0, 1])
        s.meta = {"pattern": "", "folder": "/tmp/out", "source": ""}
        s.current_row = lambda: (None, 0, 2)
        fd.FinishDialog(ctx, tx.EN, s).run(win)
    elif case in ("address", "greeting"):
        from hst_office.mail_merge_address_dialog import AddressDialog
        AddressDialog(ctx, tx.EN, table, table.rows[0], {}, greeting=case == "greeting").run(win)
    elif case == "save":
        from hst_office import save_format_dialog
        save_format_dialog.ask(ctx, doc, ["HST.DOCSO", "HST.VND"], 3, "xlsx")


for case in CASES:
    current.clear()
    worker = threading.Thread(target=lambda: open_case(case), daemon=True)
    worker.start()
    for _ in range(60):
        if current and current[0].dialog.getPeer() is not None and current[0].dialog.isVisible():
            break
        time.sleep(0.5)
    time.sleep(2.5)
    d = current[0]
    p = d.dialog.getPeer().getPosSize()
    print("CASE", case, "DIALOG", p.X, p.Y, p.Width, p.Height, "model", d.model.Width, d.model.Height)
    for name in d.model.ElementNames:
        m = d.model.getByName(name)
        c = d.dialog.getControl(name)
        if any(m.supportsService("com.sun.star.awt.UnoControl%sModel" % k) for k in ("RadioButton", "CheckBox", "NumericField")):
            r, ps = c.getPosSize(), c.getPreferredSize()
            print("  CTRL", name, "units", m.PositionX, m.PositionY, m.Width, m.Height, "px", r.X, r.Y, r.Width, r.Height,
                  "pref", ps.Width, ps.Height)
    sys.stdout.flush()
    k = int(os.environ.get("SHOT_SCALE", "1"))
    subprocess.run(["import", "-window", "root", "-crop", "%dx%d+%d+%d" % ((p.Width + 80) * k, (p.Height + 100) * k,
                    max(0, p.X - 40) * k, max(0, p.Y - 60) * k), "%s-%s.png" % (OUT, case)],
                   env=dict(os.environ, DISPLAY=DISP), check=False)
    d.end(0)
    worker.join(10)
    time.sleep(1)

doc.close(True)
try:
    desk.terminate()
except Exception:
    pass
