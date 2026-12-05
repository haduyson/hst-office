# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Writer: Alt+Shift+F10 opens the menu of the "Tùy chọn tự sửa" button, as in the reference suite.

Reads hst-autocorrect-options-keyboard.patch, the series, the shortcut parity table, the HST extension (Alt+Q words,
offline help) and docs/SHORTCUTS-MSOFFICE.md. The behaviour (the key keeps the button, Enter on the first item undoes the list,
Esc keeps it) is run by CppunitTest_sw_core_doc.
"""
import json
import os
import re
import sys
import unittest
import xml.etree.ElementTree as ET

from _paths import ROOT
from test_ribbon_group_button import added, sections

sys.path.insert(0, os.path.join(ROOT, "scripts", "ribbon"))
import accelerators_model as accel  # noqa: E402

PATCHES = os.path.join(ROOT, "patches", "libreoffice")
PATCH = os.path.join(PATCHES, "hst-autocorrect-options-keyboard.patch")
EXT = os.path.join(ROOT, "extensions", "hst-vietnamese-tools")
COMMAND = ".uno:HstAutoCorrectOptionsMenu"
KEY = "F10_SHIFT_MOD2"
ACCEL = "officecfg/registry/data/org/openoffice/Office/Accelerators.xcu"
UI_PO = "translations/source/vi/officecfg/registry/data/org/openoffice/Office/UI.po"


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def series():
    return [line.strip() for line in read(os.path.join(PATCHES, "series")).splitlines()
            if line.strip() and not line.startswith("#")]


class AutoCorrectOptionsKeyboardTest(unittest.TestCase):
    def test_last_in_series_after_the_button(self):
        names = series()
        self.assertEqual(names.count("hst-autocorrect-options-keyboard.patch"), 1)
        self.assertGreater(names.index("hst-autocorrect-options-keyboard.patch"),
                           names.index("hst-autocorrect-options-button.patch"))
        self.assertGreater(names.index("hst-autocorrect-options-keyboard.patch"),
                           names.index("hst-autocorrect-ribbon-switch.patch"))

    def test_patch_touches_only_its_files(self):
        self.assertEqual(set(sections(PATCH)), {
            ACCEL, "officecfg/registry/data/org/openoffice/Office/UI/WriterCommands.xcu", "sw/inc/cmdid.h",
            "sw/qa/core/doc/doc.cxx", "sw/sdi/_textsh.sdi", "sw/sdi/swriter.sdi",
            "sw/source/uibase/docvw/HstAutoCorrectOptionsWin.cxx", "sw/source/uibase/docvw/edtwin.cxx",
            "sw/source/uibase/inc/HstAutoCorrectOptionsWin.hxx", "sw/source/uibase/shells/textsh1.cxx", UI_PO})
        # only additions, except the one line of edtwin.cxx that hid the button for every key
        removed = {name: lines for name, (_add, lines, _new) in sections(PATCH).items() if lines}
        self.assertEqual(list(removed), ["sw/source/uibase/docvw/edtwin.cxx"])

    def test_writer_binds_alt_shift_f10_on_every_platform(self):
        bound = accel.patch_bindings(read(PATCH))
        self.assertEqual(bound, [(KEY, "HstAutoCorrectOptionsMenu")] * 2)  # TextDocument and GlobalDocument
        text = added(PATCH, ACCEL)
        self.assertNotIn("install:module", text)
        for module in ("com.sun.star.text.TextDocument", "com.sun.star.text.GlobalDocument"):
            self.assertRegex(read(PATCH), r'<node oor:name="%s" oor:op="replace">\n\+\s+<!-- HST Office: Alt\+Shift\+F10'
                             % re.escape(module))

    def test_no_other_patch_or_the_extension_binds_the_key(self):
        for name in series():
            if name == "hst-autocorrect-options-keyboard.patch":
                continue
            with self.subTest(patch=name):
                keys = {key for key, _command in accel.patch_bindings(read(os.path.join(PATCHES, name)))}
                self.assertNotIn(KEY, keys)
        for platform in ("unxwnt", "macosx"):
            extension = accel.load([os.path.join(ROOT, accel.EXTENSION)], platform)
            for scope in extension.values():
                self.assertNotIn(KEY, scope)

    def test_parity_table_row(self):
        rows = json.loads(read(os.path.join(ROOT, "data", "ribbon", "shortcuts-office-parity.json")))["rows"]
        row = [r for r in rows if r["app"] == "writer" and r["key"] == KEY]
        self.assertEqual(len(row), 1)
        self.assertEqual(row[0]["office"], "Alt+Shift+F10")
        self.assertEqual(row[0]["uno"], ["HstAutoCorrectOptionsMenu"])
        self.assertEqual(row[0]["status"], "match")
        self.assertEqual(row[0]["via"], "hst-autocorrect-options-keyboard.patch")
        # Shift+F10 is not taken: VCL turns it into the context menu command
        self.assertFalse([r for r in rows if r["key"] == "F10_SHIFT"])

    def test_command_slot_and_state(self):
        self.assertIn("#define FN_HST_AUTOCORRECT_OPTIONS_MENU (FN_FORMAT + 21)", added(PATCH, "sw/inc/cmdid.h"))
        sdi = added(PATCH, "sw/sdi/swriter.sdi")
        self.assertIn("SfxVoidItem HstAutoCorrectOptionsMenu FN_HST_AUTOCORRECT_OPTIONS_MENU", sdi)
        # the state is asked before running: without a button the key does nothing
        self.assertIn("FastCall = FALSE,", sdi)
        self.assertIn("AccelConfig = TRUE,", sdi)
        self.assertIn("FN_HST_AUTOCORRECT_OPTIONS_MENU", added(PATCH, "sw/sdi/_textsh.sdi"))
        shell = added(PATCH, "sw/source/uibase/shells/textsh1.cxx")
        self.assertIn("pButton->OpenMenu();", shell)
        self.assertIn("if (!GetView().GetEditWin().GetHstAutoCorrectOptions())\n                rSet.DisableItem(nWhich);",
                      shell)

    def test_key_keeps_the_button_and_the_focus_returns(self):
        edtwin = added(PATCH, "sw/source/uibase/docvw/edtwin.cxx")
        self.assertIn("SwHstAutoCorrectOptionsWin::IsMenuKey(m_rView, rKEvt.GetKeyCode())", edtwin)
        button = added(PATCH, "sw/source/uibase/docvw/HstAutoCorrectOptionsWin.cxx")
        self.assertIn('constexpr OUString MENU_COMMAND = u".uno:HstAutoCorrectOptionsMenu"_ustr;', button)
        self.assertIn("vcl::CommandInfoProvider::GetCommandKeyCodeShortcut(MENU_COMMAND", button)
        self.assertIn("Application::PostUserEvent(LINK(this, SwHstAutoCorrectOptionsWin, OpenMenuHdl))", button)
        self.assertIn("{ &m_pOpenMenuEvent, &m_pHighlightEvent }", button)
        self.assertIn("Application::RemoveUserEvent(*ppEvent);", button)
        self.assertIn("m_xMenuButton->set_active(true);", button)
        # opened from the keyboard, the VCL menu starts on its first item, as the GTK one does
        self.assertIn("pMenu->HighlightItem(nPos);", button)
        self.assertIn("m_pEditWin->GrabFocus();", button)
        # the tooltip of the button names the key
        self.assertIn("vcl::CommandInfoProvider::GetCommandShortcut(MENU_COMMAND", button)

    def test_label_and_tooltip_in_vietnamese(self):
        commands = added(PATCH, "officecfg/registry/data/org/openoffice/Office/UI/WriterCommands.xcu")
        root = ET.fromstring('<r xmlns:oor="http://openoffice.org/2001/registry">%s</r>' % commands)
        node = root.find("node")
        self.assertEqual(node.get("{http://openoffice.org/2001/registry}name"), COMMAND)
        self.assertIn("Open the menu of the AutoCorrect Options button", commands)
        po = added(PATCH, UI_PO)
        for prop, msgstr in (("Label", "Menu tùy chọn tự sửa"),
                             ("TooltipLabel", "Mở menu của nút Tùy chọn tự sửa cạnh danh sách vừa tự tạo khi nhập")):
            self.assertIn('"..WriterCommands.UserInterface.Commands..uno:HstAutoCorrectOptionsMenu\\n"\n"%s\\n"' % prop, po)
            self.assertIn('msgstr "%s"' % msgstr, po)

    def test_cppunit_covers_keyboard_and_escape(self):
        qa = added(PATCH, "sw/qa/core/doc/doc.cxx")
        for name in ("testHstAutoCorrectOptionsMenuFromKeyboard", "testHstAutoCorrectOptionsMenuEscape"):
            self.assertIn(f"CPPUNIT_TEST_FIXTURE(SwCoreDocTest, {name})", qa)
        self.assertIn("HstMenuKeyboard aKeyboard({ KEY_RETURN });", qa)
        self.assertIn("vcl::KeyCode aMenuKey(KEY_F10, KEY_SHIFT | KEY_MOD2);", qa)

    def test_feature_search_words_at_the_end_of_keywords(self):
        root = ET.parse(os.path.join(EXT, "FeatureSearch.xcu")).getroot()
        oor = "{http://openoffice.org/2001/registry}"
        keywords = root.find(f"node[@{oor}name='Keywords']")
        names = [node.get(oor + "name") for node in keywords.findall("node")]
        self.assertEqual(len(names), len(set(names)))
        # the Tự sửa entries stay together at the end, this one last
        self.assertEqual(names[-3:], ["autolistwhiletyping", "onlineautoformat", "autocorrectoptionsmenu"])
        last = keywords.findall("node")[-1]
        self.assertEqual(last.find(f"prop[@{oor}name='Command']/value").text, COMMAND)
        self.assertIn("alt shift f10", last.find(f"prop[@{oor}name='Words']/value").text)

    def test_shortcut_lists_name_the_key(self):
        help_page = read(os.path.join(EXT, "help", "phim-tat.html"))
        self.assertIn("Alt</kbd>+<kbd>Shift</kbd>+<kbd>F10</kbd>", help_page)
        # macOS: Option+Shift+F10; F10 is the mute key of a MacBook unless fn is held
        mac = help_page.split("<caption>Các phím khác trên macOS</caption>", 1)[1].split("</table>", 1)[0]
        self.assertIn("<kbd>fn</kbd>+<kbd>⌥ Option</kbd>+<kbd>Shift</kbd>+<kbd>F10</kbd>", mac)
        doc = read(os.path.join(ROOT, "docs", "SHORTCUTS-MSOFFICE.md"))
        self.assertIn("| Alt+Shift+F10 |", doc)
        self.assertIn("MacBook: fn+Option+Shift+F10", doc)
        self.assertIn("hst-autocorrect-options-keyboard.patch", doc)


if __name__ == "__main__":
    unittest.main()
