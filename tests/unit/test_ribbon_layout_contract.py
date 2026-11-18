# SPDX-License-Identifier: AGPL-3.0-only
"""Generated v3 ribbon contract across manifest, live UI XML and C++ header."""

import collections
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from _paths import ROOT

GENERATOR_PATH = Path(ROOT) / "scripts/patches/generate-ribbon-layout.py"
sys.path.insert(0, str(GENERATOR_PATH.parent))
spec = importlib.util.spec_from_file_location("generate_ribbon_layout", GENERATOR_PATH)
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)

TREE_VALUE = os.environ.get("HST_LO_TREE") or os.environ.get("HST_RIBBON_GENERATED_TREE")
TREE = Path(TREE_VALUE) if TREE_VALUE else None
HEADER_PATCH = Path(ROOT) / "patches/libreoffice/hst-ribbon-elastic-layout.patch"
MANIFEST = Path(ROOT) / "data/ribbon/ribbon-layout.json"

CELL_ARRAY = re.compile(r"inline constexpr Cell (g\d+s[0-3])\[\] = \{\n(.*?)\n\};", re.S)
CELL = re.compile(
    r'\{ u"([^"]+)", \'(.)\', (-?\d+), (-?\d+), (-?\d+), (-?\d+), (-?\d+), '
    r'\{ ([^}]*) \} \},')
GROUP = re.compile(r'\{ u"([^"]+)", u"([^"]+)", \{ \{ g(\d+)s0,')


def prop(obj, name):
    found = obj.find(f"property[@name='{name}']")
    return None if found is None else found.text


def packing(hold, name, default="0"):
    found = hold.find(f"packing/property[@name='{name}']")
    return default if found is None else found.text


def added_file(patch, path):
    """Content of a newly added text file, extracted without applying the product patch."""
    lines, active = [], False
    for line in patch.read_text(encoding="utf-8").splitlines():
        if line.startswith("diff --git ") or line.startswith("--- a/"):
            active = False
        elif line.startswith("+++ b/"):
            active = line == f"+++ b/{path}"
        elif active and line.startswith("+") and not line.startswith("+++"):
            lines.append(line[1:])
    if not lines:
        raise AssertionError(f"{path} is not added by {patch}")
    return "\n".join(lines) + "\n"


class RibbonLayoutContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.apps = {app["id"]: app for app in cls.data["apps"]}
        cls.roots = ({app: ET.parse(TREE / path).getroot() for app, path in generator.PATHS.items()}
                     if TREE else {})
        cls.header = added_file(HEADER_PATCH, "vcl/inc/HstRibbonLayout.hxx")
        cls.array_bodies = dict(CELL_ARRAY.findall(cls.header))
        cls.arrays = {
            name: [(ident, kind, int(column), int(row), int(height), int(row_box), int(width))
                   for ident, kind, column, row, height, row_box, width, _tiles in CELL.findall(body)]
            for name, body in cls.array_bodies.items()
        }
        cls.header_groups = [(module, ident, int(index)) for module, ident, index in GROUP.findall(cls.header)]

    def manifest_groups(self):
        return [(app, tab, group) for app in self.data["apps"] for tab in app["tabs"] for group in tab["groups"]]

    def test_source_breakdown_and_manifest_totals(self):
        groups = self.manifest_groups()
        top = sum(len(group["items"]) for _app, _tab, group in groups)
        menus = sum(len(item.get("menu", [])) for _app, _tab, group in groups for item in group["items"])
        launchers = sum(bool(group["launch"]) for _app, _tab, group in groups)
        self.assertEqual((len(groups), sum(len(app["tabs"]) for app in self.data["apps"])), (329, 82))
        self.assertEqual((top, menus, launchers, top + menus + launchers), (1604, 453, 29, 2086))
        self.assertEqual(self.data["commandItems"], 2086)

    def test_four_small_items_balance_as_two_plus_two(self):
        items = [{"k": str(index), "kind": "S"} for index in range(4)]
        self.assertEqual([len(column) for column in generator.balanced(items)], [2, 2])
        self.assertEqual([(mode, len(run)) for mode, run in generator.blocks({"items": items})],
                         [("row", 2), ("row", 2)])

    @unittest.skipUnless(TREE, "set HST_LO_TREE (or HST_RIBBON_GENERATED_TREE) to a generated source tree")
    def test_object_ids_are_unique_and_accessibility_targets_exist(self):
        defects = []
        for app, root in self.roots.items():
            ids = [obj.get("id") for obj in root.iter("object") if obj.get("id")]
            duplicates = sorted(ident for ident, count in collections.Counter(ids).items() if count > 1)
            missing = sorted({rel.get("target") for rel in root.iter("relation") if rel.get("target")} - set(ids))
            if duplicates or missing:
                defects.append((app, duplicates, missing))
        self.assertEqual(defects, [])

    def test_header_group_index_matches_manifest_order(self):
        expected = []
        for app in self.data["apps"]:
            module = generator.PATHS[app["id"]].split("/")[2]
            expected.extend((module, group["id"], len(expected))
                            for tab in app["tabs"] for group in tab["groups"])
        self.assertEqual(self.header_groups, expected)
        self.assertEqual(len(self.arrays), 329 * 4)

    def test_all_state_descriptors_are_unique_and_header_uses_native_tiles_schema(self):
        self.assertIn("int tiles[3];", self.header)
        defects = []
        index = 0
        for app in self.data["apps"]:
            for tab in app["tabs"]:
                for group in tab["groups"]:
                    for state in range(4):
                        name = f"g{index}s{state}"
                        ids = [cell[0] for cell in self.arrays[name]]
                        duplicate = sorted(ident for ident, count in collections.Counter(ids).items() if count > 1)
                        tiles = [tuple(int(value.strip()) for value in raw.split(","))
                                 for *_cell, raw in CELL.findall(self.array_bodies[name])]
                        if duplicate or any(len(values) != 3 for values in tiles):
                            defects.append((app["id"], tab["id"], group["id"], state, duplicate, tiles))
                    index += 1
        self.assertEqual(defects, [])

    def test_widget_widths_match_manifest_in_every_header_state(self):
        index = 0
        count = 0
        for app in self.data["apps"]:
            for tab in app["tabs"]:
                for group in tab["groups"]:
                    wanted = sorted(item["w"] for item in group["items"] if item["kind"] == "W")
                    for state in range(4):
                        got = sorted(width for _id, kind, _column, _row, _height, _row_box, width
                                     in self.arrays[f"g{index}s{state}"] if kind == "W")
                        self.assertEqual(got, wanted, f"{app['id']}/{tab['id']}/{group['id']}/state{state}")
                    count += len(wanted)
                    index += 1
        self.assertEqual(count, 43)

    @unittest.skipUnless(shutil.which("g++"), "g++ is needed to compile the generated native header")
    def test_generated_header_compiles(self):
        driver = ('#include "HstRibbonLayout.hxx"\n'
                  'static_assert(sizeof(hst::ribbon::layout::groups) / '
                  'sizeof(hst::ribbon::layout::groups[0]) == 329);\n'
                  'int main() { return 0; }\n')
        with tempfile.TemporaryDirectory() as work:
            Path(work, "HstRibbonLayout.hxx").write_text(self.header, encoding="utf-8")
            Path(work, "driver.cxx").write_text(driver, encoding="utf-8")
            result = subprocess.run(["g++", "-std=c++20", "-I", work, str(Path(work, "driver.cxx")),
                                     "-o", str(Path(work, "driver"))], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def live_cells(self, app, group_id):
        root = self.roots[app]
        grids = [obj for obj in root.iter("object") if obj.get("id") == group_id]
        self.assertEqual(len(grids), 1, f"{app}/{group_id}")
        found = collections.defaultdict(list)
        for hold in grids[0].findall("child"):
            obj = hold.find("object")
            if obj is None:
                continue
            left, top = int(packing(hold, "left-attach")), int(packing(hold, "top-attach"))
            height = int(packing(hold, "height", "1"))
            if obj.get("id", "").startswith(f"bxHstLayout{group_id}Row"):
                for offset, child in enumerate(obj.findall("child/object")):
                    found[child.get("id")].append(
                        (left + offset, top, 1, top, int(prop(child, "width-request") or 0)))
            elif obj.get("id"):
                found[obj.get("id")].append((left, top, height, -1, int(prop(obj, "width-request") or 0)))
        return found

    @unittest.skipUnless(TREE, "set HST_LO_TREE (or HST_RIBBON_GENERATED_TREE) to a generated source tree")
    def test_all_state_descriptors_resolve_once_in_live_ui(self):
        defects = []
        index = 0
        for app in self.data["apps"]:
            for tab in app["tabs"]:
                for group in tab["groups"]:
                    live = self.live_cells(app["id"], group["id"])
                    for state in range(4):
                        ids = [cell[0] for cell in self.arrays[f"g{index}s{state}"]]
                        bad = sorted(ident for ident in ids if len(live.get(ident, [])) != 1)
                        if bad:
                            defects.append((app["id"], tab["id"], group["id"], state, bad))
                    index += 1
        self.assertEqual(defects, [])

    @unittest.skipUnless(TREE, "set HST_LO_TREE (or HST_RIBBON_GENERATED_TREE) to a generated source tree")
    def test_header_large_state_cells_match_live_ui(self):
        defects = []
        index = 0
        widget_widths = 0
        for app in self.data["apps"]:
            for tab in app["tabs"]:
                for group in tab["groups"]:
                    live = self.live_cells(app["id"], group["id"])
                    for ident, kind, column, row, height, row_box, width in self.arrays[f"g{index}s0"]:
                        actual = live.get(ident, [])
                        expected = (column, row, height, row_box, width)
                        if len(actual) != 1 or actual[0] != expected:
                            defects.append((app["id"], tab["id"], group["id"], ident, expected, actual))
                        if kind == "W":
                            widget_widths += 1
                            self.assertGreater(width, 0, ident)
                    index += 1
        self.assertEqual(widget_widths, 43)
        self.assertEqual(defects, [])

    def test_change_case_follows_shrink_on_same_authored_row(self):
        groups = [(app, tab, group) for app, tab, group in self.manifest_groups()
                  if app["id"] == "writer" and group["id"] == "gdHomeFont"]
        self.assertEqual(len(groups), 1)
        flat = self.manifest_groups()
        index = next(i for i, (app, _tab, group) in enumerate(flat)
                     if app["id"] == "writer" and group["id"] == "gdHomeFont")
        cells = {ident: (column, row, row_box)
                 for ident, _kind, column, row, _height, row_box, _width in self.arrays[f"g{index}s0"]}
        shrink = next(value for ident, value in cells.items() if ident.endswith("btnHomeShrink"))
        change = next(value for ident, value in cells.items() if ident.endswith("btnHstChangeCase"))
        self.assertEqual((shrink, change), ((4, 2, 2), (5, 2, 2)))


if __name__ == "__main__":
    unittest.main()
