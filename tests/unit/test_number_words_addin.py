# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""USD(): every argument form of the two Vietnamese Excel add-ins, and the outputs their public tutorials and authors
show (sources in the comments). VND reads like DOCTIEN whatever its arguments: test_vnd_reads_like_doctien.py."""
import unittest

import _paths  # noqa: F401

from hst_office import number_words as nw
from hst_office.number_words_addin import usd

TRUE, FALSE = 1.0, 0.0  # Calc passes booleans to add-in functions as numbers


class Usd(unittest.TestCase):
    def test_workbook_layout(self):
        self.assertEqual(usd(125000.0), "One hundred and twenty-five thousand")
        self.assertEqual(usd(125000.0, TRUE), "One hundred and twenty-five thousand dollars")
        self.assertEqual(usd(123.45, TRUE), "One hundred and twenty-three dollars and forty-five cents")
        self.assertEqual(usd(1.0, TRUE), "One dollar")
        self.assertEqual(usd(-2.5), "Minus two point five")

    def test_xll_layout(self):
        self.assertEqual(usd(11000.0, "VND"), "Eleven thousand VND")                 # author: =USD(11000,"VND")
        self.assertEqual(usd(235000.0, "dollars", "cents"), "Two hundred and thirty-five thousand dollars")
        self.assertEqual(usd(12.5, "dollar", "dime", 10.0), "Twelve dollars and five dime")  # units it does not know stay as typed
        self.assertEqual(usd(2500300.25, "dollar", "cent", None, TRUE),
                         "Two million, five hundred thousand, three hundred dollars and twenty-five cents")


if __name__ == "__main__":
    unittest.main()
