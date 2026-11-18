# SPDX-License-Identifier: AGPL-3.0-only
"""Ribbon buttons and groups at the legacy mockup patch geometry:
vcl/inc/HstRibbonGeometry.hxx (new) and vcl/inc/HstRibbonGrid.hxx (as hst-ribbon-adaptive-grid.patch creates it,
then this patch) compiled with a driver, and the wiring into ToolBox, the ladder and the ribbon paint.

These patch-structure checks are not runtime evidence for the v3 acceptance rules;
those pure rules are exercised in test_ribbon_mockup_expected.py and require real
collector measurements before a runtime run can pass.
"""
import os
import shutil
import subprocess
import tempfile
import unittest

from patch_sections import added, sections

PATCH = "hst-ribbon-mockup-geometry.patch"
GRID = "vcl/inc/HstRibbonGrid.hxx"
GEOMETRY = "vcl/inc/HstRibbonGeometry.hxx"

DRIVER = r"""
#include "HstRibbonGrid.hxx"
#include <cstdio>
using namespace hst::ribbon;
using namespace hst::ribbon::geometry;
static int failures = 0;
#define CHECK(x) do { if (!(x)) { std::printf("FAIL %d %s\n", __LINE__, #x); ++failures; } } while (0)
int main()
{
    // labels split as the mockup's twoLines(): Dán, Cỡ chữ stay; Sao chép | định dạng; Chèn chú | thích
    CHECK(firstLineWords({ 3 }) == 1 && firstLineWords({ 2, 3 }) == 2);
    CHECK(firstLineWords({ 3, 4, 4, 4 }) == 2 && firstLineWords({ 4, 3, 5 }) == 2);
    CHECK(firstLineWords({ 2, 3 }, true) == 1 && firstLineWords({}) == 0);
    CHECK(LABEL_WRAP == 72 && GROUP_PADDING == 6 && COLUMN_GAP == 4);
    // a large button: at least 76 high and 52 wide; 24 px icon centred in the 32 px slot, label starts at y=34
    LargeButton l = largeButton(24, 30, 0, true, 17, 1.0);
    CHECK(l.height == 76 && l.width == 52 && l.iconY == 4 && l.textY == 34 && l.linePitch == 17 && l.arrowWidth == 7);
    l = largeButton(24, 50, 56, true, 17, 1.0);
    CHECK(l.arrowWidth == 10 && l.width == 56 + 10 + 8);
    CHECK(l.textY + 2 * l.linePitch <= l.height);
    l = largeButton(36, 75, 80, false, 25, 1.5);
    CHECK(l.height == 114 && l.iconY == 6 && l.textY == 51 && l.textY + 2 * l.linePitch <= l.height - 6);
    // Paste's 32 px icon: the same label line as a 24 px icon, the icon on the same centre
    LargeButton p = largeButton(32, 30, 0, true, 17, 1.0);
    CHECK(p.textY == 34 && p.iconY == 0);
    // native font height drives the cell instead of clipping the second label line
    l = largeButton(24, 30, 40, false, 24, 1.0);
    CHECK(l.height == 86 && l.iconY == 4 && l.textY == 34 && l.textY + 2 * 24 == l.height - 4);
    // medium: 4 + icon + 4 + label + 4; small: 24; split: + 10
    // the icon at (4, 4) whether the button has a label or not: an icon-only button is 4 + 16 + 4
    CHECK(smallButtonWidth(16, 40, false, 1.0) == 68 && smallButtonWidth(16, 0, false, 1.0) == 24);
    CHECK(smallButtonWidth(16, 0, true, 1.0) == 34 && smallButtonWidth(24, 0, false, 1.5) == 36);
    // folded: 98 high, the name's last line 4 px over the bottom
    FoldedButton f = foldedButton(24, 20, 20, 1, 17, 1.0);
    CHECK(f.height == 98 && f.width == 48 && f.iconY == 6 && f.textY == 98 - 4 - 17 && f.arrowWidth == 11);
    CHECK(foldedButton(24, 80, 60, 2, 17, 1.0).width == 80 + 12 && foldedButton(24, 80, 60, 2, 17, 1.0).textY == 60);
    // balanced 3-row grids never leave a one-item final column
    std::vector<GridItem> items(4, GridItem{ 30, 24 });
    GridLayout g = gridLayout(items, 3, 24, 2, 2, 7);
    CHECK(GROUP_PADDING + g.cells[0].y == 6 && GROUP_PADDING + g.cells[1].y == 32);
    CHECK(g.cells[1].y == 26 && g.cells[2].x == 32 && g.cells[2].y == 0 && g.cells[3].y == 26 && g.width == 62);
    items.assign(5, GridItem{ 30, 24 });
    g = gridLayout(items, 3, 24, 2, 2, 7);
    CHECK(g.cells[2].x == 0 && GROUP_PADDING + g.cells[2].y == 58
          && g.cells[3].x == 32 && g.cells[4].y == 26);
    items.assign(7, GridItem{ 30, 24 });
    g = gridLayout(items, 3, 24, 2, 2, 7);
    CHECK(g.cells[2].y == 52 && g.cells[3].x == 32 && g.cells[4].y == 26);
    CHECK(g.cells[5].x == 64 && g.cells[5].y == 0 && g.cells[6].y == 26 && g.width == 94);
    items.assign(10, GridItem{ 30, 24 });
    g = gridLayout(items, 3, 24, 2, 2, 7);
    CHECK(g.cells[2].y == 52 && g.cells[3].x == 32 && g.cells[5].y == 52);
    CHECK(g.cells[6].x == 64 && g.cells[7].y == 26 && g.cells[8].x == 96 && g.cells[9].y == 26 && g.width == 126);
    // runs between separators are balanced on their own: 2 | 4 -> one column of 2, two of 2
    items = { { 30, 24 }, { 30, 24 }, { 0, 0, true }, { 30, 24 }, { 30, 24 }, { 30, 24 }, { 30, 24 } };
    g = gridLayout(items, 3, 24, 2, 2, 7);
    CHECK(g.cells[1].y == 26 && g.cells[4].y == 26 && g.cells[5].y == 0 && g.cells[5].x > g.cells[3].x);
    // a group authored with three rows: its caption in row 3, three large buttons 3 rows high stack in a column
    std::vector<GroupCell> cells{ { 0, 3, 4, 1, false, true }, { 0, 0, 1, 3, true }, { 1, 0, 1, 3, true },
                                  { 2, 0, 1, 3, true }, { 3, 0, 1, 1 }, { 3, 1, 1, 1 }, { 3, 2, 1, 1 },
                                  { 4, 0, 1, 4 } };
    CHECK(contentRows(cells) == 3);
    CHECK(stackGroup(cells));
    CHECK(cells[1].left == 0 && cells[2].top == 1 && cells[3].top == 2 && cells[3].left == 0);
    CHECK(cells[4].left == 1 && cells[6].top == 2 && cells[7].left == 2 && cells[7].height == 4);
    CHECK(cells[0].top == 3 && cells[0].width == 2);
    // stackGroup uses the same balancing rule: 4=2+2, 7=3+2+2, 10=3+3+2+2
    for (int count : { 4, 7, 10 })
    {
        std::vector<GroupCell> balanced;
        balanced.push_back(GroupCell{ 0, 3, count, 1, false, true });
        for (int i = 0; i < count; ++i)
            balanced.push_back(GroupCell{ i, 0, 1, 3, true });
        CHECK(stackGroup(balanced));
        std::vector<int> columnCounts;
        for (int i = 1; i <= count; ++i)
        {
            if (balanced[i].left >= static_cast<int>(columnCounts.size()))
                columnCounts.resize(balanced[i].left + 1);
            ++columnCounts[balanced[i].left];
        }
        if (count == 4)
            CHECK(columnCounts == std::vector<int>({ 2, 2 }));
        else if (count == 7)
            CHECK(columnCounts == std::vector<int>({ 3, 2, 2 }));
        else
            CHECK(columnCounts == std::vector<int>({ 3, 3, 2, 2 }));
    }
    std::printf("checks done, %d failure(s)\n", failures);
    return failures ? 1 : 0;
}
"""


def new_file(name, path):
    return "\n".join(line[1:] for line in sections(name)[path] if line.startswith("+")) + "\n"


def hunks(name, path):
    """The unified diff of one file of a patch, as `patch` reads it."""
    return f"--- a/{path}\n+++ b/{path}\n" + "\n".join(sections(name)[path]) + "\n"


class MockupGeometry(unittest.TestCase):
    @unittest.skipUnless(shutil.which("g++") and shutil.which("patch"), "no C++ compiler or patch")
    def test_geometry_and_grid(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, path in (("hst-ribbon-adaptive-grid.patch", GRID), (PATCH, GEOMETRY)):
                with open(os.path.join(tmp, os.path.basename(path)), "w", encoding="utf-8") as handle:
                    handle.write(new_file(name, path))
            with open(os.path.join(tmp, "grid.diff"), "w", encoding="utf-8") as handle:
                handle.write(hunks(PATCH, GRID))
            subprocess.run(["patch", "-s", os.path.join(tmp, "HstRibbonGrid.hxx"), os.path.join(tmp, "grid.diff")],
                           check=True)
            with open(os.path.join(tmp, "driver.cxx"), "w", encoding="utf-8") as handle:
                handle.write(DRIVER)
            exe = os.path.join(tmp, "driver")
            subprocess.run(["g++", "-std=c++17", "-Wall", "-o", exe, os.path.join(tmp, "driver.cxx")], check=True)
            run = subprocess.run([exe], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout)

    def test_toolbox_draws_ribbon_buttons_at_the_geometry(self):
        toolbox = added(PATCH, "vcl/source/window/toolbox.cxx")
        self.assertIn("if (!rData.mbHstOwnerDraw || !bHorz || !bImage || rItem.mpWindow", toolbox)
        self.assertIn("hst::ribbon::geometry::firstLineWords(aWords, bTooWide)", toolbox)
        self.assertIn("item.maItemSize = item.maContentSize = Size( aLarge.width, aLarge.height );", toolbox)
        self.assertIn("&& ( meTextPosition == ToolBoxTextPosition::Right ) && !mpData->mbHstOwnerDraw )", toolbox)
        self.assertIn("nImageOffY = pItem->maRect.Top() + aHstLarge.iconY;", toolbox)
        # a ribbon toolbox's rows are as high as its buttons and visible item windows, not a native combo box
        self.assertIn("if ( mpData->mbHstOwnerDraw )\n        mnWinHeight = 0;", toolbox)
        # the icon of a medium and of a small button at the same (4, 4)
        self.assertIn(": hst::ribbon::geometry::px(hst::ribbon::geometry::SMALL_PAD, fHstScale));", toolbox)

    def test_ladder_places_menu_buttons_and_frames_groups(self):
        ladder = added(PATCH, "vcl/source/control/HstRibbonLadder.cxx")
        self.assertIn("aLarge.textY - geometry::imageTextGap(rButton.GetTextHeight()) - aImage.Height() - nInner", ladder)
        self.assertIn("placeLargeMenuButton(rButton, rLabel, bLarge);", ladder)
        self.assertIn("normaliseGroupFrame(*pGrid, aChildren, aCells, pLayout && pLayout->packed ? 0 : geometry::COLUMN_GAP);", ladder)
        self.assertIn("aCells[i].caption = aCells[i].top >= 2 && aCells[i].top == nBottom", ladder)
        self.assertIn("aCells[i].height == nContentRows && !keepsLarge(*aChildren[i]);", ladder)
        # the alternative layout of Writer's Paragraph at the small size, and its hidden boxes kept in the key
        self.assertIn('{ u"gdHomeParagraph", GroupSmall, 3, 4,', ladder)
        self.assertIn("rToolBox.IsVisible() || hiddenByLayout().count(&rToolBox)", ladder)

    def test_writer_style_gallery_is_shown_at_every_size(self):
        # Writer's Styles gallery shares Sheets' id bxHomeStylesPreview but has no Cell Styles button: the per-size
        # visibility applies only where both are in the group, so Writer keeps 6/4/3 tiles at L/M/S
        ladder = added(PATCH, "vcl/source/control/HstRibbonLadder.cxx")
        self.assertIn('{ u"bxHomeStylesPreview", u"btnHomeHstCellStyles", 1 << GroupLarge },', ladder)
        self.assertIn("if (hasId(rWindow, rShown.id) && hasSibling(rWindow, rShown.sibling))", ladder)
        writer = os.path.join(os.path.dirname(__file__), "..", "..", "patches", "libreoffice",
                              "hst-ribbon-mockup-writer.patch")
        if os.path.exists(writer):
            with open(writer, encoding="utf-8") as handle:
                self.assertNotIn("btnHomeHstCellStyles", handle.read())

    def test_file_button_is_24_px_centred(self):
        self.assertIn("inline constexpr tools::Long FILE_BUTTON_HEIGHT = 24;", added(PATCH, "include/vcl/HstRibbonPaint.hxx"))
        paint = added(PATCH, "vcl/source/control/HstRibbonPaint.cxx")
        self.assertIn("rItem.Top() + (rItem.GetHeight() - nHeight) / 2", paint)

    def test_only_the_caption_row_expands(self):
        ladder = added(PATCH, "vcl/source/control/HstRibbonLadder.cxx")
        self.assertIn("setIfChanged<bool>(rChild.get_vexpand(), false", ladder)
        self.assertIn("eSize == ToolBoxButtonSize::Size32", ladder)

    def test_dialog_launcher_on_the_caption_line(self):
        ladder = added(PATCH, "vcl/source/control/HstRibbonLadder.cxx")
        self.assertIn("pLauncher->HstSetLauncher(true);", ladder)
        self.assertIn("(holdsCaption(*aChildren[i]) || (pLauncher && commandCount(*pLauncher) == 1))", ladder)
        toolbox = added(PATCH, "vcl/source/window/toolbox.cxx")
        self.assertIn("hst::ribbon::geometry::px( hst::ribbon::geometry::CAPTION_ROW, fHstScale ) );", toolbox)

    def test_writer_paragraph_small_is_packed(self):
        ladder = added(PATCH, "vcl/source/control/HstRibbonLadder.cxx")
        self.assertIn('{ u"bxHomeList", 0, 0, 3 }, { u"bxHomeMarks", 3, 0, 1 },', ladder)
        self.assertIn('{ u"bxHomeShading", 2, 2, 2, 1, false, true },', ladder)
        self.assertIn("pLayout && pLayout->packed ? 0 : geometry::COLUMN_GAP", ladder)
        self.assertIn("packedByLayout().erase(rEvent.GetWindow());", ladder)

    def test_icon_dump_is_opt_in(self):
        toolbox = added(PATCH, "vcl/source/window/toolbox.cxx")
        self.assertIn('const char* pPath = std::getenv("HST_RIBBON_DUMP_ICONS");', toolbox)
        self.assertIn("if ( eHst != HstKind::None )\n            ImplHstDumpIcon(", toolbox)

    def test_menu_buttons_use_the_tool_font(self):
        ladder = added(PATCH, "vcl/source/control/HstRibbonLadder.cxx")
        self.assertIn("rButton.SetControlFont(rToolFont);", ladder)

    def test_folded_button_contract(self):
        header = added(PATCH, "include/vcl/HstRibbonPaint.hxx")
        self.assertIn("VCL_DLLPUBLIC Size FoldedButtonSize(const OutputDevice& rDev", header)
        self.assertIn("VCL_DLLPUBLIC void DrawFoldedButton(vcl::RenderContext& rDev", header)

    def test_series_order(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "..", "patches", "libreoffice", "series"),
                  encoding="utf-8") as handle:
            series = [line.strip() for line in handle if line.strip() and not line.startswith("#")]
        self.assertLess(series.index("hst-ribbon-large-menu-labels.patch"), series.index(PATCH))
        self.assertLess(series.index("hst-ribbon-adaptive-grid.patch"), series.index(PATCH))


if __name__ == "__main__":
    unittest.main()
