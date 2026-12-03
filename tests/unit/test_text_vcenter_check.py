# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The vertical-centre check on synthetic screenshots: the probe a field gets by its width, the sign and size of the
measured offset, the edge-of-field flag, and the report's judged set and exit status. Needs Pillow."""
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest

RUNTIME = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runtime")
sys.path.insert(0, RUNTIME)
try:
    from PIL import Image, ImageDraw
except ImportError:  # the checks below need Pillow; without it they are skipped
    Image = None

if Image is not None:
    import text_vcenter_shots as shots
    from text_vcenter_measure import measure
    _spec = importlib.util.spec_from_file_location(
        "check_text_vertical_centering", os.path.join(RUNTIME, "check-text-vertical-centering.py"))
    check = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(check)

# a 140 x 30 field at (10, 10): its border rows are 10 and 39, the inner rows 11..38 (28 rows); a 12-row H centred
# there starts at row 19
BOX = (10, 10, 140, 30)


def field_image(glyph_shift=0, ink_left=20, box=BOX):
    """White image with a grey bordered field and an H whose top row is 19 + glyph_shift."""
    image = Image.new("RGB", (200, 60), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    x, y, w, h = box
    draw.rectangle([x, y, x + w - 1, y + h - 1], outline=(150, 150, 150))
    top = 19 + glyph_shift
    draw.rectangle([ink_left, top, ink_left + 2, top + 11], fill=(0, 0, 0))            # left stem
    draw.rectangle([ink_left + 10, top, ink_left + 12, top + 11], fill=(0, 0, 0))     # right stem
    draw.rectangle([ink_left, top + 5, ink_left + 12, top + 6], fill=(0, 0, 0))       # bar
    return image


@unittest.skipIf(Image is None, "Pillow is not installed")
class ProbeChoiceTest(unittest.TestCase):
    def test_probe_depends_on_field_width(self):
        self.assertEqual(shots.probe_for(99), "H")
        self.assertEqual(shots.probe_for(100), shots.PROBE)
        self.assertEqual(shots.probe_for(57), "H")

    def test_narrow_limit_scales_with_the_display(self):
        # 100 logical pixels: 125 px at 125 %, 150 px at 150 %
        self.assertEqual(shots.probe_for(112, 100), shots.PROBE)
        self.assertEqual(shots.probe_for(112, 150), "H")
        self.assertEqual(shots.probe_for(149, 150), "H")
        self.assertEqual(shots.probe_for(150, 150), shots.PROBE)
        self.assertEqual(shots.probe_for(124, 125), "H")
        self.assertEqual(shots.probe_for(125, 125), shots.PROBE)


@unittest.skipIf(Image is None, "Pillow is not installed")
class MeasureTest(unittest.TestCase):
    def test_centred_capital_measures_zero(self):
        result = measure(field_image(0), BOX, "H")
        self.assertTrue(result["bordered"])
        self.assertEqual(result["offset_cap"], 0)

    def test_text_above_centre_is_positive(self):
        result = measure(field_image(-3), BOX, "H")
        self.assertEqual(result["offset_cap"], 3)

    def test_text_below_centre_is_negative(self):
        result = measure(field_image(2), BOX, "H")
        self.assertEqual(result["offset_cap"], -2)

    def test_glyph_cut_by_the_left_edge_is_flagged(self):
        result = measure(field_image(0, ink_left=11), BOX, "H")  # stem starts one column inside the border
        self.assertTrue(check.clipped(result))

    def test_glyph_inside_field_is_not_flagged(self):
        result = measure(field_image(0, ink_left=20), BOX, "H")
        self.assertFalse(check.clipped(result))


@unittest.skipIf(Image is None, "Pillow is not installed")
class ReportTest(unittest.TestCase):
    def _shots(self, image, node_box, text, role="TEXT"):
        """A shot dir with one image whose only node is a field of `role` at node_box showing text."""
        folder = tempfile.mkdtemp(prefix="vcenter-unit-")
        image.save(os.path.join(folder, "case-natural.png"))
        node = dict(role=role, name="", text=text, editable=True, multiline=False, enabled=True,
                    box=list(node_box), depth=0, id=0)
        with open(os.path.join(folder, "case-natural.json"), "w", encoding="utf-8") as handle:
            json.dump({"origin": [0, 0], "nodes": [node]}, handle)
        return folder

    def _report(self, folder):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = check.report(folder, 1.0, False)
        return status, out.getvalue()

    def test_centred_narrow_field_with_capital_is_judged_and_passes(self):
        folder = self._shots(field_image(0), (10, 10, 60, 30), "H")
        status, text = self._report(folder)
        self.assertEqual(status, 0)
        self.assertIn("1 fields judged, 0 off centre", text)

    def test_off_centre_field_fails_the_check(self):
        folder = self._shots(field_image(-3), BOX, shots.PROBE)  # a 140 px field is judged on the full probe
        status, text = self._report(folder)
        self.assertEqual(status, 1)
        self.assertIn("BAD", text)

    def test_narrow_spin_field_with_capital_is_judged(self):
        folder = self._shots(field_image(0), (10, 10, 60, 30), "H", role="SPIN_BOX")
        status, text = self._report(folder)
        self.assertEqual(status, 0)
        self.assertIn("1 fields judged, 0 off centre", text)

    def test_scale_recorded_in_the_shot_sets_the_narrow_limit(self):
        # a 112 px field at 150 %: narrow, so the capital is its probe and it is judged
        folder = self._shots(field_image(0), (10, 10, 112, 30), "H")
        with open(os.path.join(folder, "case-natural.json"), encoding="utf-8") as handle:
            data = json.load(handle)
        data["scale"] = 150
        with open(os.path.join(folder, "case-natural.json"), "w", encoding="utf-8") as handle:
            json.dump(data, handle)
        status, text = self._report(folder)
        self.assertEqual(status, 0)
        self.assertIn("1 fields judged, 0 off centre", text)

    def test_a_field_typed_into_its_own_shot_is_judged_once(self):
        folder = self._shots(field_image(0), (10, 10, 60, 30), "H", role="SPIN_BOX")
        for ext in ("png", "json"):  # the main probe shot, named as text_vcenter_shots names it
            os.replace(os.path.join(folder, f"case-natural.{ext}"), os.path.join(folder, f"case-probe.{ext}"))
        with open(os.path.join(folder, "case-probe.json"), encoding="utf-8") as handle:
            data = json.load(handle)
        # the same field again in a shot made after typing into it
        field_image(0).save(os.path.join(folder, "case-probe-typed0.png"))
        with open(os.path.join(folder, "case-probe-typed0.json"), "w", encoding="utf-8") as handle:
            json.dump(data, handle)
        status, text = self._report(folder)
        self.assertEqual(status, 0)
        self.assertIn("1 fields judged, 0 off centre", text)

    def test_narrow_field_with_full_probe_is_not_judged(self):
        folder = self._shots(field_image(-3), (10, 10, 60, 30), shots.PROBE)
        status, text = self._report(folder)
        self.assertEqual(status, 0)
        self.assertIn("0 fields judged", text)


if __name__ == "__main__":
    unittest.main()
