# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The checks of the hang diagnostics preview (tests/runtime/check-hang-diagnostics.py) accept a preview that shows the
facts of a frozen main thread, and reject a path or a missing fact. The preview is JSON text, so a line break is the two
characters backslash-n; that is not a drive letter."""
import importlib.util
import os
import unittest

from _paths import ROOT

MODULE = os.path.join(ROOT, "tests", "runtime", "check-hang-diagnostics.py")


def load_driver():
    spec = importlib.util.spec_from_file_location("check_hang_diagnostics", MODULE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def preview(kind_fact, extra=""):
    lines = ["Main thread not answering for 15 s (capture 1)", "Wait chain of the main thread (3 nodes):",
             kind_fact, "Native stack of the main thread (top first):", "Python on the main thread (innermost first):",
             "Recent document operations: none since the start", "Main thread not answering for 60 s (capture 2)",
             "schema_errors=[]"]
    return "\\n".join(lines) + "\\n" + extra  # escaped line breaks, as in the JSON text of the report


class PreviewProblems(unittest.TestCase):
    def setUp(self):
        self.driver = load_driver()

    def test_a_complete_preview_passes_for_both_kinds(self):
        self.assertEqual(self.driver.preview_problems(preview("SendMessage to a window of another thread"),
                                                      "sendmessage"), [])
        self.assertEqual(self.driver.preview_problems(preview("critical section (owned)"), "section"), [])

    def test_a_colon_before_an_escaped_line_break_is_not_a_drive_path(self):
        text = preview("critical section (owned)", "Last HST log entries before the capture:\\n  line")
        self.assertEqual(self.driver.preview_problems(text, "section"), [])

    def test_a_real_drive_path_is_rejected(self):
        text = preview("critical section (owned)", "Document: C:\\Users\\someone\\report.docx")
        self.assertIn("path-like text in the preview", self.driver.preview_problems(text, "section"))

    def test_a_missing_fact_or_the_wrong_kind_is_reported(self):
        problems = self.driver.preview_problems(preview("critical section (owned)"), "sendmessage")
        self.assertIn("SendMessage to a window of another thread", problems)
        self.assertNotIn("schema_errors=[]", problems)

    def test_a_preview_over_the_report_budget_is_reported(self):
        text = preview("critical section (owned)", "x" * (16 * 1024))
        self.assertIn("preview larger than the 16 KiB report budget",
                      self.driver.preview_problems(text, "section"))


if __name__ == "__main__":
    unittest.main()
