# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Every HST Sheets user keeps the status bar's view buttons, as Excel's status bar always has Normal, Page Layout and
Page Break Preview left of the zoom slider (hst_office/sheets_statusbar_views.py): a customized status bar without
them gets the shipped item once, left of the zoom slider, and keeps everything else; the macro recorder is on by
default so Ghi macro stands in Nhà phát triển > Mã (StartupDefaults.xcu)."""
from collections import namedtuple
import os
import re
import sys
import types
import unittest
from unittest import mock

import _paths
import uno_stubs  # noqa: F401 - the job module imports unohelper and the task interfaces
from hst_office import sheets_statusbar_views as sv

INSERT_ITEM = sv.insert_item
# the module types the inserted item for the bridge (test_item_typed_for_the_bridge); the fake takes it as it is
sv.insert_item = lambda settings, position, item: settings.insertByIndex(position, item)

Prop = namedtuple("Prop", "Name Value")


def item(command, width=0):
    return (Prop("CommandURL", command), Prop("Style", 1), Prop("Width", width))


SHIPPED = [item(".uno:StatusDocPos"), item(".uno:Size"), item(".uno:PagebreakMode", 70), item(".uno:ZoomSlider", 130),
           item(".uno:Zoom", 35)]


class Container:
    """XIndexContainer of status bar items."""

    def __init__(self, items):
        self.items = list(items)

    def getCount(self):
        return len(self.items)

    def getByIndex(self, index):
        return self.items[index]

    def insertByIndex(self, index, value):
        self.items.insert(index, value)


class Manager:
    def __init__(self, user=None, shipped=SHIPPED):
        self.user, self.shipped, self.stored = (None if user is None else Container(user)), shipped, 0
        self.replaced = None

    def isDefaultSettings(self, url):
        assert url == sv.STATUSBAR
        return self.user is None

    def getSettings(self, url, writable):
        assert writable
        return Container(self.user.items)

    def getDefaultSettings(self, url):
        return Container(self.shipped)

    def replaceSettings(self, url, settings):
        self.replaced = settings.items

    def store(self):
        self.stored += 1


def commands(items):
    return [sv.command_of(i) for i in items]


class SheetsStatusbarViews(unittest.TestCase):
    def test_shipped_status_bar_is_left_alone(self):
        manager = Manager()
        self.assertEqual(sv.migrate(manager), "default")
        self.assertEqual(manager.stored, 0)

    def test_customized_bar_gets_the_buttons_left_of_the_zoom_slider(self):
        manager = Manager([item(".uno:StatusDocPos"), item(".uno:ZoomSlider", 130), item(".uno:Zoom", 35)])
        self.assertEqual(sv.migrate(manager), "added")
        self.assertEqual(commands(manager.replaced),
                         [".uno:StatusDocPos", ".uno:PagebreakMode", ".uno:ZoomSlider", ".uno:Zoom"])
        self.assertEqual(manager.replaced[1], SHIPPED[2])  # the shipped item itself: width, owner draw
        self.assertEqual(manager.stored, 1)

    def test_other_customizations_stay(self):
        # the user dropped Size and moved Zoom before the slider: both choices are kept
        user = [item(".uno:Zoom", 50), item(".uno:StatusDocPos"), item(".uno:ZoomSlider", 200)]
        manager = Manager(user)
        sv.migrate(manager)
        self.assertEqual(commands(manager.replaced),
                         [".uno:Zoom", ".uno:StatusDocPos", ".uno:PagebreakMode", ".uno:ZoomSlider"])
        self.assertEqual(manager.replaced[0], user[0])
        self.assertEqual(manager.replaced[3], user[2])

    def test_never_added_twice(self):
        manager = Manager([item(".uno:PagebreakMode", 70), item(".uno:ZoomSlider")])
        self.assertEqual(sv.migrate(manager), "present")
        self.assertEqual((manager.replaced, manager.stored), (None, 0))
        first = Manager([item(".uno:ZoomSlider")])
        sv.migrate(first)
        second = Manager(first.replaced)
        self.assertEqual(sv.migrate(second), "present")

    def test_without_a_slider(self):
        self.assertEqual(sv.insert_position([".uno:StatusDocPos", ".uno:Zoom"]), 1)
        self.assertEqual(sv.insert_position([".uno:StatusDocPos"]), 1)
        self.assertIsNone(sv.insert_position([".uno:PagebreakMode"]))

    def test_office_without_the_buttons_changes_nothing(self):
        manager = Manager([item(".uno:ZoomSlider")], shipped=[item(".uno:ZoomSlider")])
        self.assertEqual(sv.migrate(manager), "no-default-item")
        self.assertEqual(manager.stored, 0)

    def test_item_typed_for_the_bridge(self):
        # a tuple of PropertyValue would cross as a sequence of any, which the container refuses
        calls = []
        fake = types.SimpleNamespace(Any=lambda type_name, value: (type_name, value),
                                     invoke=lambda target, method, args: calls.append((target, method, args)))
        with mock.patch.dict(sys.modules, {"uno": fake}):
            INSERT_ITEM("container", 2, list(SHIPPED[2]))
        self.assertEqual(calls, [("container", "insertByIndex",
                                  (2, ("[]com.sun.star.beans.PropertyValue", SHIPPED[2])))])

    def test_registered_to_run_at_every_start(self):
        ext = os.path.join(_paths.ROOT, "extensions", "hst-vietnamese-tools")
        jobs = open(os.path.join(ext, "Jobs.xcu"), encoding="utf-8").read()
        on_start = jobs[jobs.index('<node oor:name="OnStartApp"'):]
        on_start = on_start[:on_start.index('<node oor:name="OnCloseApp"')]
        self.assertIn(sv.JOB_NAME, on_start)
        component = open(os.path.join(ext, "python", "hst_office_component.py"), encoding="utf-8").read()
        self.assertIn('("sheets_statusbar_views", "SheetsStatusbarViewsJob", "%s", JOB)' % sv.JOB_NAME, component)

    def test_macro_recorder_on_by_default(self):
        xcu = open(os.path.join(_paths.ROOT, "extensions", "hst-vietnamese-tools", "StartupDefaults.xcu"),
                   encoding="utf-8").read()
        self.assertRegex(xcu, r'<prop oor:name="MacroRecorderMode">\s*<value>true</value>')
        self.assertTrue(re.search(r'oor:name="Common" oor:package="org.openoffice.Office"', xcu))


if __name__ == "__main__":
    unittest.main()
