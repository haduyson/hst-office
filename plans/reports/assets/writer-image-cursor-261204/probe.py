# Report Writer cursor/selection/picture state of the frontmost document over UNO.
import sys, uno
ctx = uno.getComponentContext()
r = ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", ctx)
port = sys.argv[1] if len(sys.argv) > 1 else "28647"
c = r.resolve("uno:socket,host=127.0.0.1,port=%s;urp;StarOffice.ComponentContext" % port)
desk = c.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", c)
doc = desk.getCurrentComponent()
if doc is None or not hasattr(doc, "getText"):
    en = desk.getComponents().createEnumeration()
    while en.hasMoreElements():
        d = en.nextElement()
        if hasattr(d, "getText") and d.supportsService("com.sun.star.text.TextDocument"):
            doc = d
ctrl = doc.getCurrentController()
sel = ctrl.getSelection()
print("selection:", sel.getImplementationName() if hasattr(sel, "getImplementationName") else sel)
vc = ctrl.getViewCursor()
# paragraph index and offset of view cursor
text = doc.getText()
paras = []
e = text.createEnumeration()
while e.hasMoreElements():
    paras.append(e.nextElement())
print("paragraphs:", len(paras))
for i, p in enumerate(paras):
    s = p.getString()
    # count as-char frames in paragraph
    pe = p.createEnumeration(); kinds = []
    while pe.hasMoreElements():
        portion = pe.nextElement()
        t = portion.TextPortionType
        if t == "Frame":
            ce = portion.createContentEnumeration("com.sun.star.text.TextContent")
            while ce.hasMoreElements():
                kinds.append("FrameAsChar:" + ce.nextElement().Name)
        elif t == "Text":
            kinds.append("Text:" + repr(portion.getString()))
        else:
            kinds.append(t)
    print("  para", i + 1, kinds)
gos = doc.getGraphicObjects()
for n in gos.getElementNames():
    g = gos.getByName(n)
    print("graphic", n, "anchor", g.AnchorType.value, "para-text", repr(g.getAnchor().getString()))
try:
    tc = text.createTextCursorByRange(vc.getStart())
    # index of paragraph containing cursor
    for i, p in enumerate(paras):
        if text.compareRegionStarts(p.getStart(), vc.getStart()) >= 0 and text.compareRegionEnds(p.getEnd(), vc.getStart()) <= 0:
            pc = text.createTextCursorByRange(p.getStart())
            off = 0
            while text.compareRegionStarts(pc, vc.getStart()) > 0 and off < 10000:
                pc.goRight(1, False); off += 1
            print("viewcursor: para", i + 1, "offset", off, "of", len(p.getString()))
except Exception as ex:
    print("viewcursor: n/a (", type(ex).__name__, ex, ")")
