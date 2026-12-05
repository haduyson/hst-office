# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Command labels that feature search (Alt+Q) shows read like the HST ribbons and the Vietnamese office terms.

Feature search lists a command by its Label (the menu shows the ContextLabel), so a label that is right in its menu can
still read wrong in the result list: "Cột" for Insert Section, a bare "Xóa" for Clear Direct Formatting in charts.
Table insert commands follow the HST ribbons and Word tables (rows "phía trên"/"phía dưới", columns
"bên trái"/"bên phải") in Writer, Sheets and Slides; indent is "thụt lề", never "căn lề" (alignment, margin).
The rows live in l10n/vi-overrides.jsonl, applied at build time by scripts/l10n/apply-overrides.py.
"""
import json
import os
import unittest

from _paths import ROOT

OVERRIDES = os.path.join(ROOT, "l10n", "vi-overrides.jsonl")
UI_PO = "officecfg/registry/data/org/openoffice/Office/UI.po"


def key(module, command, prop, group="Commands"):
    return f"{module}.xcu\\n..{module}.UserInterface.{group}..uno:{command}\\n{prop}\\nvalue.text"


# msgctxt -> (English source, Vietnamese)
EXPECTED = {
    key("ChartCommands", "ResetAttributes", "Label"): ("Clear", "Xóa định dạng"),
    key("GenericCommands", "IncrementIndent", "ContextLabel"): ("Increase Indent", "Tăng thụt lề"),
    key("GenericCommands", "DecrementIndent", "ContextLabel"): ("Decrease Indent", "Giảm thụt lề"),
    key("WriterCommands", "InsertSection", "Label"): ("Columns", "Phần"),
    key("CalcCommands", "InsertRowsBefore", "Label"): ("Insert ~Rows Above", "Chèn ~hàng phía trên"),
    key("CalcCommands", "InsertRowsBefore", "ContextLabel"): ("Rows ~Above", "Hàng phía ~trên"),
    key("CalcCommands", "InsertRowsBefore", "PopupLabel"): ("Insert Rows ~Above", "Chèn hàng phía ~trên"),
    key("CalcCommands", "InsertRowsAfter", "Label"): ("Insert ~Rows Below", "Chèn ~hàng phía dưới"),
    key("CalcCommands", "InsertRowsAfter", "ContextLabel"): ("Rows ~Below", "Hàng phía ~dưới"),
    key("CalcCommands", "InsertRowsAfter", "PopupLabel"): ("Insert Rows ~Below", "Chèn hàng phía ~dưới"),
    key("CalcCommands", "InsertColumnsBefore", "Label"): ("Insert Co~lumns Before", "Chèn cộ~t bên trái"),
    key("CalcCommands", "InsertColumnsBefore", "ContextLabel"): ("Columns ~Before", "Cột bên ~trái"),
    key("CalcCommands", "InsertColumnsBefore", "PopupLabel"): ("Insert Columns ~Before", "Chèn cột bên ~trái"),
    key("CalcCommands", "InsertColumnsAfter", "Label"): ("Insert Co~lumns After", "Chèn cộ~t bên phải"),
    key("CalcCommands", "InsertColumnsAfter", "ContextLabel"): ("Columns ~After", "Cột bên ~phải"),
    key("CalcCommands", "InsertColumnsAfter", "PopupLabel"): ("Insert Columns ~After", "Chèn cột bên ~phải"),
    key("WriterCommands", "InsertColumnsBefore", "Label"): ("Insert Columns Before", "Chèn cột bên trái"),
    key("WriterCommands", "InsertColumnsBefore", "ContextLabel"): ("Columns B~efore", "Cột bên ~trái"),
    key("WriterCommands", "InsertColumnsBefore", "TooltipLabel"): ("Insert columns before", "Chèn cột bên trái"),
    key("WriterCommands", "InsertColumnsAfter", "Label"): ("Insert Columns After", "Chèn cột bên phải"),
    # B: P is "Hàng ~phía trên" and H is "~Hàng" in Writer > Table > Insert
    key("WriterCommands", "InsertColumnsAfter", "ContextLabel"): ("Columns A~fter", "Cột ~bên phải"),
    key("WriterCommands", "InsertColumnsAfter", "TooltipLabel"): ("Insert columns after", "Chèn cột bên phải"),
    key("DrawImpressCommands", "InsertColumnsBefore", "Label", "Popups"): ("Insert Column Before", "Chèn cột bên trái"),
    key("DrawImpressCommands", "InsertColumnsAfter", "Label", "Popups"): ("Insert Column After", "Chèn cột bên phải"),
    # owner 2026-12-05: the Vietnamese Office names, and "Record" is the verb, not a database record
    key("GenericCommands", "AutoSum", "Label"): ("Sum", "Tự động tính tổng"),
    key("CalcCommands", "HandleDuplicateRecords", "Label"): ("Duplicates...", "Loại bỏ trùng lặp"),
    key("CalcCommands", "InsertObjectStarMath", "Label"): ("~Formula Object...", "P~hương trình"),
    key("WriterCommands", "InsertObjectStarMath", "Label"): ("~Formula Object...", "P~hương trình"),
    key("GenericCommands", "InsertMath", "Label"): ("~Formula Object...", "P~hương trình"),
    key("CalcCommands", "InsertObjectStarMath", "TooltipLabel"): ("Insert Formula Object", "Phương trình"),
    key("WriterCommands", "InsertObjectStarMath", "TooltipLabel"): ("Insert Formula Object", "Phương trình"),
    key("GenericCommands", "InsertMath", "TooltipLabel"): ("Insert Formula Object", "Phương trình"),
    key("WriterCommands", "TrackChanges", "Label"): ("~Record", "~Ghi lại thay đổi"),
    key("WriterCommands", "TrackChanges", "TooltipLabel"): ("Record Tracked Changes", "Ghi lại thay đổi"),
    key("WriterCommands", "ShowTrackedChanges", "Label"): ("Show Tracked Changes", "Hiện thay đổi"),
    key("WriterCommands", "ShowTrackedChanges", "TooltipLabel"): ("Show tracked changes", "Hiện thay đổi"),
    key("WriterCommands", "ViewTrackChanges", "Label"): ("Show Tracked ~Changes", "Hiện tha~y đổi"),
    key("CalcCommands", "TraceChangeMode", "Label"): ("~Record", "~Ghi lại thay đổi"),
}
# ribbon buttons with their own text: (file, msgctxt, English source) -> Vietnamese
RIBBON = {
    ("sw/messages.po", "TabbedWriter|hstUxLabel", "Equation"): "Phương trình",
    ("sc/messages.po", "TabbedCalc|btnHstAutoSum1", "AutoSum"): "Tự động tính tổng",
    ("sc/messages.po", "TabbedCalc|btnFunctionsHstAutoSum", "AutoSum"): "Tự động tính tổng",
    ("sc/messages.po", "TabbedCalc|btnDataHandleDuplicateRecords", "Remove Duplicates"): "Loại bỏ trùng lặp",
    ("sc/messages.po", "TabbedCalc|btnReviewTraceChangeMode", "Track\\nChanges"): "Ghi lại\\nthay đổi",
}
# labels reviewed and kept: owner decisions and the approved ribbon names
KEPT = {
    key("GenericCommands", "CharBackColor", "Label"): "Màu tô sáng",
    key("GenericCommands", "IncrementIndent", "Label"): "Tăng thụt lề",
    key("GenericCommands", "DecrementIndent", "Label"): "Giảm thụt lề",
    key("GenericCommands", "MacroManager", "Label"): "Trình quản lý macro",
    key("GenericCommands", "CommandPopup", "Label"): "Tìm tính năng",
    key("WriterCommands", "PageDialog", "Label"): "Thiết lập t~rang",
    key("WriterCommands", "WordCountDialog", "Label", "Popups"): "Đếm ~từ",
}


def load_overrides():
    rows = {}
    with open(OVERRIDES, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                row = json.loads(line)
                if row["file"] == UI_PO:
                    rows.setdefault(row["msgctxt"], []).append(row)
    return rows


class ViFeatureSearchLabelsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_overrides()

    def test_reviewed_labels_are_overridden_once(self):
        for context, (english, vietnamese) in EXPECTED.items():
            with self.subTest(context=context):
                rows = self.rows.get(context, [])
                self.assertEqual(len(rows), 1)
                self.assertEqual((rows[0]["msgid"], rows[0]["msgstr"]), (english, vietnamese))
                self.assertTrue(rows[0]["reason"].strip())
                # one access key at most, never on a letter with a diacritic
                self.assertEqual(rows[0]["msgstr"].count("~"), english.count("~"))
                if "~" in vietnamese:
                    self.assertTrue(vietnamese[vietnamese.index("~") + 1].isascii())

    def test_ribbon_buttons_use_the_same_names(self):
        with open(OVERRIDES, encoding="utf-8") as handle:
            rows = [json.loads(line) for line in handle if line.strip()]
        for (po, context, english), vietnamese in RIBBON.items():
            with self.subTest(context=context, english=english):
                self.assertEqual([row["msgstr"] for row in rows
                                  if (row["file"], row["msgctxt"], row["msgid"]) == (po, context, english)],
                                 [vietnamese])

    def test_kept_labels_are_unchanged(self):
        for context, vietnamese in KEPT.items():
            with self.subTest(context=context):
                self.assertEqual([row["msgstr"] for row in self.rows.get(context, [])], [vietnamese])

    def test_table_insert_labels_use_one_wording(self):
        for context, (_, vietnamese) in EXPECTED.items():
            if "uno:InsertRows" in context or "uno:InsertColumns" in context:
                with self.subTest(context=context):
                    plain = vietnamese.replace("~", "")
                    self.assertNotIn(" ở ", f" {plain} ")
                    self.assertNotIn("phía trước", plain)
                    self.assertNotIn("phía sau", plain)
                    self.assertEqual(plain, plain[0] + plain[1:].lower())  # sentence case

    def test_indent_is_never_alignment(self):
        for command in ("IncrementIndent", "DecrementIndent"):
            for prop in ("Label", "ContextLabel", "TooltipLabel"):
                for row in self.rows.get(key("GenericCommands", command, prop), []):
                    with self.subTest(command=command, prop=prop):
                        self.assertIn("thụt lề", row["msgstr"])
                        self.assertNotIn("căn lề", row["msgstr"])


if __name__ == "__main__":
    unittest.main()
