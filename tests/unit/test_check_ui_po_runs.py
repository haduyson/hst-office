# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""check-ui-po-runs.py judges an added UI.po entry by its neighbour: a known comment hash, the source marker or the
neighbour's "#: <file>.xcu" reference line (HST hashes repeat across files, so they are not trusted)."""
import importlib.util
import json
import os
import tempfile
import unittest

from _paths import ROOT

_spec = importlib.util.spec_from_file_location("check_ui_po_runs", os.path.join(ROOT, "scripts", "l10n", "check-ui-po-runs.py"))
runs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runs)

ENTRY = ['+#. hstNEW', '+#: GenericCommands.xcu', '+msgctxt ""', '+"GenericCommands.xcu\\n"',
         '+"..GenericCommands.UserInterface.Commands..uno:HstNew\\n"', '+"Label\\n"', '+"value.text"',
         '+msgid "New"', '+msgstr "Mới"', '+']


def patch(after_reference):
    lines = ["--- a/" + runs.UI_PO, "+++ b/" + runs.UI_PO, "@@ -10,3 +10,13 @@", ' msgstr "x"', " "] + ENTRY
    lines += [" #. hstOTHER", " #: " + after_reference, ' msgctxt ""']
    return "\n".join(lines) + "\n"


class Neighbour(unittest.TestCase):
    def replay(self, text):
        with tempfile.TemporaryDirectory() as work:
            with open(os.path.join(work, "series"), "w", encoding="utf-8") as handle:
                handle.write("p.patch\n")
            with open(os.path.join(work, "p.patch"), "w", encoding="utf-8") as handle:
                handle.write(text)
            return runs.replay({}, work)

    def test_an_entry_beside_its_own_files_reference_line_passes(self):
        self.assertEqual(self.replay(patch("GenericCommands.xcu")), [])

    def test_an_entry_beside_another_files_reference_line_fails(self):
        problems = self.replay(patch("CalcCommands.xcu"))
        self.assertEqual(len(problems), 1)
        self.assertIn("beside CalcCommands.xcu", problems[0])

    def test_an_entry_moved_to_an_earlier_line_by_one_patch_is_still_judged(self):
        removal = ["@@ -90,12 +100,2 @@", ' msgstr "y"', " "] + ["-" + line[1:] for line in ENTRY[:-1]]
        moved = patch("CalcCommands.xcu") + "\n".join(removal) + "\n"
        problems = self.replay(moved)
        self.assertEqual(len(problems), 1)
        self.assertIn("beside CalcCommands.xcu", problems[0])


class AutoListWhileTyping(unittest.TestCase):
    """The vi label and tooltip of .uno:HstAutoListWhileTyping must end up inside the WriterCommands run that cfgex
    reads (beside .uno:OnlineAutoFormat), not after the last run of the file."""

    def test_both_entries_sit_in_the_writer_commands_run(self):
        with open(runs.BASELINE, encoding="utf-8") as handle:
            baseline = json.load(handle)
        placed = runs.placements(baseline, os.path.join(ROOT, "patches", "libreoffice"))
        command = '"..WriterCommands.UserInterface.Commands..uno:HstAutoListWhileTyping\\n"'
        entries = {key: value for key, value in placed.items() if key == command}
        self.assertEqual(entries, {command: ("hst-autocorrect-po-entries-fix.patch", "WriterCommands.xcu",
                                             "WriterCommands.xcu")})

    def test_the_fix_moves_both_entries_beside_online_auto_format(self):
        path = os.path.join(ROOT, "patches", "libreoffice", "hst-autocorrect-po-entries-fix.patch")
        hunks = runs.patch_hunks(path)
        self.assertEqual(len(hunks), 2)
        (context, removed, added), (_tail, gone, kept) = hunks
        self.assertEqual(removed, [])
        self.assertEqual(kept, [])
        self.assertIn('msgstr "Tr~ong khi gõ"', context)
        self.assertEqual(added, gone[1:] + [""])
        self.assertIn('msgstr "Danh sách tự ~động"', added)
        self.assertIn('msgstr "Tự tạo danh sách dấu đầu dòng và danh sách đánh số khi nhập"', added)


if __name__ == "__main__":
    unittest.main()
