# SPDX-License-Identifier: AGPL-3.0-only
"""Pure tests for accessibility-node geometry collection; no runtime evidence."""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "runtime"))

import ribbon_mockup_geometry as geometry  # noqa: E402
import ribbon_mockup_contexts as contexts  # noqa: E402
import ribbon_mockup_msaa as msaa  # noqa: E402
from ribbon_mockup_rules import width_findings  # noqa: E402


WINDOW = (0, 0, 1000, 900)
RIBBON = (0, 40, 1000, 112)


def node(role, name, box, group=None):
    ancestors = [WINDOW, RIBBON]
    if group is not None:
        ancestors.append(group)
    return role, name, box, ancestors


def fixture_nodes(include_banner=True):
    clipboard = (0, 40, 200, 112)
    font = (200, 40, 350, 112)
    nodes = [
        node("panel", "Ribbon page", RIBBON),
        node("label", "Bảng tạm", (0, 134, 200, 18), clipboard),
        node("push button", "Dán", (4, 46, 60, 76), clipboard),
        node("push button", "Cắt", (68, 46, 80, 24), clipboard),
        node("push button", "Sao chép", (68, 72, 80, 24), clipboard),
        node("push button", "Sao chép định dạng", (68, 98, 80, 24), clipboard),
        node("label", "Phông chữ", (200, 134, 350, 18), font),
        node("combo box", "Phông chữ", (204, 46, 128, 24), font),
        node("combo box", "Cỡ chữ", (204, 72, 46, 24), font),
        node("push button", "Đậm", (336, 46, 64, 24), font),
        node("push button", "Nghiêng", (336, 72, 64, 24), font),
    ]
    if include_banner:
        nodes.append(node("link", "HASON TECH — Giải pháp", (558, 46, 442, 96)))
    return nodes


SPECS = [
    {"id": "gdHomeClipboard", "cap": "Bảng tạm", "items": []},
    {"id": "gdHomeFont", "cap": "Phông chữ", "items": []},
]


class GeometryCollection(unittest.TestCase):
    def test_collects_real_v3_fields_from_logical_node_boxes(self):
        got = geometry.measure(fixture_nodes(), "HomeLabel", "draw", SPECS)
        self.assertEqual(got["ribbon_box"], RIBBON)
        self.assertEqual(got["banner"], (558, 46, 442, 96))
        self.assertEqual(got["available_banner_width"], 442)
        self.assertEqual(got["banner_gap"], 8)
        self.assertEqual(got["banner_right_gap"], 0)
        self.assertEqual(got["content_available_width"], 632)
        self.assertEqual(got["content_width"], 550)
        self.assertEqual(got["missing_groups"], [])
        self.assertEqual(got["unsupported"], [])

        clipboard = got["groups"]["gdHomeClipboard"]
        self.assertEqual(clipboard["columns"], [3])
        self.assertTrue(clipboard["has_large"])
        self.assertTrue(clipboard["has_small"])
        self.assertEqual(clipboard["large_button_widths"], [60])
        self.assertEqual(clipboard["caption_box"], (0, 134, 200, 18))

        font = got["groups"]["gdHomeFont"]
        self.assertEqual(font["columns"], [2, 2])
        self.assertEqual(font["item_sizes"]["widgets"], [(128, 24), (46, 24)])
        self.assertEqual(font["item_sizes"]["labelled_small"], [(64, 24), (64, 24)])

        failures = [(name, detail) for name, ok, detail in width_findings(
            "HomeLabel", 1366, {}, got, "draw") if ok is False]
        self.assertEqual(failures, [])

    def test_missing_banner_is_explicitly_unsupported(self):
        got = geometry.measure(fixture_nodes(False), "HomeLabel", "draw", SPECS)
        self.assertIsNone(got["banner"])
        self.assertIn("banner", got["unsupported"])

    def test_missing_manifest_group_is_not_silently_ignored(self):
        nodes = [entry for entry in fixture_nodes() if entry[1] != "Phông chữ"]
        got = geometry.measure(nodes, "HomeLabel", "draw", SPECS)
        self.assertEqual(got["missing_groups"], ["gdHomeFont"])
        self.assertIn("group:gdHomeFont", got["unsupported"])

    def test_missing_common_ribbon_container_does_not_invent_available_space(self):
        nodes = [(role, name, box, [WINDOW] + ancestors[2:])
                 for role, name, box, ancestors in fixture_nodes() if name != "Ribbon page"]
        got = geometry.measure(nodes, "HomeLabel", "draw", SPECS)
        self.assertIsNone(got["ribbon_box"])
        self.assertIsNone(got["available_banner_width"])
        self.assertIn("available_banner_width", got["unsupported"])

    def test_manifest_resolves_every_app_and_separates_contextual_tabs(self):
        layout = geometry.load_layout(os.path.join(ROOT, "data", "ribbon", "ribbon-layout.json"))
        for app in ("writer", "calc", "impress", "draw"):
            self.assertTrue(geometry.app_tabs(layout, app), app)
            self.assertTrue(geometry.tab_spec(layout, app, "home"), app)
            self.assertTrue(geometry.app_tabs(layout, app, contextual=True), app)
        self.assertEqual([tab["id"] for tab in geometry.context_tabs(layout, "writer", "table")],
                         ["TableDesignLabel", "TableLabel"])
        self.assertEqual([tab["id"] for tab in geometry.context_tabs(layout, "calc", "pivot")], ["PivotLabel"])

    def test_existing_uno_fixtures_route_only_contexts_they_can_create(self):
        layout = geometry.load_layout(os.path.join(ROOT, "data", "ribbon", "ribbon-layout.json"))
        fixture_kinds = {
            "writer": ("table", "picture", "shape", "chart", "header"),
            "calc": ("picture", "shape", "chart", "pivot"),
            "impress": ("table", "picture", "shape", "chart"),
            "draw": ("table", "picture", "shape", "chart"),
        }
        supported = 0
        for app, kinds in fixture_kinds.items():
            ids = {tab["id"] for kind in kinds for tab in geometry.context_tabs(layout, app, kind)}
            supported += len(ids)
            all_contextual = {tab["id"] for tab in geometry.app_tabs(layout, app, contextual=True)}
            self.assertTrue(ids < all_contextual, app)
        self.assertEqual(supported, 24)

    def test_all_context_tabs_have_a_fixture_route_or_one_specific_unsupported_reason(self):
        layout = geometry.load_layout(os.path.join(ROOT, "data", "ribbon", "ribbon-layout.json"))
        existing = {
            "writer": ("table", "picture", "shape", "chart", "header"),
            "calc": ("picture", "shape", "chart", "pivot"),
            "impress": ("table", "picture", "shape", "chart"),
            "draw": ("table", "picture", "shape", "chart"),
        }
        supported_total = 0
        unsupported = []
        for app, kinds in existing.items():
            routed = {tab["id"] for kind in kinds for tab in geometry.context_tabs(layout, app, kind)}
            routed.update(contexts.context_tab_id(kind) for kind in contexts.target_kinds(app))
            routed.update(context.tab_id for context in contexts.mode_contexts(app))
            contextual = {tab["id"] for tab in geometry.app_tabs(layout, app, contextual=True)}
            supported_total += len(routed & contextual)
            for tab_id in sorted(contextual - routed):
                unsupported.append((app, tab_id, contexts.unsupported_reason(app, tab_id)))
        self.assertEqual(supported_total, 44)
        self.assertEqual(unsupported, [])

    def test_view_mode_routes_use_real_uno_commands_and_restore_normal_modes(self):
        routes = {(app, context.tab_id): (context.enter, context.leave)
                  for app in ("writer", "calc", "impress", "draw")
                  for context in contexts.mode_contexts(app)}
        self.assertEqual(routes, {
            ("writer", "PrintLabel"): (".uno:PrintPreview", ".uno:ClosePreview"),
            ("calc", "PrintLabel"): (".uno:PrintPreview", ".uno:ClosePreview"),
            ("calc", "TableDesignLabel"): (".uno:InsertCalcTable", ".uno:RemoveCalcTable"),
            ("impress", "MasterLabel"): (".uno:SlideMasterPage", ".uno:CloseMasterView"),
            ("impress", "OutlineLabel"): (".uno:OutlineMode", ".uno:NormalMultiPaneGUI"),
            ("draw", "MasterLabel"): (".uno:MasterPage", ".uno:CloseMasterView"),
        })
        calc_table = next(context for context in contexts.mode_contexts("calc")
                          if context.tab_id == "TableDesignLabel")
        self.assertTrue(calc_table.accept_dialog)

    def test_object_context_routes_are_app_specific(self):
        self.assertEqual(contexts.target_kinds("writer"), ("object", "media", "form"))
        self.assertEqual(contexts.target_kinds("calc"), ("object", "media", "form"))
        self.assertEqual(contexts.target_kinds("impress"), ("object", "media", "form", "three_d"))
        self.assertEqual(contexts.target_kinds("draw"), ("object", "media", "form", "three_d"))
        self.assertEqual(
            {kind: contexts.context_tab_id(kind) for kind in contexts.target_kinds("impress")},
            {"object": "ObjectLabel", "media": "MediaLabel", "form": "FormLabel",
             "three_d": "3DObjectLabel"},
        )

    def test_calc_table_setup_populates_and_selects_a_deterministic_range(self):
        class Cell:
            String = ""
            Value = 0.0

        class Sheet:
            def __init__(self):
                self.cells = {}
                self.area = object()

            def getCellByPosition(self, column, row):
                return self.cells.setdefault((column, row), Cell())

            def getCellRangeByName(self, name):
                self.requested = name
                return self.area

        class Controller:
            def select(self, target):
                self.selected = target

        sheet = Sheet()
        controller = Controller()
        doc = type("Doc", (), {
            "Sheets": type("Sheets", (), {"getByIndex": lambda _self, index: sheet})(),
            "CurrentController": controller,
        })()
        inside = contexts.prepare_calc_table(doc)
        self.assertEqual(sheet.requested, "A1:B3")
        self.assertIs(controller.selected, sheet.area)
        self.assertIs(inside, sheet.cells[(0, 1)])
        self.assertEqual([sheet.cells[(column, 0)].String for column in range(2)], ["Tên", "Số"])
        self.assertEqual(sheet.cells[(1, 2)].Value, 3)


class MsaaCollection(unittest.TestCase):
    def test_parser_normalises_screen_coordinates_and_keeps_widget_roles(self):
        text = "\n".join((
            "0\t-1\t0\t16\t0\t100\t200\t1000\t900\tWindow",
            "1\t0\t1\t16\t0\t100\t240\t1000\t112\tRibbon page",
            "2\t1\t2\t46\t0\t304\t246\t128\t24\tPhông chữ",
        ))
        parsed = msaa.parse(text)
        combo = next(entry for entry in parsed if entry[0] == "combo box")
        self.assertEqual(combo[2], (204, 46, 128, 24))
        self.assertEqual(combo[3], [(0, 0, 1000, 900), (0, 40, 1000, 112)])


if __name__ == "__main__":
    unittest.main()
