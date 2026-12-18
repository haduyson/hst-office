"""Run with the office's python: theme, 40 recent documents (2 pinned) in the running office on PORT."""
import os, shutil, sys, time
import uno
from com.sun.star.beans import PropertyValue
port, root, theme = int(sys.argv[1]), sys.argv[2], sys.argv[3]
def P(n, v):
    p = PropertyValue(); p.Name, p.Value = n, v; return p
local = uno.getComponentContext()
res = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
for _ in range(120):
    try:
        ctx = res.resolve("uno:socket,host=127.0.0.1,port=%d;urp;StarOffice.ComponentContext" % port); break
    except Exception:
        time.sleep(1)
smgr = ctx.ServiceManager
desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
prov = smgr.createInstanceWithContext("com.sun.star.configuration.ConfigurationProvider", ctx)
def upd(path):
    return prov.createInstanceWithArguments("com.sun.star.configuration.ConfigurationUpdateAccess", (P("nodepath", path),))
a = upd("/org.openoffice.Office.Common/Appearance"); a.setPropertyValue("ApplicationAppearance", {"light": 1, "dark": 2}[theme]); a.commitChanges()
h = upd("/org.openoffice.Office.Common/History"); h.setPropertyValue("PickListSize", 100); h.commitChanges()
samples = [("Báo cáo", "Báo cáo tổng kết quý 3.docx", "swriter", "MS Word 2007 XML"),
           ("Tài chính", "Kế hoạch ngân sách 2027.xlsx", "scalc", "Calc MS Excel 2007 XML"),
           ("Dự án", "Hồ sơ dự án chuyển đổi số.docx", "swriter", "MS Word 2007 XML"),
           ("Marketing", "Bài thuyết trình giới thiệu sản phẩm.pptx", "simpress", "Impress MS PowerPoint 2007 XML"),
           ("Công việc", "Danh sách công việc tháng 11.xlsx", "scalc", "Calc MS Excel 2007 XML")]
files = []
for folder, name, factory, flt in samples:
    os.makedirs(os.path.join(root, folder), exist_ok=True)
    path = os.path.join(root, folder, name)
    if not os.path.exists(path):
        doc = desktop.loadComponentFromURL("private:factory/" + factory, "_blank", 0, (P("Hidden", True),))
        doc.storeToURL(uno.systemPathToFileUrl(path), (P("FilterName", flt),)); doc.close(True)
    files.append((name, path))
for i in range(35):
    name, src = files[i % 5]
    stem, ext = os.path.splitext(name)
    dst = os.path.join(root, "Lưu trữ", "%s (bản %02d)%s" % (stem, i + 1, ext))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst): shutil.copyfile(src, dst)
    files.append((os.path.basename(dst), dst))
pick = upd("/org.openoffice.Office.Histories/Histories/PickList")
items, order = pick.getByName("ItemList"), pick.getByName("OrderList")
for i, (name, path) in enumerate(files):
    url = uno.systemPathToFileUrl(path)
    it = items.createInstance(); it.setPropertyValue("Title", name)
    it.setPropertyValue("Pinned", name in ("Hồ sơ dự án chuyển đổi số.docx", "Kế hoạch ngân sách 2027.xlsx"))
    if not items.hasByName(url): items.insertByName(url, it)
    e = order.createInstance(); e.setPropertyValue("HistoryItemRef", url)
    if not order.hasByName(str(i)): order.insertByName(str(i), e)
    else: order.replaceByName(str(i), e)
pick.commitChanges()
print("seeded", len(files))
desktop.terminate()
