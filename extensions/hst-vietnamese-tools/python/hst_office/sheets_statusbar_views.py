# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Sheets' status bar keeps its view buttons (Thường, Bố trí trang, Xem ngắt trang) for every user, as Excel's
status bar always has Normal, Page Layout and Page Break Preview left of the zoom slider.

The shipped status bar has the buttons (item .uno:PagebreakMode, hst-sheets-developer-views.patch). A profile whose
Sheets status bar was customized keeps its own copy, written before the buttons existed, and would never show them.
At each start (OnStartApp) this job looks at that copy only: when it lacks the item, the item of the shipped status
bar is inserted left of the zoom slider (else left of the zoom percentage, else at the end) and stored. Every other
item of the copy stays as the user left it, and an item already there is never added twice."""
import unohelper
from com.sun.star.lang import XServiceInfo
from com.sun.star.task import XJob

from . import diag_log

JOB_NAME = "org.hst.office.vi.SheetsStatusbarViewsJob"
MODULE = "com.sun.star.sheet.SpreadsheetDocument"
STATUSBAR = "private:resource/statusbar/statusbar"
VIEW_BUTTONS = ".uno:PagebreakMode"
ANCHORS = (".uno:ZoomSlider", ".uno:Zoom")  # the buttons go left of the first one present


def command_of(item):
    """The CommandURL of a status bar item (a sequence of PropertyValue)."""
    for prop in item:
        if prop.Name == "CommandURL":
            return prop.Value
    return ""


def insert_position(commands):
    """Where the view buttons go in a status bar with these commands, None when they are already there."""
    if VIEW_BUTTONS in commands:
        return None
    for anchor in ANCHORS:
        if anchor in commands:
            return commands.index(anchor)
    return len(commands)


def insert_item(settings, position, item):
    """settings.insertByIndex with the item typed as the container wants it: a tuple of PropertyValue goes over the
    bridge as a sequence of any, which the status bar container refuses."""
    import uno
    uno.invoke(settings, "insertByIndex", (position, uno.Any("[]com.sun.star.beans.PropertyValue", tuple(item))))


def migrate(manager):
    """Adds the view buttons to the customized Sheets status bar of `manager` (the module's
    XModuleUIConfigurationManager2); returns "default", "present", "no-default-item" or "added"."""
    if manager.isDefaultSettings(STATUSBAR):
        return "default"  # the shipped status bar, which has the buttons
    settings = manager.getSettings(STATUSBAR, True)
    commands = [command_of(settings.getByIndex(i)) for i in range(settings.getCount())]
    position = insert_position(commands)
    if position is None:
        return "present"
    shipped = manager.getDefaultSettings(STATUSBAR)
    items = [shipped.getByIndex(i) for i in range(shipped.getCount())]
    item = next((i for i in items if command_of(i) == VIEW_BUTTONS), None)
    if item is None:
        return "no-default-item"  # an office without the buttons: nothing to copy
    insert_item(settings, position, item)
    manager.replaceSettings(STATUSBAR, settings)
    manager.store()
    return "added"


def run(ctx):
    supplier = ctx.ServiceManager.createInstanceWithContext(
        "com.sun.star.ui.ModuleUIConfigurationManagerSupplier", ctx)
    return migrate(supplier.getUIConfigurationManager(MODULE))


class SheetsStatusbarViewsJob(unohelper.Base, XServiceInfo, XJob):
    def __init__(self, ctx):
        self.ctx = ctx

    def getImplementationName(self):
        return JOB_NAME

    def supportsService(self, name):
        return name in self.getSupportedServiceNames()

    def getSupportedServiceNames(self):
        return ("com.sun.star.task.Job",)

    def execute(self, arguments):
        try:
            result = run(self.ctx)
            if result == "added":
                diag_log.info("sheets_statusbar_views", "view buttons added to the customized status bar")
        except Exception:  # noqa: BLE001 - never block or break start-up
            diag_log.exception("sheets_statusbar_views")
        return None
