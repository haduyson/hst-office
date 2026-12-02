# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Sheets' Developer tab and status bar view buttons (hst-sheets-developer-views.patch), offline.

The patch text and the ribbon data behind it: the tab after Xem with its groups and the form controls of the familiar
spreadsheet application in its order, hidden until the HSTRibbon switch is on, Xem > Macro, Vietnamese strings for
every new label, the KeyTips, and the view buttons item of the status bar with its control registered for
.uno:PagebreakMode. The view buttons' rules are unit tested in C++ (CppunitTest_sc_hst_view_mode); the ribbon's
layout and command parity by scripts/patches/gla11y-fresh-tree.sh on a patched tree."""
import json
import os
import re
import unittest
import xml.etree.ElementTree as ET

from _paths import ROOT
from patch_sections import added, po_entries, removed, sections

PATCH = "hst-sheets-developer-views.patch"
UI = "sc/uiconfig/scalc/ui/notebookbar.ui"
# the familiar application's Developer > Insert > Form Controls, in its order
FORM_CONTROLS = [".uno:Pushbutton", ".uno:ComboBox", ".uno:CheckBox", ".uno:SpinButton", ".uno:ListBox",
                 ".uno:RadioButton", ".uno:GroupBox", ".uno:Label", ".uno:ScrollBar"]


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


class SheetsDeveloperViewsPatch(unittest.TestCase):
    def test_last_in_series(self):
        names = [n.strip() for n in read("patches", "libreoffice", "series").splitlines()
                 if n.strip() and not n.startswith("#")]
        self.assertIn(PATCH, names)
        for earlier in ("hst-ribbon-v3-ui.patch", "hst-ribbon-keytips-office.patch", "hst-ribbon-custom-hooks.patch",
                        "hst-ui-coat-statusbar.patch"):
            self.assertGreater(names.index(PATCH), names.index(earlier))

    def test_developer_tab_after_view_with_its_groups(self):
        ui = added(PATCH, UI)
        self.assertIn('<object class="GtkLabel" id="DevLabel">', ui)
        self.assertIn('context="TabbedCalc|DevTabLabel">~Developer<', ui)
        groups = re.findall(r'<object class="GtkGrid" id="(gdDevHst\w+)">', ui)
        self.assertEqual(groups, ["gdDevHstCode", "gdDevHstAddins", "gdDevHstControls", "gdDevHstXml"])
        for command in ("org.hst.office.vi:EditVba", ".uno:MacroDialog", ".uno:MacroRecorder", ".uno:RunMacro",
                        ".uno:OptionsSecurityDialog", ".uno:ExtensionManager", ".uno:SwitchControlDesignMode",
                        ".uno:ControlProperties", ".uno:BasicIDEAppear", ".uno:FormProperties", ".uno:ManageXMLSource"):
            self.assertIn(f'<property name="action-name">{command}</property>', ui)
        # the tab page follows the View tab's label in the file, so it stands after Xem
        after_view = ui.index("phbDev")
        self.assertLess(after_view, ui.index('id="DevLabel"'))
        # the Developer group of Phần mở rộng moved here
        self.assertIn('id="gdToolsMacro"', removed(PATCH, UI))
        self.assertNotIn('id="gdToolsMacro"', ui)

    def test_insert_menu_lists_the_form_controls_in_order(self):
        ui = added(PATCH, UI)
        menu = ui[ui.index('<object class="GtkMenu" id="Menu HstDevInsert">'):]
        menu = menu[:menu.index("</object>\n<object") if "</object>\n<object" in menu else len(menu)]
        actions = re.findall(r'<property name="action-name">([^<]+)</property>', menu)
        self.assertEqual(actions[:len(FORM_CONTROLS)], FORM_CONTROLS)
        for other in (".uno:Edit", ".uno:ImageControl", ".uno:FileControl", ".uno:Grid", ".uno:NavigationBar"):
            self.assertIn(other, actions)
        self.assertIn('id="btnDevHstInsert:Menu HstDevInsert"', ui)

    def test_view_tab_gets_the_macro_button(self):
        ui = added(PATCH, UI)
        self.assertIn('id="btnViewHstMacros:Menu HstViewMacros"', ui)
        menu = ui[ui.index('<object class="GtkMenu" id="Menu HstViewMacros">'):]
        self.assertEqual(re.findall(r'action-name">([^<]+)<', menu)[:2], [".uno:MacroDialog", ".uno:MacroRecorder"])

    def test_every_new_label_has_a_vietnamese_string(self):
        ui = added(PATCH, UI)
        contexts = set(re.findall(r'context="(TabbedCalc\|[^"]+)"', ui))
        po = po_entries(read("patches", "libreoffice", PATCH).replace("\n+", "\n"))
        # translated by an earlier patch (btnHstViewPageLayout: its msgid and msgstr change, see test_page_layout_view)
        existing = {"TabbedCalc|labelViewHstMacros", "TabbedCalc|btnHstViewPageLayout"}
        for context in sorted(contexts - existing):
            self.assertIn(context, po, context)
            self.assertTrue(po[context][1], context)
        self.assertEqual(po["TabbedCalc|DevTabLabel"][1], "Nhà phát triển")  # no access key: Alt, L opens it
        self.assertEqual(po["TabbedCalc|MenuHstDevInsert-CheckBox"][1], "Hộp kiểm")
        self.assertEqual(po["STR_HST_VIEW_PAGE_BREAK"][1], "Xem ngắt trang")
        self.assertEqual(po["STR_HST_VIEW_NORMAL"][1], "Thường")
        self.assertEqual(po["STR_HST_VIEW_PAGE_LAYOUT"], ("Page Layout", "Bố trí trang"))

    def test_hidden_until_switched_on(self):
        schema = added(PATCH, "officecfg/registry/schema/org/openoffice/Office/HSTRibbon.xcs")
        self.assertRegex(schema, r'oor:name="DeveloperTab" oor:type="xs:boolean"[\s\S]*<value>false</value>')
        # a new file of the HST ribbon adapter: the queue's patch lint lets a later patch add files under hst/ only
        switch = added(PATCH, "hst/ribbon/lo/ribbon-developer-tab.cxx")
        self.assertIn("bool Shown() { return officecfg::Office::HSTRibbon::DeveloperTab::get(); }", switch)
        self.assertIn("pPage->SetContext({});", switch)
        self.assertIn('RibbonController::ReloadApp("calc");', switch)
        self.assertIn("hst::ribbon::lo::ApplyDeveloperTab(*pNotebookBar);",
                      added(PATCH, "sfx2/source/notebookbar/SfxNotebookBar.cxx"))
        self.assertIn('<service name="vn.hasontech.hst.SheetsDeveloperTab"/>', added(PATCH, "sfx2/util/sfx.component"))
        self.assertIn("hst/ribbon/lo/ribbon-developer-tab \\", added(PATCH, "sfx2/Library_sfx.mk"))
        for path in (p for p in sections(PATCH) if p.startswith("hst/")):
            self.assertIn(path, ("hst/ribbon/lo/ribbon-developer-tab.hxx", "hst/ribbon/lo/ribbon-developer-tab.cxx"))

    def test_keytips(self):
        keys = added(PATCH, "sfx2/source/notebookbar/HstKeyTipOffice.hxx")
        for key, tip in (("scalc/DevLabel/org.hst.office.vi:EditVba", "V"), ("scalc/DevLabel/MacroDialog", "PM"),
                         ("scalc/DevLabel/MacroRecorder", "R"), ("scalc/DevLabel/btnDevHstInsert", "I"),
                         ("scalc/ViewLabel/btnViewHstMacros", "M")):
            self.assertIn(f'{{ "{key}", "{tip}" }}', keys)
        # the tab letter L comes from the general table (DevLabel)
        self.assertIn('{ "DevLabel", "L" }', read("patches", "libreoffice", "hst-ribbon-keytips.patch"))

    def test_status_bar_view_buttons(self):
        bar = added(PATCH, "sc/uiconfig/scalc/statusbar/statusbar.xml")
        item = re.search(r'<statusbar:statusbaritem xlink:href="\.uno:PagebreakMode"[^>]*/>', bar)
        self.assertIsNotNone(item)
        self.assertIn('statusbar:ownerdraw="true"', item.group(0))
        # left of the zoom slider, as in the familiar application
        registration = added(PATCH, "sc/source/ui/app/scdll.cxx")
        self.assertIn("ScHstViewModeControl            ::RegisterControl(FID_PAGEBREAKMODE,    pMod);", registration)
        control = added(PATCH, "sc/source/ui/hst/hstviewmodecontrol.cxx")
        self.assertIn("addStatusListener(PRINT_PREVIEW);", control)
        self.assertIn("DeferredViewCommand::Post(xFrame, aCommand);", control)
        self.assertIn("sc/source/ui/hst/hstviewmodecontrol \\", added(PATCH, "sc/Library_sc.mk"))
        self.assertIn("CppunitTest_sc_hst_view_mode \\", added(PATCH, "sc/Module_sc.mk"))

    def test_page_layout_view(self):
        # a view of the sheet itself (editable), not the print preview: its slot, command and label
        self.assertIn("#define FID_PAGELAYOUTMODE      (VIEW_MENU_START + 13)", added(PATCH, "sc/inc/sc.hrc"))
        self.assertIn("SfxBoolItem PageLayoutMode FID_PAGELAYOUTMODE", added(PATCH, "sc/sdi/scalc.sdi"))
        self.assertIn("FID_PAGELAYOUTMODE  [ ExecMethod = Execute; StateMethod = GetState; ]",
                      added(PATCH, "sc/sdi/tabvwsh.sdi"))
        self.assertIn('<node oor:name=".uno:PageLayoutMode" oor:op="replace">',
                      added(PATCH, "officecfg/registry/data/org/openoffice/Office/UI/CalcCommands.xcu"))
        self.assertIn('msgstr "~Bố trí trang"', added(PATCH, "translations/source/vi/officecfg/registry/data/org/"
                                                             "openoffice/Office/UI.po"))
        # the three views exclude each other; the page data and the page edges follow the view
        self.assertIn("case FID_PAGELAYOUTMODE:", added(PATCH, "sc/source/ui/view/tabvwsh3.cxx"))
        self.assertIn("rSet.Put(SfxBoolItem(FID_PAGELAYOUTMODE, bPageLayout));",
                      added(PATCH, "sc/source/ui/view/tabvwsha.cxx"))
        self.assertIn("if (aViewData.HasPageData())", added(PATCH, "sc/source/ui/view/tabview2.cxx"))
        self.assertIn("DrawHstPageLayout(nX1,nY1,nX2,nY2, *pContentDev);", added(PATCH, "sc/source/ui/view/gridwin4.cxx"))
        # the status bar and Xem > Bố trí trang set it
        self.assertIn('u".uno:PageLayoutMode"', added(PATCH, "sc/source/ui/inc/hstviewmode.hxx"))
        ui = added(PATCH, UI)
        self.assertIn('<property name="action-name">.uno:PageLayoutMode</property>', ui)
        self.assertIn('{ "scalc/ViewLabel/PageLayoutMode", "P" }',
                      added(PATCH, "sfx2/source/notebookbar/HstKeyTipOffice.hxx"))
        self.assertIn('+msgstr "Bố trí trang"', read("patches", "libreoffice", PATCH))
        self.assertIn("CppunitTest_sc_hst_page_layout \\", added(PATCH, "sc/Module_sc.mk"))

    def test_later_design_data(self):
        later = json.loads(read("data", "ribbon", "ribbon-v3-later.json"))["apps"]["sheets"]
        tab = later["tabs_after"]["ViewLabel"][0]
        self.assertEqual((tab["id"], tab["name"]), ("DevLabel", "Nhà phát triển"))
        self.assertEqual([g["cap"] for g in tab["groups"]], ["Mã", "Phần bổ trợ", "Điều khiển", "XML"])
        self.assertEqual(later["groups_drop"], {"ExtensionLabel": ["gdToolsMacro"]})

    def test_options_page_switch(self):
        root = ET.parse(os.path.join(ROOT, "extensions", "hst-vietnamese-tools", "dialogs", "Ribbon.xdl")).getroot()
        dlg = "{http://openoffice.org/2000/dialog}"
        boxes = {c.get(dlg + "id"): c for c in root.iter() if c.get(dlg + "id")}
        self.assertEqual(boxes["developerTab"].get(dlg + "checked"), "false")


if __name__ == "__main__":
    unittest.main()
