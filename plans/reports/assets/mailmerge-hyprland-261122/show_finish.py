"""Open HST 1.0.3 Finish & Merge dialog non-modally over a Writer doc via URP; print peer pos/size and radio sizes."""
import sys, time
EXT = sys.argv[1]; PORT = sys.argv[2]
sys.path.insert(0, EXT)
import uno
from hst_office import mail_merge_finish_dialog as fd, mail_merge_table as mt, mail_merge_texts as tx

local = uno.getComponentContext()
res = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
for _ in range(60):
    try:
        ctx = res.resolve("uno:socket,host=127.0.0.1,port=%s;urp;StarOffice.ComponentContext" % PORT); break
    except Exception:
        time.sleep(1)
desk = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
doc = desk.loadComponentFromURL("private:factory/swriter", "_blank", 0, ())
doc.Text.setString("Ho va ten: <Ho va ten>\nNam sinh: <Nam sinh>\nCCCD: <CCCD>")
time.sleep(2)
win = doc.CurrentController.Frame.ContainerWindow
win.setPosSize(0, 0, 1500, 950, 15)
time.sleep(1)

class S:
    pass
s = S()
s.table = mt.Table(["Họ và tên", "Năm sinh", "CCCD"], ["text", "text", "text"],
                   [["Nguyễn Văn A", "1990", "001"], ["Trần Thị B", "1991", "002"]])
s.checked = lambda: [0, 1]
s.meta = {"pattern": "", "folder": "/tmp/out", "source": ""}
s.current_row = lambda: (None, 0, 2)
t = tx.EN
f = fd.FinishDialog(ctx, t, s)
d = f.d
tk = ctx.ServiceManager.createInstanceWithContext("com.sun.star.awt.Toolkit", ctx)
d.dialog.setVisible(False)
d.dialog.createPeer(tk, win)
from hst_office import dialog_edit_heights
dialog_edit_heights.fit_edits(d)
f._ready()
d.dialog.setVisible(True)
time.sleep(3)
p = d.dialog.getPeer().getPosSize()
print("DIALOG", p.X, p.Y, p.Width, p.Height)
for n in ("a_edit", "a_print", "w_all", "from", "pattern", "run"):
    c = d.dialog.getControl(n); r = c.getPosSize(); ps = c.getPreferredSize()
    print("CTRL", n, r.X, r.Y, r.Width, r.Height, "pref", ps.Width, ps.Height)
from com.sun.star.awt import Size
from com.sun.star.util.MeasureUnit import APPFONT
print("APPFONT 12 units ->", d.dialog.getPeer().convertSizeToPixel(Size(12, 12), APPFONT).Height, "px")
sys.stdout.flush()
open(sys.argv[3], "w").write("ready")
time.sleep(int(sys.argv[4]) if len(sys.argv) > 4 else 6)
d.dialog.dispose()
doc.close(True)
desk.terminate()
