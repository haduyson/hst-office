# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""ND30 wizard options: the page-number switch (remembered per user, on by default as ND30 Phụ lục I, Mục I, khoản 7
asks), a typed rule length in mm or cm within limits, Enter never inserting (no default button), what was entered
coming back in the next wizard of the session, and the rows that follow the type's data: "Kính gửi" only where the type
addresses someone, "Thẩm quyền ban hành" editable in the wizard for the types whose body opens with it.
Wizard tests use the fake dialog of test_nd30_wizard_model_order."""
import json
import os
import tempfile
import unittest
from unittest import mock

import _paths  # noqa: F401
from test_nd30_wizard_model_order import FakeDialog
from hst_office import nd30, nd30_layout, nd30_prefs, nd30_rule_length as rules, wizard_nd30
from hst_office.data_files import load_locale

STRINGS = load_locale("vi")


def make_wizard(page_numbers=True, rule="2/5"):
    wizard_nd30.Dialog, wizard_nd30.palette = FakeDialog, lambda ctx: {"muted": 1, "error": 2, "link": 0}
    with mock.patch.object(nd30_prefs, "load_agency_rule", return_value=rule), \
            mock.patch.object(nd30_prefs, "load_page_numbers", return_value=page_numbers):
        return wizard_nd30.Nd30Wizard(None, STRINGS)


def choose(wizard, type_id):
    wizard.picker.current = type_id
    wizard.refresh()


def accept(wizard):
    wizard.d.end = mock.Mock()
    with mock.patch.object(nd30_prefs, "save_agency_rule"), mock.patch.object(nd30_prefs, "save_page_numbers") as save:
        wizard._accept()
    return save


class Base(unittest.TestCase):
    def setUp(self):
        nd30_prefs.SessionFields.forget()
        self.addCleanup(nd30_prefs.SessionFields.forget)


class PageNumberSwitch(Base):
    def test_file_default_remembered_and_damaged(self):
        with tempfile.TemporaryDirectory() as home:
            path = nd30_prefs.choices_path(home)
            self.assertIs(nd30_prefs.read_page_numbers(path), True)  # never chosen: as ND30 asks
            self.assertTrue(nd30_prefs.write_page_numbers(path, False))
            self.assertIs(nd30_prefs.read_page_numbers(path), False)
            with open(path, encoding="utf-8") as handle:
                self.assertEqual(json.load(handle), {"pageNumbers": False})  # switches only, no document text
            self.assertFalse(os.path.exists(path + ".tmp"))
            for damaged in ("{", "[]", '{"pageNumbers": "no"}'):
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(damaged)
                with mock.patch.object(nd30_prefs.diag_log, "exception"):
                    self.assertIs(nd30_prefs.read_page_numbers(path), True, damaged)

    def test_unwritable_profile_is_reported_not_raised(self):
        with tempfile.TemporaryDirectory() as home:
            blocker = os.path.join(home, "hst-nd30")
            open(blocker, "w").close()  # a file where the folder should be
            with mock.patch.object(nd30_prefs.diag_log, "exception"):
                self.assertFalse(nd30_prefs.write_page_numbers(nd30_prefs.choices_path(home), True))

    def test_wizard_opens_with_the_remembered_switch_and_accept_remembers_it(self):
        w = make_wizard(page_numbers=False)
        self.assertEqual(w.d.model.getByName("pageNumbers").State, 0)
        self.assertIs(w.outcome()["page_numbers"], False)
        save = accept(w)
        save.assert_called_once_with(None, False)
        on = make_wizard(page_numbers=True)
        self.assertEqual(on.d.model.getByName("pageNumbers").State, 1)
        on.d.model.getByName("pageNumbers").State = 0
        accept(on).assert_called_once_with(None, False)


class TypedRuleLength(Base):
    def test_parse_length_units_and_limits(self):
        for text, unit, mm in (("30", "mm", 30.0), ("32,5", "mm", 32.5), ("3", "cm", 30.0), ("3 cm", "mm", 30.0),
                               ("25mm", "cm", 25.0), ("0,5 cm", "mm", 5.0), ("6cm", "mm", 60.0), ("5", "mm", 5.0)):
            self.assertEqual(rules.parse_length(text, unit), mm, (text, unit))
        for text, unit in (("4", "mm"), ("61", "mm"), ("7", "cm"), ("abc", "mm"), ("", "mm"), ("nan", "mm"),
                           ("inf", "mm"), ("-3", "cm")):
            self.assertIsNone(rules.parse_length(text, unit), (text, unit))

    def test_wizard_row_takes_cm_and_refuses_out_of_range(self):
        w = make_wizard(rule="mm:30")
        model = w.d.model
        self.assertEqual((model.getByName("agencyRuleUnit").Enabled, model.getByName("agencyRuleMm").Text), (True, "30"))
        w.d.select("agencyRuleUnit", rules.UNITS.index("cm"))
        w.d.set_text("agencyRuleMm", "3,5")
        self.assertTrue(w.refresh())
        self.assertEqual(w.read()[1][rules.FIELD], "mm:35")
        w.d.set_text("agencyRuleMm", "7")  # 7 cm: wider than the agency cell
        self.assertFalse(w.refresh())
        self.assertIn(STRINGS["nd30"]["agencyRuleMmError"], model.getByName("status").Label)
        self.assertFalse(model.getByName("btnOk").Enabled)

    def test_default_stays_two_fifths_with_the_length_off(self):
        w = make_wizard()
        self.assertEqual(w.read()[1][rules.FIELD], "2/5")
        self.assertFalse(w.d.model.getByName("agencyRuleMm").Enabled)
        self.assertFalse(w.d.model.getByName("agencyRuleUnit").Enabled)


class EnterNeverInserts(Base):
    def test_no_default_button_and_multi_line_fields(self):
        w = make_wizard()
        buttons = [n for n in w.d.order if w.d.model.getByName(n).kind == "button"]
        self.assertEqual([n for n in buttons if w.d.model.getByName(n).DefaultButton], [])
        self.assertIsNotNone(w.d.model.getByName("btnOk").callback)  # the button still inserts


class EnteredAgain(Base):
    def test_next_wizard_opens_with_what_was_inserted(self):
        w = make_wizard()
        choose(w, "quyet-dinh")
        w.d.set_text("agency", "Ủy ban nhân dân tỉnh Bắc Ninh")
        w.d.set_text("body", "Căn cứ Luật Tổ chức chính quyền địa phương;\nĐiều 1. Nội dung")
        w.d.model.getByName("duplex").State = 1
        accept(w)
        again = make_wizard()
        self.assertEqual(again.picker.current, "quyet-dinh")
        self.assertEqual(again.d.get("agency"), "Ủy ban nhân dân tỉnh Bắc Ninh")
        self.assertIn("Điều 1. Nội dung", again.d.get("body"))
        self.assertIs(again.d.get("duplex"), True)
        self.assertIn("ỦY BAN NHÂN DÂN TỈNH BẮC", again.d.get("preview"))  # wrapped in the preview column

    def test_cancel_keeps_it_too_and_new_entry_clears_it(self):
        w = make_wizard()
        w.d.set_text("signerName", "Nguyễn Văn An")
        w._closed()  # Cancel, Esc or the close box
        again = make_wizard()
        self.assertEqual(again.d.get("signerName"), "Nguyễn Văn An")
        again.clear()
        self.assertEqual(again.d.get("signerName"), "")
        self.assertRegex(again.d.get("date"), r"^\d{2}/\d{2}/\d{4}$")
        self.assertIsNone(nd30_prefs.SessionFields.recall())
        self.assertEqual(make_wizard().d.get("signerName"), "")

    def test_a_type_no_longer_known_is_ignored(self):
        nd30_prefs.SessionFields.remember({"type": "khong-co", "fields": {"agency": "X"}})
        w = make_wizard()
        self.assertNotEqual(w.picker.current, "khong-co")
        self.assertEqual(w.d.get("agency"), "")


class RowsFollowTheType(Base):
    def shown(self, w, name):
        return w.d.model.getByName(name).EnableVisible and w.d.model.getByName("l_" + name).EnableVisible

    def test_every_type_shows_kinh_gui_only_when_it_addresses_someone(self):
        w = make_wizard()
        for kind in w.data["documentTypes"]:
            if kind.get("module") == "sheets":
                continue
            choose(w, kind["id"])
            self.assertEqual(self.shown(w, "kinhGui"), bool(kind.get("kinhGui")), kind["id"])
            self.assertEqual(self.shown(w, "authority"), nd30_layout.has_authority(kind), kind["id"])
            self.assertFalse(self.shown(w, "kinhGui") and self.shown(w, "authority"), kind["id"])

    def test_decision_has_authority_and_no_kinh_gui(self):
        w = make_wizard()
        choose(w, "quyet-dinh")
        self.assertTrue(self.shown(w, "authority"))
        self.assertFalse(self.shown(w, "kinhGui"))
        w.d.set_text("kinhGui", "typed before the type changed\x01")  # hidden: neither read nor validated
        w.d.set_text("authority", "Chủ tịch Ủy ban nhân dân tỉnh")
        self.assertTrue(w.refresh())
        fields = w.read()[1]
        self.assertNotIn("kinhGui", fields)
        self.assertIn("CHỦ TỊCH ỦY BAN NHÂN DÂN TỈNH", w.d.get("preview"))
        self.assertNotIn("[THẨM QUYỀN BAN HÀNH]", w.d.get("preview"))
        choose(w, "cong-van")
        self.assertTrue(self.shown(w, "kinhGui"))
        self.assertNotIn("authority", w.read()[1])
        self.assertIn("typed before", w.d.get("kinhGui"))  # kept for a switch back

    def test_layout_puts_the_authority_in_capitals_in_place_of_the_placeholder(self):
        def authority_lines(fields):
            layout = nd30_layout.build_layout("quyet-dinh", fields)
            return [p for p in layout["blocks"] if p["type"] == "paragraph" and p.get("role") == "Authority"]
        placeholder = authority_lines({})
        self.assertEqual([p["runs"][0]["text"] for p in placeholder], ["[THẨM QUYỀN BAN HÀNH]"])
        typed = authority_lines({"authority": "Bộ trưởng Bộ Nội vụ"})
        self.assertEqual([p["runs"][0]["text"] for p in typed], ["BỘ TRƯỞNG BỘ NỘI VỤ"])
        self.assertTrue(typed[0]["runs"][0]["bold"])
        body = "GIÁM ĐỐC SỞ\nCăn cứ Luật;\nĐiều 1. Nội dung"  # an authority typed in the body gives way to the field
        lines = [p["runs"][0]["text"] for p in authority_lines({"authority": "Bộ trưởng", "body": body})]
        self.assertEqual(lines, ["BỘ TRƯỞNG"])
        no_line = authority_lines({"authority": "Bộ trưởng", "body": "Căn cứ Luật;\nĐiều 1. Nội dung"})
        self.assertEqual([p["runs"][0]["text"] for p in no_line], ["BỘ TRƯỞNG"])

    def test_types_without_an_authority_ignore_the_field(self):
        before = nd30_layout.layout_to_text(nd30_layout.build_layout("cong-van", {}))
        after = nd30_layout.layout_to_text(nd30_layout.build_layout("cong-van", {"authority": "Bộ trưởng"}))
        self.assertEqual(before, after)
        self.assertIn("authority", nd30.FIELD_KEYS)


if __name__ == "__main__":
    unittest.main()
