# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The "Đường kẻ dưới tên cơ quan" row of the ND30 wizard: a list of lengths (nd30_rule_length.CHOICES), an edit for a
typed length and its unit (mm or cm), both enabled only for "Tự nhập độ dài". Off for profiles without an agency rule
(the Party forms)."""
from . import nd30_rule_length as rules

NAMES = ("agencyRule", "agencyRuleMm", "agencyRuleUnit")
UNIT_W = 33  # the unit list: "mm" / "cm" and its drop-down button
EDIT_W = 40


class AgencyRuleRow:
    def __init__(self, d, strings, value, x_label, w_label, x_field, w_field, y):
        self.d, self.s = d, strings
        choice, mm = rules.parse(value)
        d.label("l_agencyRule", strings["agencyRule"], x_label, y + 2, w_label, 10)
        d.listbox("agencyRule", x_field, y, w_field - UNIT_W - EDIT_W - 8, strings["agencyRuleChoices"],
                  rules.CHOICES.index(choice), help_text=strings["agencyRuleHelp"])
        d.edit("agencyRuleMm", x_field + w_field - UNIT_W - EDIT_W - 3, y, EDIT_W, text="" if mm is None else "%g" % mm,
               help_text=strings["agencyRuleMm"])
        d.listbox("agencyRuleUnit", x_field + w_field - UNIT_W, y, UNIT_W, rules.UNITS, 0,
                  help_text=strings["agencyRuleUnit"])  # a remembered length is kept in mm
        self.sync(True)

    def choice(self):
        index = self.d.get("agencyRule")
        return rules.CHOICES[index] if 0 <= index < len(rules.CHOICES) else rules.DEFAULT

    def unit(self):
        index = self.d.get("agencyRuleUnit")
        return rules.UNITS[index] if 0 <= index < len(rules.UNITS) else rules.UNITS[0]

    def value(self):
        """The field/remembered form ("2/5", "parent", "mm:30" ...), or None while the typed length is not valid."""
        choice = self.choice()
        return rules.encode(choice, rules.parse_length(self.d.get("agencyRuleMm"), self.unit()) if choice == "mm" else None)

    def error(self):
        """What to fix in the row; nothing while it is off (a Party form has no agency rule)."""
        enabled = self.d.model.getByName("agencyRule").Enabled
        return self.s["agencyRuleMmError"] if enabled and self.value() is None else None

    def sync(self, has_rule):
        """Enable the row for profiles with an agency rule; the length and its unit only for a typed length."""
        model = self.d.model
        for name in ("l_agencyRule", "agencyRule"):
            model.getByName(name).Enabled = has_rule
        typed = has_rule and self.choice() == "mm"
        for name in ("agencyRuleMm", "agencyRuleUnit"):
            model.getByName(name).Enabled = typed
