# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The weekday and month names that tests/runtime/check-mail-merge-date-names.py expects are the names the mail merge's
date pictures give for the sample dates, and the names Word takes from the vi-VN culture data."""
import datetime
import importlib.util
import os
import sys
import unittest

from _paths import ROOT
from hst_office import mail_merge_word_pictures as pictures

RUNTIME = os.path.join(ROOT, "tests", "runtime")
# Literal vi-VN names (Windows culture data: DayNames, AbbreviatedDayNames, MonthNames, AbbreviatedMonthNames),
# indexed by Python's weekday() (Monday 0) and by the month number.
DAY_NAMES = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
DAY_SHORT = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
MONTH_NAMES = ["Tháng Giêng", "Tháng Hai", "Tháng Ba", "Tháng Tư", "Tháng Năm", "Tháng Sáu", "Tháng Bảy",
               "Tháng Tám", "Tháng Chín", "Tháng Mười", "Tháng Mười Một", "Tháng Mười Hai"]
MONTH_SHORT = ["Thg%d" % month for month in range(1, 13)]


def load_check_module():
    if RUNTIME not in sys.path:
        sys.path.insert(0, RUNTIME)  # the check imports the sample modules of the runtime folder
    spec = importlib.util.spec_from_file_location("check_mail_merge_date_names",
                                                  os.path.join(RUNTIME, "check-mail-merge-date-names.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DateNamesExpectation(unittest.TestCase):
    def setUp(self):
        self.check = load_check_module()

    def test_sample_dates_fall_on_the_days_the_expectation_names(self):
        self.assertEqual([d.isoformat() for d in self.check.DATES], ["1985-03-07", "1990-12-25", "2001-01-01"])
        self.assertEqual([DAY_NAMES[d.weekday()] for d in self.check.DATES], ["Thứ Năm", "Thứ Ba", "Thứ Hai"])

    def test_expected_lines_are_what_the_date_pictures_produce(self):
        for date, line in zip(self.check.DATES, self.check.EXPECTED):
            moment = datetime.datetime(date.year, date.month, date.day, 8, 30)
            produced = "Thứ: %s | %s | %s | %s" % (pictures.format_date(moment, "dddd"),
                                                  pictures.format_date(moment, "ddd"),
                                                  pictures.format_date(moment, "MMMM"),
                                                  pictures.format_date(moment, "MMM"))
            self.assertEqual(line, produced)

    def test_the_date_pictures_give_the_vi_vn_names_of_every_weekday_and_month(self):
        # Independent of the expectation above: every weekday and month, not only the sample dates.
        for index in range(7):
            moment = datetime.datetime(2026, 12, 7 + index)  # 7 Dec 2026 is a Monday
            self.assertEqual(pictures.format_date(moment, "dddd"), DAY_NAMES[index])
            self.assertEqual(pictures.format_date(moment, "ddd"), DAY_SHORT[index])
        for month in range(1, 13):
            moment = datetime.datetime(2026, month, 15)
            self.assertEqual(pictures.format_date(moment, "MMMM"), MONTH_NAMES[month - 1])
            self.assertEqual(pictures.format_date(moment, "MMM"), MONTH_SHORT[month - 1])


if __name__ == "__main__":
    unittest.main()
