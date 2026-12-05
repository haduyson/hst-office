# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Draw names its Page tab button "Trang mới" (hst-draw-new-page-label.patch); HST Slides keeps "Trang chiếu mới".

Draw and Slides share the label of .uno:InsertPage, which the Slides ribbon design sets to "Trang chiếu mới". The
patch gives Draw's button its own ribbon label and tooltip title, and Draw's Insert > Link tooltip its own sentence
(another page, not another slide). Offline checks of the patch text, the overrides and the ribbon data."""
import json
import os
import unittest

from _paths import ROOT
from patch_sections import added, po_entries, removed, sections

PATCH = "hst-draw-new-page-label.patch"
DRAW_UI = "sd/uiconfig/sdraw/ui/notebookbar.ui"
SD_PO = "translations/source/vi/sd/messages.po"
INSERT_PAGE_LABEL = ("DrawImpressCommands.xcu\\n..DrawImpressCommands.UserInterface.Commands..uno:InsertPage"
                     "\\nLabel\\nvalue.text")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


def overrides():
    """{(file, msgctxt, msgid): msgstr} of l10n/vi-overrides.jsonl."""
    rows = [json.loads(line) for line in read("l10n", "vi-overrides.jsonl").splitlines() if line.strip()]
    return {(row["file"], row["msgctxt"], row["msgid"]): row["msgstr"] for row in rows}


class DrawNewPageLabelPatch(unittest.TestCase):
    def test_appended_to_series(self):
        names = [n.strip() for n in read("patches", "libreoffice", "series").splitlines()
                 if n.strip() and not n.startswith("#")]
        self.assertIn(PATCH, names)
        self.assertGreater(names.index(PATCH), names.index("hst-ribbon-v3-ui.patch"))
        self.assertGreater(names.index(PATCH), names.index("hst-ribbon-mockup-draw.patch"))

    def test_touches_draw_only(self):
        self.assertEqual(set(sections(PATCH)), {DRAW_UI, SD_PO})

    def test_new_page_button_label_and_tooltip(self):
        ui = added(PATCH, DRAW_UI)
        self.assertIn('<property name="hst-ribbon-label" translatable="yes" context="TabbedDraw|hstRibbonLabel">'
                      'New Page</property>', ui)
        self.assertIn('<property name="tooltip-text" translatable="yes" context="TabbedDraw|hstRibbonLabel">'
                      'New Page</property>', ui)
        # the properties belong to the Page tab's InsertPage button (context of the hunk)
        hunk = "\n".join(sections(PATCH)[DRAW_UI])
        block = hunk[hunk.index(".uno:InsertPage"):]
        self.assertLess(block.index("New Page</property>"), block.index("</object>"))

    def test_link_sentence_says_page(self):
        self.assertIn("another slide.", removed(PATCH, DRAW_UI))
        self.assertIn('context="TabbedDraw|hstRibbonDescription">Link to a web page, a file or another page.',
                      added(PATCH, DRAW_UI))

    def test_vietnamese_strings(self):
        # the patch adds empty entries; l10n/vi-overrides.jsonl fills them at build time
        entries = po_entries(added(PATCH, SD_PO))
        self.assertEqual(entries, {
            "TabbedDraw|hstRibbonLabel": ("New Page", ""),
            "TabbedDraw|hstRibbonDescription": ("Link to a web page, a file or another page.", "")})
        table = overrides()
        vi = {msgctxt: table[("sd/messages.po", msgctxt, msgid)] for msgctxt, (msgid, _) in entries.items()}
        self.assertEqual(vi, {"TabbedDraw|hstRibbonLabel": "Trang mới",
                              "TabbedDraw|hstRibbonDescription": "Liên kết tới trang web, tệp hoặc trang khác."})
        self.assertNotIn("trang chiếu", " ".join(vi.values()).lower())

    def test_slides_keep_new_slide(self):
        # the shared command label is Draw's "Trang mới" (1.0.6); Slides shows .uno:InsertSlide's label for it
        # (hst-slides-insert-page-label.patch) and its ribbon buttons carry their own label
        table = overrides()
        self.assertEqual(table[("officecfg/registry/data/org/openoffice/Office/UI.po", INSERT_PAGE_LABEL,
                                "New Page")], "Trang mới")
        slides = read("patches", "libreoffice", "hst-ribbon-ux-impress-draw.patch")
        self.assertIn('msgctxt "TabbedImpress|hstRibbonLabel"\n+msgid "New Slide"\n+msgstr "Trang chiếu mới"', slides)

    def test_design_names_it_trang_moi(self):
        data = json.loads(read("data", "ribbon", "ribbon-v3.json"))
        labels = {}
        for app in data["apps"]:
            for tab in app["tabs"]:
                for group in tab["groups"]:
                    for item in group["items"]:
                        if item["k"] == "InsertPage":
                            labels.setdefault(app["id"], set()).add(item["t"])
        self.assertEqual(labels["draw"], {"Trang mới"})
        self.assertEqual(labels["slides"], {"Trang chiếu mới"})


if __name__ == "__main__":
    unittest.main()
