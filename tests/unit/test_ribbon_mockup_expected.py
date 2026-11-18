# SPDX-License-Identifier: AGPL-3.0-only
"""Expected vectors and pure v3 ribbon acceptance rules."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "runtime"))
from ribbon_mockup_rules import LEVEL, compare_states, expected_banner, is_monotonic, width_findings  # noqa: E402

with open(os.path.join(ROOT, "tests", "runtime", "ribbon-mockup-expected.json"), encoding="utf-8") as handle:
    EXPECTED = json.load(handle)
HOME = {"clip", "font", "para", "styles", "edit", "viet"}
INSERT = {"pages", "tables", "illus", "links", "comments", "hf", "text", "symbols"}


class ExpectedVectors(unittest.TestCase):
    def test_states_are_known_ladder_letters(self):
        for tab, keys in (("home", HOME), ("insert", INSERT)):
            for name, value in EXPECTED["states"].items():
                if name.startswith(tab + "-"):
                    self.assertEqual(set(value["states"]), keys, name)
                    self.assertTrue(set(value["states"].values()) <= set(LEVEL), name)

    def test_each_group_only_grows_as_the_window_widens(self):
        for tab, keys in (("home", HOME), ("insert", INSERT)):
            widths = sorted(int(k.split("-")[1]) for k in EXPECTED["states"] if k.startswith(tab + "-"))
            for key in keys:
                series = [EXPECTED["states"][f"{tab}-{w}"]["states"][key] for w in widths]
                self.assertTrue(is_monotonic(series), (tab, key, series))

    def test_banner_rule_uses_measured_available_space_and_v3_bounds(self):
        self.assertEqual(expected_banner(300), (360, 96))
        self.assertEqual(expected_banner(641), (641, 96))
        self.assertEqual(expected_banner(1200), (960, 96))
        with self.assertRaises(ValueError):
            expected_banner(None)

class Comparator(unittest.TestCase):
    def test_equal_vectors_have_no_difference(self):
        want = {"clip": "L", "font": "L"}
        self.assertEqual(compare_states(want, {"clip": {"state": "L"}, "font": {"state": "L"}}), [])

    def test_a_different_state_is_reported_with_both_values(self):
        want = {"clip": "S", "font": "L"}
        self.assertEqual(compare_states(want, {"clip": {"state": "L"}, "font": {"state": "L"}}), [("clip", "S", "L")])

    def test_a_missing_group_is_a_difference(self):
        self.assertEqual(compare_states({"viet": "M"}, {}), [("viet", "M", None)])

    def test_extra_measured_groups_are_ignored(self):
        self.assertEqual(compare_states({"clip": "L"}, {"clip": {"state": "L"}, "extra": {"state": "S"}}), [])

    def test_monotonic_rule(self):
        self.assertTrue(is_monotonic(["S", "S", "M", "L"]))
        self.assertTrue(is_monotonic(["C"]))
        self.assertFalse(is_monotonic(["L", "S"]))
        self.assertFalse(is_monotonic(["M", "S", "M"]))


def group(box, blocks, sizes, columns, widths=(96,), state="L", caption=None, has_tall=True,
          has_large=True, has_small=False):
    return {"state": state, "box": box, "blocks": blocks,
            "has_tall_block": has_tall, "has_large": has_large, "has_small": has_small,
            "item_sizes": sizes, "columns": columns, "large_button_widths": list(widths),
            "caption_box": caption or [box[0], box[1] + box[3] - 18, box[2], 18]}


def valid_geometry():
    return {
        "groups": {
            "clip": group([0, 0, 150, 96], [[4, 4, 60, 72], [66, 4, 80, 72]],
                          {"large": [[60, 72]], "labelled_small": [], "widgets": []}, [3],
                          has_small=True),
            "font": group([150, 0, 200, 96], [[154, 4, 92, 72], [250, 4, 96, 72]],
                          {"large": [[96, 72], [96, 72]], "labelled_small": [], "widgets": []}, []),
        },
        "missing_groups": [],
        "banner": [358, 0, 642, 96],
        "available_banner_width": 642,
        "banner_gap": 8,
        "banner_right_gap": 0,
        "content_available_width": 1000,
        "content_width": 550,
        "ribbon_box": [0, 0, 1000, 96],
    }


class V3GeometryAcceptance(unittest.TestCase):
    def findings(self, got):
        return {name: (ok, detail) for name, ok, detail in width_findings(
            "home", 1366, {"clip": "L", "font": "L"}, got)}

    def assert_all_acceptance_passes(self, got):
        failed = [(name, detail) for name, (ok, detail) in self.findings(got).items() if ok is False]
        self.assertEqual(failed, [])

    def test_valid_measured_v3_geometry_passes(self):
        self.assert_all_acceptance_passes(valid_geometry())

    def test_banner_is_not_inferred_from_window_width(self):
        got = valid_geometry()
        got.pop("available_banner_width")
        finding = self.findings(got)["[writer home 1366] elastic banner uses measured available space"]
        self.assertFalse(finding[0])

    def test_banner_must_fill_available_space_with_v3_size(self):
        got = valid_geometry()
        got["banner"] = [358, 0, 360, 104]
        finding = self.findings(got)["[writer home 1366] elastic banner 642x96"]
        self.assertFalse(finding[0])

    def test_uncapped_banner_requires_eight_px_gap_and_right_alignment(self):
        got = valid_geometry()
        got["banner_gap"] = 12
        got["banner_right_gap"] = -4
        finding = self.findings(got)["[writer home 1366] elastic banner 642x96"]
        self.assertFalse(finding[0])

    def test_capped_banner_may_leave_extra_space_before_it(self):
        got = valid_geometry()
        got.update({"banner": [640, 0, 960, 96], "available_banner_width": 1242,
                    "banner_gap": 290, "banner_right_gap": 0,
                    "content_available_width": 1232, "content_width": 900,
                    "ribbon_box": [0, 0, 1600, 96]})
        self.assert_all_acceptance_passes(got)

    def test_sparse_tab_requires_all_measured_large_buttons_to_be_96_px(self):
        got = valid_geometry()
        got["groups"]["font"]["large_button_widths"] = [96, 72]
        finding = self.findings(got)["[writer home 1366] sparse full-size tabs widen large buttons to 96 px"]
        self.assertFalse(finding[0])

    def test_four_items_must_be_two_by_two(self):
        got = valid_geometry()
        got["groups"]["font"]["columns"] = [2, 2]
        self.assert_all_acceptance_passes(got)
        got["groups"]["font"]["columns"] = [3, 1]
        finding = self.findings(got)["[writer home 1366] font has no lone or 3+1 columns"]
        self.assertFalse(finding[0])

    def test_group_items_must_have_uniform_sizes_within_each_category(self):
        got = valid_geometry()
        got["groups"]["font"]["item_sizes"]["large"][1] = [80, 72]
        finding = self.findings(got)["[writer home 1366] font large and labelled-small items are uniform"]
        self.assertFalse(finding[0])

    def test_widgets_may_have_content_driven_widths(self):
        got = valid_geometry()
        got["groups"]["font"]["item_sizes"]["widgets"] = [[128, 24], [46, 24]]
        self.assert_all_acceptance_passes(got)

    def test_only_clipboard_may_mix_large_and_small_items(self):
        got = valid_geometry()
        got["groups"]["font"]["has_small"] = True
        finding = self.findings(got)["[writer home 1366] font does not mix large and small items"]
        self.assertFalse(finding[0])

    def test_measured_empty_columns_and_widget_only_sparse_tabs_are_valid(self):
        got = valid_geometry()
        got["groups"] = {"widgets": group(
            [0, 0, 350, 96], [[4, 4, 342, 72]],
            {"large": [], "labelled_small": [], "widgets": [[342, 72]]}, [], widths=(),
            has_large=False, has_small=False)}
        got["content_width"] = 350
        self.assert_all_acceptance_passes(got)

    def test_group_and_item_edges_must_align(self):
        got = valid_geometry()
        got["groups"]["font"]["box"][1] = 2
        got["groups"]["font"]["blocks"][1][1] = 8
        findings = self.findings(got)
        self.assertFalse(findings["[writer home 1366] group top and bottom edges align"][0])
        self.assertFalse(findings["[writer home 1366] font blocks beside a tall item align on both edges"][0])

    def test_uneven_small_columns_need_not_share_a_bottom_edge_without_a_tall_item(self):
        got = valid_geometry()
        measured_group = got["groups"]["font"]
        measured_group["has_tall_block"] = False
        measured_group["blocks"][1][3] = 48
        self.assert_all_acceptance_passes(got)

    def test_caption_or_content_outside_measured_height_fails(self):
        got = valid_geometry()
        got["groups"]["font"]["caption_box"] = [150, 90, 200, 18]
        finding = self.findings(got)["[writer home 1366] captions and content are unclipped in content-driven height"]
        self.assertFalse(finding[0])

    def test_content_height_is_not_a_fixed_legacy_value(self):
        got = valid_geometry()
        got["ribbon_box"][3] = 112
        for measured_group in got["groups"].values():
            measured_group["box"][3] = 112
            measured_group["caption_box"][1] = 94
        self.assert_all_acceptance_passes(got)

    def test_missing_group_geometry_fails_closed(self):
        got = valid_geometry()
        got["groups"]["font"].pop("blocks")
        findings = self.findings(got)
        self.assertFalse(findings["[writer home 1366] font blocks beside a tall item align on both edges"][0])
        self.assertFalse(findings["[writer home 1366] captions and content are unclipped in content-driven height"][0])


if __name__ == "__main__":
    unittest.main()
