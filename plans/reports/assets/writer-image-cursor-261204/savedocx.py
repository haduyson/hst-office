import sys, uno
from com.sun.star.beans import PropertyValue
ctx = uno.getComponentContext()
r = ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", ctx)
c = r.resolve("uno:socket,host=127.0.0.1,port=28647;urp;StarOffice.ComponentContext")
desk = c.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", c)
en = desk.getComponents().createEnumeration()
while en.hasMoreElements():
    d = en.nextElement()
    if d.supportsService("com.sun.star.text.TextDocument"):
        p = PropertyValue(); p.Name = "FilterName"; p.Value = "MS Word 2007 XML"
        d.storeToURL(uno.systemPathToFileUrl(sys.argv[1]), (p,))
        print("saved")
