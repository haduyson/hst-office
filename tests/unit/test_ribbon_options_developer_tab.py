# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Tùy chọn ▸ HST Office ▸ Ribbon: the switch of HST Sheets' Developer tab (off by default, as in the familiar
spreadsheet application), read and written through the core's vn.hasontech.hst.SheetsDeveloperTab service; a core
without that service greys out only this switch."""
import os
import unittest
import xml.etree.ElementTree as ET

from install_id_support import DLG, EXT
from test_ribbon_options import FakeService, handler, make_window


class DeveloperTabSwitch(unittest.TestCase):
    def test_page_texts(self):
        root = ET.parse(os.path.join(EXT, "dialogs", "Ribbon.xdl")).getroot()
        controls = {c.get(DLG + "id"): c for c in root.iter() if c.get(DLG + "id")}
        self.assertEqual(controls["developerTab"].get(DLG + "value"), "Hiện thẻ Nhà phát triển trong HST Sheets")
        self.assertEqual(controls["developerTab"].get(DLG + "checked"), "false")
        self.assertEqual(controls["developerHeading"].get(DLG + "value"), "Thẻ Nhà phát triển")
        self.assertIn("điều khiển biểu mẫu", controls["developerNote"].get(DLG + "value"))

    def test_developer_tab_loads_and_ok_saves_a_change_only(self):
        service = FakeService(developer=False)
        page = handler(service)
        window, controls = make_window()
        page.callHandlerMethod(window, "initialize", "external_event")
        controls["developerTab"].setEnable.assert_called_with(True)
        controls["developerTab"].setState.assert_called_with(0)
        controls["recentEnabled"].getState.return_value = 1
        controls["developerTab"].getState.return_value = 0
        page.callHandlerMethod(window, "ok", "external_event")
        self.assertNotIn("set", [c["Action"] for c in service.calls])
        controls["developerTab"].getState.return_value = 1
        page.callHandlerMethod(window, "ok", "external_event")
        self.assertEqual(service.calls[-1], {"Action": "set", "Enabled": True})
        self.assertTrue(service.developer)
        # saved once: a second OK with the same state writes nothing
        page.callHandlerMethod(window, "ok", "external_event")
        self.assertEqual([c["Action"] for c in service.calls].count("set"), 1)

    def test_core_without_the_developer_service_greys_out_only_that_switch(self):
        service = FakeService(has_developer=False)
        page = handler(service)
        window, controls = make_window()
        self.assertTrue(page.callHandlerMethod(window, "initialize", "external_event"))
        controls["developerTab"].setEnable.assert_called_with(False)
        controls["recentEnabled"].setEnable.assert_called_with(True)
        controls["status"].setText.assert_called_with("")
        controls["recentEnabled"].getState.return_value = 0
        controls["developerTab"].getState.return_value = 1
        page.callHandlerMethod(window, "ok", "external_event")
        self.assertEqual(service.calls[-1], {"Action": "setRecentEnabled", "Enabled": False})



if __name__ == "__main__":
    unittest.main()
