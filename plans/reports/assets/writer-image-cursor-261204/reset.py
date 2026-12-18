import sys, uno
ctx = uno.getComponentContext()
r = ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", ctx)
c = r.resolve("uno:socket,host=127.0.0.1,port=28647;urp;StarOffice.ComponentContext")
desk = c.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", c)
en = desk.getComponents().createEnumeration()
while en.hasMoreElements():
    d = en.nextElement()
    if d.supportsService("com.sun.star.text.TextDocument"):
        d.getText().setString("")
        g = d.getGraphicObjects()
        for n in g.getElementNames():
            g.getByName(n).dispose()
        d.setModified(False)
        print("reset", d.getText().getString() == "")
