# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The glossary that translators must follow (data/l10n/vi-glossary.json) names rows "hàng" and columns "cột".

"dòng" is a line of text; a glossary entry that calls inserting rows or columns "Chèn dòng" would spread that
mistake to every new translation."""
import json
import os
import unittest

from _paths import ROOT


class ViGlossaryTableTerms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "data", "l10n", "vi-glossary.json"), encoding="utf-8") as handle:
            cls.glossary = json.load(handle)

    def test_insert_rows_and_columns(self):
        terms = self.glossary["terms"]
        for english, vietnamese in (("Insert Row", "Chèn hàng"), ("Insert Rows", "Chèn hàng"),
                                    ("Insert Column", "Chèn cột"), ("Insert Columns", "Chèn cột")):
            with self.subTest(english=english):
                self.assertEqual(terms[english], vietnamese)

    def test_no_insert_entry_names_rows_or_columns_a_line(self):
        for section in ("terms", "corrections"):
            for english, vietnamese in self.glossary[section].items():
                if english.startswith("Insert Row") or english.startswith("Insert Column"):
                    if "Break" not in english:
                        with self.subTest(section=section, english=english):
                            self.assertNotIn("dòng", vietnamese.lower())


if __name__ == "__main__":
    unittest.main()
