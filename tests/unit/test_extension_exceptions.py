# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""scripts/extension_exceptions.py: each package exception covers exactly its case; the neighbouring ones still fail.

- OOXML namespace URIs in ElementTree's Clark notation are no remote resource; any other URL still is.
- ctypes is allowed in the four reviewed files only; subprocess/socket/urllib there, or ctypes elsewhere, still fail.
- the nine files over 199 lines may not grow past their frozen length; any other file keeps the 199-line limit."""
import io
import os
import sys
import unittest
import zipfile

import _paths

sys.path.insert(0, os.path.join(_paths.ROOT, "scripts"))
import extension_content as content  # noqa: E402
import extension_exceptions as exceptions  # noqa: E402

HEADER = "# SPDX-License-Identifier: LicenseRef-HST-Proprietary\n# Copyright (C) 2026 HASON TECH\n"
SOURCE = os.path.join(_paths.ROOT, "extensions", "hst-vietnamese-tools")


def errors_for(name, text):
    """check_content's errors about package file `name` holding `text` (other files' errors are not asked)."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(name, text.encode("utf-8"))
    errors = []
    with zipfile.ZipFile(buffer) as archive:
        content.check_content(archive, {name}, errors)
    return [error for error in errors if name in error]


class XmlNamespaces(unittest.TestCase):
    NAME = "python/hst_office/mail_merge_word_source.py"

    def test_clark_namespaces_are_no_remote_resource(self):
        text = HEADER + 'W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"\n' \
                        'ID = "{https://schemas.openxmlformats.org/officeDocument/2006/relationships}id"\n'
        self.assertEqual(errors_for(self.NAME, text), [])

    def test_other_urls_still_fail(self):
        for url in ('"http://schemas.openxmlformats.org/wordprocessingml/2006/main"',  # not an XML name: fetchable
                    '"{https://evil.example/ns}"',  # another host in braces
                    '"{http://schemas.openxmlformats.org.evil.example/ns}"',  # look-alike host
                    '"{http://schemas.openxmlformats.org/a}" + "https://evil.example/x"'):
            with self.subTest(url=url):
                found = errors_for(self.NAME, HEADER + "X = %s\n" % url)
                self.assertTrue(any(e.startswith("remote resource") for e in found), found)


class ImportAllowList(unittest.TestCase):
    def test_reviewed_files_may_import_ctypes(self):
        for name, module in exceptions.IMPORT_ALLOW:
            with self.subTest(name=name):
                text = HEADER + "import %s\nfrom %s import wintypes\n\ndef f():\n    import %s\n" % ((module,) * 3)
                self.assertEqual(errors_for(name, text), [])

    def test_other_modules_in_reviewed_files_still_fail(self):
        for name, _module in exceptions.IMPORT_ALLOW:
            for line in ("import subprocess", "import socket", "import urllib.request", "from http import client"):
                with self.subTest(name=name, line=line):
                    found = errors_for(name, HEADER + "import ctypes\n" + line + "\n")
                    self.assertIn("network/process module imported in %s" % name, found)

    def test_ctypes_in_another_file_still_fails(self):
        for name in ("python/hst_office/x.py", "python/hst_office/hang_capture.py", "python/hst_office/automation.py"):
            with self.subTest(name=name):
                self.assertIn("network/process module imported in %s" % name, errors_for(name, HEADER + "import ctypes\n"))

    def test_reviewed_files_exist_and_import_nothing_else(self):
        for name, module in exceptions.IMPORT_ALLOW:
            with self.subTest(name=name):
                with open(os.path.join(SOURCE, name), encoding="utf-8") as handle:
                    text = handle.read()
                self.assertEqual({m.group(1) for m in content.NETWORK_IMPORT.finditer(text)}, {module})


class LineCeilings(unittest.TestCase):
    def test_a_frozen_file_may_reach_but_not_pass_its_ceiling(self):
        for name, ceiling in exceptions.LINE_CEILINGS.items():
            with self.subTest(name=name):
                at = HEADER + "#\n" * (ceiling - 3)  # newline count + 1 == ceiling
                self.assertEqual(errors_for(name, at), [])
                self.assertEqual(errors_for(name, at + "#\n"), ["%s exceeds %d lines" % (name, ceiling)])

    def test_other_files_keep_the_limit(self):
        name = "python/hst_office/dialogs_extra.py"
        self.assertEqual(errors_for(name, HEADER + "#\n" * (content.MAX_LINES - 3)), [])
        self.assertEqual(errors_for(name, HEADER + "#\n" * (content.MAX_LINES - 2)),
                         ["%s exceeds %d lines" % (name, content.MAX_LINES)])

    def test_ceilings_match_the_sources_still_to_split(self):
        for name, ceiling in exceptions.LINE_CEILINGS.items():
            with self.subTest(name=name):
                with open(os.path.join(SOURCE, name), encoding="utf-8") as handle:
                    lines = handle.read().count("\n") + 1
                self.assertGreater(lines, content.MAX_LINES, "%s fits the limit now: drop its ceiling" % name)
                self.assertLessEqual(lines, ceiling, name)


if __name__ == "__main__":
    unittest.main()
