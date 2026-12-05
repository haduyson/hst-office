#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Command parity of the v3 ribbons with 1.0.2: hst-ribbon-v3-ui.patch may move commands, never drop one.

Usage: scripts/patches/check-ribbon-v3-parity.py --tree DIR      (a tree with the whole series applied)

The four notebookbar.ui files of DIR are compared with themselves before hst-ribbon-v3-ui.patch (the patch reversed in
a temporary copy): every command item (action-name) and every menu item must still be there, and the only added
commands are ADDED, the owner's additions to the locked design. Later patches that change the design
(LATER_PATCHES, data/ribbon/ribbon-v3-later.json) are reversed first, so the comparison is that of
hst-ribbon-v3-ui.patch alone; they may move commands too, never drop one. Exit 1 on any difference.
"""
import argparse
import collections
import os
import shutil
import subprocess
import sys
import tempfile

from lxml import etree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ribbon_v3_ui as v3  # noqa: E402

PATCH = os.path.join(HERE, "..", "..", "patches", "libreoffice", "hst-ribbon-v3-ui.patch")
# the owner's additions: the chemical formula button (Home > Font) and the formula buttons beside the insert-formula
# button (Insert > Symbols), all commands of the HST extension
FORMULAS = {"org.hst.office.vi:ConvertFormulas": 1, "org.hst.office.vi:FormulaTemplates": 1}
# Writer only: the TeX toggle beside the formula buttons (Insert > Symbols), a command of the HST extension
WRITER_TEX = {"org.hst.office.vi:TexToggle": 1}
# the 1.0.3 features attached to the ribbon: the "Trợ lý AI" group of Phần mở rộng (Sheets adds the formula pair), and
# Sheets' Flash Fill (Dữ liệu > Công cụ dữ liệu) and table options (contextual Thiết kế bảng)
AI = {"org.hst.office.ai:Writing": 1, "org.hst.office.ai:Help": 1, "org.hst.office.ai:Options": 1}
SHEETS_FEATURES = {"org.hst.office.ai:FormulaWrite": 1, "org.hst.office.ai:FormulaExplain": 1, ".uno:FlashFill": 1,
                   ".uno:HstTableAutoExpand": 1, ".uno:HstTableCalculatedColumns": 1, ".uno:HstTableUndoAutoExpand": 1}
# the read-only mode switch (lit while read only) first in the View tab's view group of Writer, Sheets and Slides
VIEW_READ_ONLY = {".uno:ReadOnlyDoc": 1}
ADDED = {"writer": {"org.hst.office.vi:ChemFormula": 1, **FORMULAS, **AI, **WRITER_TEX, **VIEW_READ_ONLY},
         "sheets": {**FORMULAS, **AI, **SHEETS_FEATURES, **VIEW_READ_ONLY},
         "slides": {"org.hst.office.vi:ChemFormula": 1, **FORMULAS, **AI, **VIEW_READ_ONLY},
         "draw": {"org.hst.office.vi:ChemFormula": 1, **FORMULAS, **AI}}
MENU_ITEMS = ("GtkMenuItem", "GtkCheckMenuItem", "GtkRadioMenuItem")
# later patches of the series that change the design of the ribbons' .ui files, newest last
LATER_PATCHES = ("hst-sheets-developer-views.patch", "hst-autocorrect-ribbon-switch.patch",
                 "hst-draw-new-page-label.patch", "hst-sheets-page-number-toggle.patch",
                 "hst-sheets-page-numbers-ribbon-placement.patch")


def ui_sections(patch, names):
    """The file sections of a patch that change one of names (paths without a/ b/), as one patch text."""
    with open(patch, encoding="utf-8") as handle:
        text = handle.read()
    sections, keep, current = [], False, []
    for line in text.splitlines(keepends=True):
        if line.startswith("--- "):
            if keep:
                sections.append("".join(current))
            current, keep = [line], False
        elif line.startswith("+++ ") and current:
            current.append(line)
            keep = line[4:].split("\t")[0].strip().removeprefix("b/") in names
        elif current:
            current.append(line)
    if keep:
        sections.append("".join(current))
    return "".join(sections)


def reverse(text, directory):
    """Reverses a patch text in directory: the patch tool's output, empty when it reversed cleanly."""
    done = subprocess.run(["patch", "-R", "-p1", "-s", "--fuzz=0", "-d", directory], input=text,
                          capture_output=True, text=True)
    if not done.returncode:
        return ""
    return done.stdout.strip() or done.stderr.strip() or f"patch exited {done.returncode}"


def inventory(path):
    """(command items by action-name, menu item count) of a .ui file."""
    root = ET.parse(path).getroot()
    commands, menus = collections.Counter(), 0
    for obj in root.iter("object"):
        for prop in obj.findall("property"):
            if prop.get("name") == "action-name" and prop.text:
                commands[prop.text] += 1
        menus += obj.get("class") in MENU_ITEMS
    return commands, menus


def replaced(app):
    """The commands that data/ribbon/ribbon-v3-later.json's items_replace takes off app's ribbon on purpose."""
    import collections
    import json
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "ribbon",
                           "ribbon-v3-later.json"), encoding="utf-8") as handle:
        change = json.load(handle).get("apps", {}).get(app, {})
    return collections.Counter(".uno:" + old for groups in change.get("items_replace", {}).values()
                               for items in groups.values() for old in items)


def check(tree, patch=PATCH, later=LATER_PATCHES):
    """[(app, message)] differences, and {app: (commands before, after)}."""
    problems, counts = [], {}
    names = set(v3.UI_FILES.values())
    with tempfile.TemporaryDirectory() as after, tempfile.TemporaryDirectory() as before:
        for rel in names:
            for root in (after, before):
                os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
                shutil.copy(os.path.join(tree, rel), os.path.join(root, rel))
        # the tree as hst-ribbon-v3-ui.patch left it: the later design changes reversed, newest first
        for name in reversed(later):
            text = ui_sections(os.path.join(os.path.dirname(patch), name), names)
            for root in (after, before):
                failed = reverse(text, root) if text else ""
                if failed:
                    return [("-", f"{name} does not reverse on the tree: {failed}")], {}
        with open(patch, encoding="utf-8") as handle:
            failed = reverse(handle.read(), before)
        if failed:
            return [("-", f"{os.path.basename(patch)} does not reverse on the tree: {failed}")], {}
        for app, rel in v3.UI_FILES.items():
            old, old_menus = inventory(os.path.join(before, rel))
            new, new_menus = inventory(os.path.join(after, rel))
            final, _ = inventory(os.path.join(tree, rel))
            lost = new - final - replaced(app)
            if lost:
                problems.append((app, f"commands lost by the later design changes: {dict(lost)}"))
            lost, gained = old - new, new - old
            if lost:
                problems.append((app, f"commands lost: {dict(lost)}"))
            if dict(gained) != ADDED[app]:
                problems.append((app, f"commands added {dict(gained)}, expected {ADDED[app]}"))
            if old_menus != new_menus:
                problems.append((app, f"menu items {old_menus} -> {new_menus}"))
            counts[app] = (sum(old.values()), sum(new.values()), old_menus, new_menus)
    return problems, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tree", required=True)
    args = parser.parse_args()
    problems, counts = check(args.tree)
    for app, (old, new, old_menus, new_menus) in counts.items():
        print(f"{app}: command items {old} -> {new}, menu items {old_menus} -> {new_menus}")
    for app, text in problems:
        print(f"{app}: {text}")
    print(f"ribbon v3 parity: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
