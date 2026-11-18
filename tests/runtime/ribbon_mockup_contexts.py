# SPDX-License-Identifier: AGPL-3.0-only
"""Deterministic UNO setup routes for ribbon-only contextual geometry checks.

The helpers create actual document objects or switch an actual document view.
They only identify which tab should become visible; geometry always comes from
AT-SPI or MSAA after the setup has run.
"""

from dataclasses import dataclass

CALC_CLSID = "47BBB4CB-CE4C-4E80-A591-42D9AE74950F"


@dataclass(frozen=True)
class ModeContext:
    kind: str
    tab_id: str
    enter: str
    leave: str
    accept_dialog: bool = False


TARGET_TAB_IDS = {
    "object": "ObjectLabel",
    "media": "MediaLabel",
    "form": "FormLabel",
    "three_d": "3DObjectLabel",
}

MODE_CONTEXTS = {
    "writer": (ModeContext("print_preview", "PrintLabel", ".uno:PrintPreview", ".uno:ClosePreview"),),
    "calc": (
        ModeContext("print_preview", "PrintLabel", ".uno:PrintPreview", ".uno:ClosePreview"),
        ModeContext("calc_table", "TableDesignLabel", ".uno:InsertCalcTable", ".uno:RemoveCalcTable", True),
    ),
    "impress": (
        ModeContext("master", "MasterLabel", ".uno:SlideMasterPage", ".uno:CloseMasterView"),
        ModeContext("outline", "OutlineLabel", ".uno:OutlineMode", ".uno:NormalMultiPaneGUI"),
    ),
    "draw": (ModeContext("master", "MasterLabel", ".uno:MasterPage", ".uno:CloseMasterView"),),
}

def _page(app, doc):
    if app == "writer":
        return doc.DrawPage
    if app == "calc":
        return doc.Sheets.getByIndex(0).DrawPage
    return doc.DrawPages.getByIndex(0)


def _size(width, height):
    import uno
    return uno.createUnoStruct("com.sun.star.awt.Size", width, height)


def _point(x, y):
    import uno
    return uno.createUnoStruct("com.sun.star.awt.Point", x, y)


def _add_shape(page, shape, x, y, width=3000, height=2000):
    page.add(shape)
    shape.setPosition(_point(x, y))
    shape.setSize(_size(width, height))
    return shape


def _make_object(app, doc, page):
    if app == "writer":
        embedded = doc.createInstance("com.sun.star.text.TextEmbeddedObject")
        embedded.CLSID = CALC_CLSID
        embedded.setSize(_size(6000, 4000))
        doc.Text.insertTextContent(doc.Text.getEnd(), embedded, False)
        return embedded
    embedded = doc.createInstance("com.sun.star.drawing.OLE2Shape")
    page.add(embedded)
    embedded.CLSID = CALC_CLSID
    embedded.setPosition(_point(9000, 12000))
    embedded.setSize(_size(6000, 4000))
    return embedded


def _make_form(doc, page):
    shape = doc.createInstance("com.sun.star.drawing.ControlShape")
    model = doc.createInstance("com.sun.star.form.component.CommandButton")
    model.Name = "RibbonContextButton"
    model.Label = "Ribbon context"
    shape.Control = model
    forms = page.Forms
    if forms.Count == 0:
        form = doc.createInstance("com.sun.star.form.component.DataForm")
        form.Name = "RibbonContextForm"
        forms.insertByIndex(0, form)
    form = forms.getByIndex(0)
    form.insertByIndex(form.Count, model)
    return _add_shape(page, shape, 17000, 12000)


def target_kinds(app):
    """Object contexts that have a concrete UNO service route in this app."""
    kinds = ("object", "media", "form")
    return kinds + (("three_d",) if app in ("impress", "draw") else ())


def make_context_target(app, doc, kind):
    """Create one real selectable context object, keeping setup failures local."""
    page = _page(app, doc)
    if kind == "object":
        return _make_object(app, doc, page)
    if kind == "media":
        return _add_shape(page, doc.createInstance("com.sun.star.drawing.MediaShape"), 13000, 12000)
    if kind == "form":
        return _make_form(doc, page)
    if kind == "three_d" and app in ("impress", "draw"):
        return _add_shape(page, doc.createInstance("com.sun.star.drawing.Shape3DExtrudeObject"), 21000, 12000)
    raise ValueError(f"unsupported context target: {app}/{kind}")


def mode_contexts(app):
    """View-mode contexts supported by deterministic synchronous dispatch."""
    return MODE_CONTEXTS.get(app, ())


def prepare_calc_table(doc):
    """Select a concrete range for .uno:InsertCalcTable; return a cell inside it."""
    sheet = doc.Sheets.getByIndex(0)
    for column, value in enumerate(("Tên", "Số")):
        sheet.getCellByPosition(column, 0).String = value
    for row, (name, value) in enumerate((("Bút", 2), ("Vở", 3)), start=1):
        sheet.getCellByPosition(0, row).String = name
        sheet.getCellByPosition(1, row).Value = value
    doc.CurrentController.select(sheet.getCellRangeByName("A1:B3"))
    return sheet.getCellByPosition(0, 1)


def context_tab_id(kind):
    return TARGET_TAB_IDS.get(kind)


def unsupported_reason(app, tab_id, declared=False):
    """Specific fail-closed reason for a contextual tab not measured by a run."""
    if declared:
        return (f"{app}/{tab_id}: a deterministic UNO route was declared but setup or measurement failed; "
                "see the preceding failure")
    return f"{app}/{tab_id}: no deterministic UNO route is declared for this individual contextual tab"
