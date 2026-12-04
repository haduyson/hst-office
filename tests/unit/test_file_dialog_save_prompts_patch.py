# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The Windows Save As dialog asks to replace a file and refuses a read-only file in the office's UI language
(hst-file-dialog-save-prompts-vi.patch).

Offline checks of the patch text: OnOverwrite, which Windows calls before its own replace question and before its
read-only check, asks instead with the same outcome (No and the read-only refusal keep the dialog open), the dialog's
options are unchanged, and every new string has its Vietnamese text. The dialog itself is checked on Windows."""
import os
import re
import unittest

from _paths import ROOT
from patch_sections import added, after, sections

PATCH = "hst-file-dialog-save-prompts-vi.patch"
HANDLER = "fpicker/source/win32/VistaFilePickerEventHandler.cxx"
IMPL = "fpicker/source/win32/VistaFilePickerImpl.cxx"
PO = "translations/source/vi/fpicker/messages.po"


def po_strings(text):
    """{msgctxt: (msgid, msgstr)} of a .po text, multi-line entries joined."""
    entries = {}
    pattern = r'msgctxt "([^"]*)"\nmsgid ((?:"(?:[^"\\]|\\.)*"\n?)+)msgstr ((?:"(?:[^"\\]|\\.)*"\n?)+)'
    for match in re.finditer(pattern, text + "\n"):
        join = lambda block: "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', block))
        entries[match.group(1)] = (join(match.group(2)), join(match.group(3)))
    return entries


class FileDialogSavePrompts(unittest.TestCase):
    def test_in_series_after_the_file_dialog_texts(self):
        with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
            names = [n.strip() for n in handle if n.strip() and not n.startswith("#")]
        self.assertIn(PATCH, names)
        self.assertGreater(names.index(PATCH), names.index("hst-read-only-toggle.patch"))

    def test_dialog_options_are_unchanged(self):
        # Windows keeps calling OnOverwrite only with FOS_OVERWRITEPROMPT, so the dialog's options stay as they were
        self.assertNotIn(IMPL, sections(PATCH))
        self.assertNotIn("SetOptions", added(PATCH, HANDLER))

    def test_on_overwrite_asks_with_the_same_outcome(self):
        code = added(PATCH, HANDLER)
        self.assertIn("return E_NOTIMPL;", after(PATCH, HANDLER).split("::OnFileOk(")[1][:80])
        body = code.split("VistaFilePickerEventHandler::OnOverwrite(")[1]
        # an item that is not a file is left to Windows
        self.assertIn("*pResponse = FDEOR_DEFAULT;", body)
        self.assertLess(body.index("FDEOR_DEFAULT"), body.index("lcl_hstAskYesNo"))
        # replace question first, then the read-only refusal, as Windows; both keep the dialog open
        ask = body.index("STR_HST_FILEDLG_CONFIRM_SAVE_AS")
        refuse = body.index("FILE_ATTRIBUTE_READONLY")
        self.assertLess(ask, refuse)
        self.assertEqual(body.count("*pResponse = FDEOR_REFUSE;"), 2)
        self.assertEqual(body.count("*pResponse = FDEOR_ACCEPT;"), 1)
        self.assertGreater(body.index("FDEOR_ACCEPT"), refuse)
        self.assertIn('STR_SVT_ALREADYEXISTOVERWRITE).replaceAll("$filename$", aName)', body)
        # No is the default button, and the buttons are renamed in the UI language
        self.assertIn("MB_YESNO | MB_ICONWARNING | MB_DEFBUTTON2", code)
        self.assertIn("SetDlgItemTextW(hBox, IDYES", code)
        self.assertIn("SetDlgItemTextW(hBox, IDNO", code)
        self.assertIn("UnhookWindowsHookEx(g_hHstYesNoHook)", code)

    def test_every_new_string_is_in_vietnamese(self):
        ids = set(re.findall(r"STR_HST_FILEDLG_\w+", added(PATCH, "include/fpicker/strings.hrc")))
        self.assertEqual(ids, {"STR_HST_FILEDLG_CONFIRM_SAVE_AS", "STR_HST_FILEDLG_READ_ONLY",
                               "STR_HST_FILEDLG_YES", "STR_HST_FILEDLG_NO"})
        vi = po_strings(added(PATCH, PO))
        self.assertEqual(set(vi), ids)
        self.assertEqual(vi["STR_HST_FILEDLG_CONFIRM_SAVE_AS"][1], "Xác nhận Lưu thành")  # glossary: Save As
        self.assertEqual(vi["STR_HST_FILEDLG_YES"][1], "~Có")  # glossary: Yes / No
        self.assertEqual(vi["STR_HST_FILEDLG_NO"][1], "~Không")
        msgid, msgstr = vi["STR_HST_FILEDLG_READ_ONLY"]
        self.assertEqual(msgid, r"$filename$\nThis file is set to read-only.\nTry again with a different file name.")
        self.assertTrue(msgstr.startswith(r"$filename$\n"))
        self.assertIn("chỉ đọc", msgstr)
        # the strings the code uses exist
        code = added(PATCH, HANDLER)
        for used in set(re.findall(r"STR_HST_FILEDLG_\w+", code)) - {"STR_HST_FILEDLG_SAVE_AS"}:
            self.assertIn(used, ids)


if __name__ == "__main__":
    unittest.main()
