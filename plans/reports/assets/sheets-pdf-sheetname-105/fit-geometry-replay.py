"""Replay testExportFitToPage_Tdf103516 over UNO: page counts of A1:G50 before/after fit-to-width.

Usage: python fit-geometry.py <outdir> <port> <mode>; mode "asis" or "hfon" (header/footer switched on with text).
"""
import subprocess
import sys
import time
import uno
from com.sun.star.beans import PropertyValue


def pv(n, v):
    p = PropertyValue()
    p.Name = n
    p.Value = v
    return p


def pages(path):
    out = subprocess.run(["pdfinfo", path], capture_output=True, text=True, check=True).stdout
    return [l.split()[-1] for l in out.splitlines() if l.startswith("Pages")][0]


def main():
    outdir, port, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    ctx = None
    for _ in range(60):
        try:
            ctx = resolver.resolve("uno:socket,host=localhost,port=%s;urp;StarOffice.ComponentContext" % port)
            break
        except Exception:
            time.sleep(1)
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desktop.loadComponentFromURL("private:factory/scalc", "_blank", 0, (pv("Hidden", True),))
    doc.Sheets.insertNewByName("First Sheet", 0)
    sh = doc.Sheets.getByIndex(0)
    for r in range(80):
        for c in range(12):
            sh.getCellByPosition(c, r).Value = (r + 1) * (c + 1)
    ps = doc.StyleFamilies.getByName("PageStyles").getByName("Default")
    if len(sys.argv) > 4:
        ps.Width, ps.Height = 21590, 27940
    if mode == "hfon":
        ps.HeaderIsOn = True
        ps.FooterIsOn = True
        for name, text in (("RightPageHeaderContent", "First Sheet"), ("RightPageFooterContent", "Page 1")):
            c = ps.getPropertyValue(name)
            c.CenterText.String = text
            ps.setPropertyValue(name, c)
    for k in ("HeaderIsOn", "FooterIsOn", "HeaderHeight", "FooterHeight", "HeaderBodyDistance",
              "FooterBodyDistance", "HeaderIsDynamicHeight", "FooterIsDynamicHeight", "Height", "TopMargin"):
        print(k, ps.getPropertyValue(k))

    def export(tag):
        rng = sh.getCellRangeByName("A1:G50")
        doc.CurrentController.select(rng)
        fd = uno.Any("[]com.sun.star.beans.PropertyValue", (pv("Selection", rng),))
        path = "%s/%s-%s.pdf" % (outdir, mode, tag)
        uno.invoke(doc, "storeToURL", (uno.systemPathToFileUrl(path),
                                       (pv("FilterName", "calc_pdf_Export"), pv("FilterData", fd))))
        print(tag, "pages", pages(path))

    export("plain")
    ps.ScaleToPagesX = 1
    export("fit")
    doc.close(True)


if __name__ == "__main__":
    main()
