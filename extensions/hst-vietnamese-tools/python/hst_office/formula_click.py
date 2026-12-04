# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Công thức: double-clicking a MathType equation asks to convert it (AskConvertFormula) instead of trying to
start MathType, which the office cannot do without it. Where MathType is installed (formula_mathtype_server), the
double-click goes on as usual and MathType opens the equation, as in HST Office 1.0.2. Every other double-click goes
on as usual too.

A mouse click handler on each document view (XUserInputInterception, attached by formula_open_job at
OnViewCreated). It looks at the second press of a left double-click only: the first press has selected the object.
The question is shown after the event has been consumed (com.sun.star.awt.AsyncCallback), never inside it."""
import unohelper
from com.sun.star.awt import XCallback, XMouseClickHandler

from . import diag_log

LEFT = 1  # com.sun.star.awt.MouseButton.LEFT
COMMAND = "org.hst.office.vi:AskConvertFormula"


TEXT_OBJECT = "com.sun.star.text.TextEmbeddedObject"
OLE_SHAPE = "com.sun.star.drawing.OLE2Shape"


def selected_object(controller):
    """The selected Writer object or single OLE shape, else None.
    A double-click on a word selects one text range, on filtered cells one cell range: a collection of one item that
    is no shape. Only what the item says it is counts (XServiceInfo); asking a text range for its shape type raised
    "AttributeError: getShapeType" on every double-click on text in HST Office 1.0.3 and 1.0.4."""
    selection = controller.getSelection()
    if selection is None or not hasattr(selection, "supportsService"):
        return None
    if selection.supportsService(TEXT_OBJECT):
        return selection
    if not (hasattr(selection, "getCount") and selection.getCount() == 1):
        return None
    item = selection.getByIndex(0)
    if hasattr(item, "supportsService") and item.supportsService(OLE_SHAPE):
        return item
    return None


def class_id_of(selected):
    """The OLE class id of a selected object ("0002CE03-0000-0000-C000-000000000046"), "" for None.
    Read from the object's CLSID property: the object is neither stored nor unloaded."""
    return (selected.CLSID or "").upper() if selected is not None else ""


def selected_embedded(controller):
    """The selected object's XEmbeddedObject (Writer object or single OLE shape), else None."""
    selected = selected_object(controller)
    return selected.EmbeddedObject if selected is not None else None


def selected_class_id(controller):
    """The OLE class id of the selected embedded object, "" if none."""
    return class_id_of(selected_object(controller))


def _mathtype_installed(class_id, installed):
    if installed is None:
        from .formula_mathtype_server import server_installed as installed
    return installed(class_id)


def opens_in_mathtype(controller, installed=None, selected=None):
    """True when the selected object is a MathType or Equation 3.x equation and MathType, its program, is installed:
    the office's own double-click opens it there."""
    from . import formula_ole
    class_id = class_id_of(selected_object(controller) if selected is None else selected)
    return class_id in (formula_ole.EQUATION3, formula_ole.MATHTYPE) and _mathtype_installed(class_id, installed)


def is_mathtype_selected(ctx, controller, selected=None):
    from . import formula_convert, formula_ole
    selected = selected_object(controller) if selected is None else selected
    if selected is None or class_id_of(selected) in formula_ole.OFFICE_CLASSES:
        # The office's own object is no equation and is not stored: storing one took 0.2-0.4 s for a sheet, and a
        # double-click inside a sheet being edited in place in Writer stored it mid-edit and crashed 1.0.4 on Windows.
        return False
    return formula_ole.is_mathtype(formula_convert.ole_data(ctx, selected.EmbeddedObject))


class _AskLater(unohelper.Base, XCallback):
    def __init__(self, ctx, frame):
        self.ctx, self.frame = ctx, frame

    def notify(self, data):
        # Through DispatchHelper, which parses the URL: a URL struct with only Complete set has no Protocol, the
        # extension's dispatch provider refused it, and in 1.0.3 the double-click was swallowed with no question.
        try:
            helper = self.ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.DispatchHelper", self.ctx)
            helper.executeDispatch(self.frame, COMMAND, "", 0, ())
        except Exception:  # noqa: BLE001
            diag_log.exception("formula_click")


class FormulaClickHandler(unohelper.Base, XMouseClickHandler):
    def __init__(self, ctx, controller):
        self.ctx, self.controller = ctx, controller

    def mousePressed(self, event):
        if event.ClickCount != 2 or event.Buttons != LEFT:
            return False
        try:
            selected = selected_object(self.controller)  # read once: each call asks the view for a new selection
            if selected is None:
                return False  # text, cells, pictures, drawings: the double-click goes on as usual
            if opens_in_mathtype(self.controller, selected=selected):
                return False  # MathType edits it, as a double-click always did before HST Công thức
            if not is_mathtype_selected(self.ctx, self.controller, selected):
                return False
            callback = self.ctx.ServiceManager.createInstanceWithContext("com.sun.star.awt.AsyncCallback", self.ctx)
            callback.addCallback(_AskLater(self.ctx, self.controller.getFrame()), None)
            return True
        except Exception:  # noqa: BLE001 - a double-click must keep working whatever happens here
            diag_log.exception("formula_click")
            return False

    def mouseReleased(self, event):
        return False

    def disposing(self, source):
        self.controller = None


def attach(ctx, controller):
    """Watch double-clicks on this view; views without user input interception are left alone."""
    if controller is not None and hasattr(controller, "addMouseClickHandler"):
        controller.addMouseClickHandler(FormulaClickHandler(ctx, controller))
