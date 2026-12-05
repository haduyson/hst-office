# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""A print job keeps its job setup while the pages ask for the paper already set, with the paper sizes of Microsoft
Word (hst-print-same-paper-no-job-setup-per-page.patch). Read from the patch: the Word table of
vcl/inc/hst/printpaper.hxx is evaluated here as the C++ evaluates it."""
import os
import re
import unittest

from _paths import ROOT
from patch_sections import added, removed, sections

PATCH = "hst-print-same-paper-no-job-setup-per-page.patch"
HEADER = "vcl/inc/hst/printpaper.hxx"
TEST = "vcl/qa/cppunit/hst/printpaper.cxx"
MAKEFILE = "vcl/CppunitTest_vcl_hst_print_paper.mk"
PRINT = "vcl/source/gdi/print.cxx"

# Word's paper sizes in 1/100 mm (Layout > Size, and the Windows paper table it lists them from).
WORD = {1: (21590, 27940), 3: (27940, 43180), 5: (21590, 35560), 6: (13970, 21590), 7: (18415, 26670),
        8: (29700, 42000), 9: (21000, 29700), 11: (14800, 21000), 12: (25700, 36400), 13: (18200, 25700),
        14: (21590, 33020), 15: (21500, 27500), 16: (25400, 35560), 20: (10478, 24130), 27: (11000, 22000),
        28: (16200, 22900), 30: (22900, 32400), 31: (11400, 16200), 34: (17600, 25000), 37: (9843, 19050),
        42: (25000, 35300), 70: (10500, 14800), 88: (12800, 18200)}


def table():
    """{DMPAPER number: (name, width, height)} as the constexpr table computes it (rounded half up)."""
    units = {"Mm": 100.0, "In": 2540.0}
    rows = {}
    for number, name, wu, wv, hu, hv in re.findall(
            r'\{ (\d+), "([^"]+)", paperdetail::(Mm|In)\(([\d.]+)\), paperdetail::(Mm|In)\(([\d.]+)\) \}',
            added(PATCH, HEADER)):
        rows[int(number)] = (name, int(float(wv) * units[wu] + 0.5), int(float(hv) * units[hu] + 0.5))
    return rows


def constant(name):
    return int(re.search(r"constexpr tools::Long %s = (\d+);" % name, added(PATCH, HEADER)).group(1))


def to_standard(size, rows, tol):
    for _, w, h in rows.values():
        if abs(size[0] - w) <= tol and abs(size[1] - h) <= tol:
            return (w, h)
        if abs(size[0] - h) <= tol and abs(size[1] - w) <= tol:
            return (h, w)
    return size


def same(a, b, rows):
    a, b = to_standard(a, rows, constant("StandardPaperTolerance")), to_standard(b, rows, constant("StandardPaperTolerance"))
    user = constant("UserPaperTolerance")
    return abs(a[0] - b[0]) <= user and abs(a[1] - b[1]) <= user


class SamePaper(unittest.TestCase):
    def test_last_in_series(self):
        with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
            series = [line.strip() for line in handle if line.strip() and not line.startswith("#")]
        self.assertEqual(series.count(PATCH), 1)
        # after every patch that was in the series when it was written (it is appended, never inserted)
        self.assertLess(series.index("hst-sheets-direct-pdf-selected-sheets.patch"), series.index(PATCH))

    def test_word_sizes(self):
        rows = table()
        self.assertGreaterEqual(len(rows), 60)
        for number, size in WORD.items():
            with self.subTest(dmpaper=number):
                self.assertEqual(rows[number][1:], size)

    def test_papers_distinct_and_portrait(self):
        rows = table()
        names = [name for name, _, _ in rows.values()]
        self.assertEqual(len(names), len(set(names)))
        # two papers closer than this could be taken for one another
        reach = 2 * constant("StandardPaperTolerance") + constant("UserPaperTolerance")
        for number, (name, w, h) in rows.items():
            self.assertLessEqual(w, h, name)
            self.assertEqual(to_standard((w, h), rows, constant("StandardPaperTolerance")), (w, h), name)
            for other, (oname, ow, oh) in rows.items():
                if other != number:
                    for ow2, oh2 in ((ow, oh), (oh, ow)):
                        self.assertTrue(abs(w - ow2) > reach or abs(h - oh2) > reach, (name, oname))

    def test_a4_round_trip_and_mixed_documents(self):
        rows = table()
        # A4 after 600 dpi pixels, a .docx A4 page in twips, a printer reporting A4 in points
        for page in ((21002, 29701), (20997, 29701), (21001, 29700), (20990, 29704)):
            self.assertTrue(same(page, (21000, 29700), rows), page)
        pages = [(21000, 29700), (29700, 21000), (21590, 27940), (29700, 42000), (21590, 35560)]
        for i, page in enumerate(pages):
            for j, other in enumerate(pages):
                self.assertEqual(same(page, other, rows), i == j, (page, other))

    def test_print_compares_without_device_pixels(self):
        code = added(PATCH, PRINT)
        old = removed(PATCH, PRINT)
        # the pixel round trip and the comparison of raw numbers are gone ...
        self.assertIn("PixelToLogic(aPixSize, MapMode(MapUnit::Map100thMM))", old)
        self.assertIn("GetPaperWidth() != aPageSize.Width()", old)
        self.assertNotIn("GetPaperWidth() != ", code)
        # ... the page goes to 1/100 mm directly, onto its Word paper, compared in the job setup's orientation
        self.assertIn("OutputDevice::LogicToLogic(rSize, GetMapMode(), MapMode(MapUnit::Map100thMM))", code)
        self.assertIn("vcl::hst::ToStandardPaper(", code)
        self.assertIn("vcl::hst::IsSamePaper(", code)
        self.assertIn("GetOrientation() == Orientation::Landscape", code)
        self.assertIn("#include <hst/printpaper.hxx>", code)
        # the orientation the device reports is still checked; nothing else in print.cxx changes
        after = "\n".join(line[1:] for line in sections(PATCH)[PRINT] if line[:1] in (" ", "+"))
        self.assertIn("Size aPaperSize = GetPaperSizePixel();", after)
        self.assertEqual(len([line for line in sections(PATCH)[PRINT] if line.startswith("@@")]), 2)

    def test_hst_owned_files_and_cppunit(self):
        for path in (HEADER, TEST, MAKEFILE):
            self.assertIn("LicenseRef-HST-Proprietary", added(PATCH, path))
        self.assertIn("CppunitTest_vcl_hst_print_paper", added(PATCH, "vcl/Module_vcl.mk"))
        self.assertIn("vcl/qa/cppunit/hst/printpaper", added(PATCH, MAKEFILE))
        self.assertGreaterEqual(added(PATCH, TEST).count("CPPUNIT_TEST("), 7)


if __name__ == "__main__":
    unittest.main()
