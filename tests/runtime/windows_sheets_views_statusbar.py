# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The status bar steps of check-windows-sheets-developer-views.py: the three view buttons (Thường, Bố trí trang,
Xem ngắt trang), the Page Layout view typed in, the page break preview's menu with the print area, and the buttons
pressed in the print preview. `run` is that check's Run (office, doc, ui, hwnd, check, shot, view, click_view)."""
import time

import windows_gui as wg
import windows_sheets_views_support as sv

DEVELOPER = "Nhà phát triển"
NORMAL, PAGE_LAYOUT, PAGE_BREAK = 0, 1, 2


def steps(run):
    tabs = sv.tabs(run.root())
    run.check("Developer tab hidden by default", DEVELOPER not in tabs and "Xem" in tabs, tabs)
    run.shot("default-ribbon-statusbar")
    run.check("status bar has the view buttons item", sv.view_item(run.root(), run.from_end) is not None,
              sv.view_item(run.root(), run.from_end))
    run.check("starts in the normal view", run.view() == "normal", run.view())
    run.click_view(PAGE_BREAK)
    run.check("status bar: Xem ngắt trang", run.view() == "page-break", run.view())
    run.shot("status-page-break")
    left, top, right, bottom = wg.window_rect(run.hwnd)
    sv.right_click(left + (right - left) // 3, top + (bottom - top) // 2)
    run.shot("page-break-context-menu-print-area")
    run.escape()
    run.click_view(PAGE_LAYOUT)
    run.check("status bar: Bố trí trang is the sheet's Page Layout view", run.view() == "page-layout", run.view())
    # typed in place, as in the normal view: 42 in D5
    sheet = run.doc.getSheets().getByIndex(0)
    run.doc.getCurrentController().select(sheet.getCellRangeByName("D5"))
    for vk in (ord("4"), ord("2"), wg.VK["enter"]):
        wg.key_press(vk, target=run.hwnd)
    value = sheet.getCellRangeByName("D5").getValue()
    run.check("Bố trí trang: a cell is typed in place", value == 42, value)
    run.shot("status-page-layout")
    run.ui.executeCommand(".uno:PrintPreview")  # the print preview: none of the three views
    time.sleep(3)
    run.check("print preview open", run.view() == "preview", run.view())
    run.shot("print-preview-statusbar")
    run.click_view(PAGE_LAYOUT)  # from the preview: it closes, then the Page Layout view
    time.sleep(2)
    run.check("status bar: Bố trí trang from the preview", run.view() == "page-layout", run.view())
    run.ui.executeCommand(".uno:PrintPreview")
    time.sleep(3)
    run.click_view(NORMAL)
    time.sleep(2)
    run.check("status bar: Thường from the preview", run.view() == "normal", run.view())
    run.shot("status-normal")

