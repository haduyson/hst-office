# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The crash handler never waits forever on the configuration (hst-crash-handler-bounded-flush.patch).

Owner report (Windows 1.0.1): a crash while a Writer document closed left the emergency save dialog with an empty
list on screen, and only the Task Manager ended the office. A dump showed Desktop::Exception -> FlushConfiguration
joining configmgr's writer thread, which waited for the configuration lock held by the faulted main thread. Checks
the lines the series leaves in each file (no LibreOffice tree needed); tests/runtime/check-close-crash-handler-windows.py
checks the built office.
"""
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATCHES = ROOT / "patches" / "libreoffice"
PATCH = "hst-crash-handler-bounded-flush.patch"


def series():
    return [line.strip() for line in (PATCHES / "series").read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]


def hunks(path):
    """(added, removed) lines of `path` in the new patch."""
    added, removed, current = [], [], None
    for line in (PATCHES / PATCH).read_text(encoding="utf-8").splitlines():
        if line.startswith("+++ "):
            current = line[4:].split("\t")[0].removeprefix("b/")
        elif line.startswith("--- ") or line.startswith("@@"):
            continue
        elif current == path and line.startswith("+"):
            added.append(line[1:])
        elif current == path and line.startswith("-"):
            removed.append(line[1:])
    return added, removed


def code(lines):
    return "\n".join(re.sub(r"//.*$", "", line) for line in lines)


def file_hunks(name, path):
    """The hunk lines of `path` in patch `name`, each with its marker (" ", "+" or "-")."""
    lines, current = [], None
    for line in (PATCHES / name).read_text(encoding="utf-8").splitlines():
        if line.startswith("+++ "):
            current = line[4:].split("\t")[0].removeprefix("b/")
        elif line.startswith("--- ") or line.startswith("@@"):
            continue
        elif current == path and line[:1] in (" ", "+", "-"):
            lines.append(line)
    return lines


def later_edits_at(patch, path):
    """[(later patch, marker, line)]: lines `patch` adds to `path` that a later patch of the series takes out ("-")
    or changes the file right next to (" ", a context line of its hunk, at most three lines from its change).

    Many patches change a shared file such as app.cxx; what matters is that the code this patch wrote is still
    there as written once the whole series is applied. Lines compare whole, with their indentation; lines of three
    characters or fewer (blank, braces) say nothing about whose code they are."""
    mine = {line[1:].rstrip() for line in file_hunks(patch, path) if line.startswith("+")}
    mine = {line for line in mine if len(line.strip()) > 3}
    names = series()
    found = []
    for name in names[names.index(patch) + 1:]:
        for line in file_hunks(name, path):
            if line[:1] in (" ", "-") and line[1:].rstrip() in mine:
                found.append((name, line[:1], line[1:].rstrip()))
    return found


class Series(unittest.TestCase):
    def test_later_patches_keep_its_code(self):
        names = series()
        self.assertEqual(names.count(PATCH), 1)
        # app.cxx: later start-up patches (light appearance in Desktop::Main, bootstrap errors in Desktop::Init)
        # change it elsewhere; none may take out or edit next to a line of the bounded flush. The watchdog builds on
        # this Desktop::Exception, so its hunks show these lines as context; it still may not take one out
        # (test_crash_recovery_ui_watchdog.py).
        builds_on = ("hst-crash-recovery-ui-watchdog.patch",)
        edits = [edit for edit in later_edits_at(PATCH, "desktop/source/app/app.cxx")
                 if not (edit[0] in builds_on and edit[1] == " ")]
        self.assertEqual(edits, [])
        # The emergency save list and the Windows signal handler are left to this patch alone.
        for name in names[names.index(PATCH) + 1:]:
            text = (PATCHES / name).read_text(encoding="utf-8")
            for path in ("framework/source/services/hstrecoverylist.cxx", "sal/osl/w32/signal.cxx"):
                self.assertNotIn("+++ b/" + path, text, "%s changes %s again" % (name, path))


class DesktopException(unittest.TestCase):
    def setUp(self):
        self.added, self.removed = hunks("desktop/source/app/app.cxx")
        self.body = code(self.added)

    def test_no_recovery_ui_after_quit(self):
        self.assertIn("( !Application::IsQuit()                   )", self.body)

    def test_flush_is_bounded(self):
        self.assertIn("    FlushConfiguration();", self.removed)
        self.assertIn("lcl_flushConfigurationWithin(std::chrono::seconds(5));", self.body)
        self.assertRegex(self.body, r"aDone\.wait_for\(aGuard, aLimit,")
        self.assertIn(").detach();", self.body)
        self.assertIn("->flush();", self.body)


class EmergencySaveFlush(unittest.TestCase):
    def test_hst_recovery_flush_is_bounded_and_skipped_once_stuck(self):
        added, removed = hunks("framework/source/services/hstrecoverylist.cxx")
        body = code(added)
        self.assertIn("static std::atomic<bool> s_bStuck(false);", body)
        self.assertIn("if (s_bStuck)", body)
        self.assertIn("std::chrono::seconds(5)", body)
        self.assertIn("s_bStuck = true;", body)
        self.assertIn(").detach();", body)
        self.assertIn("        uno::Reference<util::XFlushable>(configuration::theDefaultProvider::get(xContext),",
                      removed)


class WindowsSignalHandler(unittest.TestCase):
    def test_kill_path_terminates_without_exit_teardown(self):
        added, removed = hunks("sal/osl/w32/signal.cxx")
        self.assertIn("            exit(255);", removed)
        body = code(added)
        self.assertIn("TerminateProcess(GetCurrentProcess(), 255);", body)
        self.assertNotRegex(body, r"(?<![_\w])exit\(255\)")


class RecoveryDialogTitles(unittest.TestCase):
    def test_titles_show_the_product_name_only(self):
        rows = [json.loads(line) for line in (ROOT / "l10n" / "vi-overrides.jsonl").read_text(encoding="utf-8")
                .splitlines() if line.strip()]
        wanted = {"docrecoverysavedialog|DocRecoverySaveDialog", "docrecoveryrecoverdialog|DocRecoveryRecoverDialog",
                  "docrecoverybrokendialog|DocRecoveryBrokenDialog"}
        titles = {row["msgctxt"]: row["msgstr"] for row in rows if row.get("msgctxt") in wanted}
        self.assertEqual(set(titles), wanted)
        for context, text in titles.items():
            self.assertEqual(text, "Khôi phục tài liệu %PRODUCTNAME", context)


if __name__ == "__main__":
    unittest.main()
