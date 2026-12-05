# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""B09-TS prints no blank page 3, B02-TS and B01-TS no extra pages of cut-off columns, through the print setup only."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from zipfile import ZipFile
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts"))
from templates import bhxh_print  # noqa: E402
from templates.official import check_official_archive, normalize  # noqa: E402
from templates.odf import q  # noqa: E402

B09, B02 = BASE / "templates/bhxh/bhxh-b09-ts.ots", BASE / "templates/bhxh/bhxh-b02-ts.ots"
B01 = BASE / "templates/bhxh/bhxh-b01-ts.ots"
# the issued paper, orientation, left margin and scale of the fitted forms
ISSUED = {B02: ("42cm", "landscape", "0.508cm", "50%"), B01: ("21.001cm", "portrait", "1.035cm", "90%")}


def parts(path):
    with ZipFile(path) as archive:
        return archive.read("styles.xml"), archive.read("content.xml")


def entry(ident):
    catalog = json.loads((BASE / "templates/catalog.json").read_text(encoding="utf-8"))
    return next(e for e in catalog["official"] if e["id"] == ident)


def unfixed_b09(content):
    """content.xml as issued: rows 33-34 of B09b-TS visible (the two collapse marks the fix added removed)."""
    text = content.decode("utf-8")
    start = text.index('<table:table table:name="Mẫu B09b-TS"')
    rows = [m for m in re.finditer(r"<table:table-row\b[^>]*>", text[start:])][32:34]
    for match in reversed(rows):
        tag = match.group(0).replace(' table:visibility="collapse"', "")
        text = text[:start + match.start()] + tag + text[start + match.end():]
    return text.encode("utf-8")


def unfixed_b02(styles, scale="50%"):
    return styles.replace(b'style:scale-to-X="1"', b'style:scale-to="%s"' % scale.encode())


class BhxhPrintPagesTest(unittest.TestCase):
    def test_b09_hides_only_the_two_empty_rows_above_the_hidden_list(self):
        styles, content = parts(B09)
        bhxh_print.check("bhxh-b09-ts", ET.fromstring(styles), ET.fromstring(content))
        table = next(t for t in ET.fromstring(content).iter(q("table:table"))
                     if t.get(q("table:name")) == "Mẫu B09b-TS")
        rows, number = {}, 1
        for row in table.iter(q("table:table-row")):
            count = int(row.get(q("table:number-rows-repeated"), "1"))
            for n in range(number, number + count):
                rows[n] = row
            number += count
            if number > 50:
                break
        visible = [n for n in range(1, 48) if rows[n].get(q("table:visibility")) != "collapse"]
        # rows 1-32 (the form and its signatures) stay visible; 33-34 hold nothing
        self.assertEqual(visible, list(range(1, 33)))
        for n in (33, 34):
            self.assertEqual("".join(rows[n].itertext()), "")
        # the issuer's hidden list is still there, to be shown and printed
        self.assertIn("Tổng số", "".join(rows[45].itertext()))

    def test_b02_and_b01_fit_every_sheet_to_one_page_wide(self):
        for path, issued in ISSUED.items():
            styles, content = parts(path)
            root = ET.fromstring(styles)
            bhxh_print.check(path.stem, root, None)
            layout = next(p for p in root.iter(q("style:page-layout")) if p.get(q("style:name")) == "Mpm3")
            props = layout.find(q("style:page-layout-properties"))
            self.assertEqual(props.get(q("style:scale-to-X")), "1")
            self.assertIsNone(props.get(q("style:scale-to-Y")))  # as many pages tall as needed
            self.assertIsNone(props.get(q("style:scale-to")))
            # the issued paper, orientation and margins stay
            self.assertEqual((props.get(q("fo:page-width")), props.get(q("style:print-orientation")),
                              props.get(q("fo:margin-left"))), issued[:3])
            # every sheet prints with that layout
            masters = {m.get(q("style:name")): m.get(q("style:page-layout-name")) for m in root.iter(q("style:master-page"))}
            tables = {s.get(q("style:name")): s.get(q("style:master-page-name"))
                      for s in ET.fromstring(content).iter(q("style:style")) if s.get(q("style:family")) == "table"}
            for table in ET.fromstring(content).iter(q("table:table")):
                self.assertEqual(masters[tables[table.get(q("table:style-name"))]], "Mpm3")

    def test_fix_is_exactly_the_difference_and_idempotent(self):
        styles, content = parts(B09)
        self.assertEqual(bhxh_print.fix("bhxh-b09-ts", styles, unfixed_b09(content)), (styles, content))
        self.assertEqual(bhxh_print.fix("bhxh-b09-ts", styles, content), (styles, content))
        for path, issued in ISSUED.items():
            styles, content = parts(path)
            self.assertEqual(bhxh_print.fix(path.stem, unfixed_b02(styles, issued[3]), content), (styles, content))
            self.assertEqual(bhxh_print.fix(path.stem, styles, content), (styles, content))
        # other templates pass through unchanged
        other = parts(BASE / "templates/bhxh/bhxh-b16-ts.ots")
        self.assertEqual(bhxh_print.fix("bhxh-b16-ts", *other), other)

    def test_checker_rejects_the_unfixed_forms(self):
        styles, content = parts(B09)
        with self.assertRaisesRegex(ValueError, "page 3"):
            bhxh_print.check("bhxh-b09-ts", ET.fromstring(styles), ET.fromstring(unfixed_b09(content)))
        for path, issued in ISSUED.items():
            with self.assertRaisesRegex(ValueError, "one page wide"):
                bhxh_print.check(path.stem, ET.fromstring(unfixed_b02(parts(path)[0], issued[3])), None)

    def test_a_changed_issue_of_the_form_is_refused_not_guessed(self):
        styles, content = parts(B09)
        text = unfixed_b09(content).decode("utf-8")
        start = text.index('<table:table table:name="Mẫu B09b-TS"')
        row35 = [m for m in re.finditer(r"<table:table-row\b[^>]*>", text[start:])][34]
        shown = row35.group(0).replace(' table:visibility="collapse"', "")
        changed = (text[:start + row35.start()] + shown + text[start + row35.end():]).encode("utf-8")
        with self.assertRaisesRegex(ValueError, "row 35 is not hidden"):
            bhxh_print.fix("bhxh-b09-ts", styles, changed)
        with self.assertRaisesRegex(ValueError, "Mpm3"):
            bhxh_print.fix("bhxh-b02-ts", parts(B02)[0].replace(b'"Mpm3"', b'"Mpm9"'), b"")

    def test_normalize_keeps_the_fix_and_the_checker_accepts_the_files(self):
        for path, ident in ((B09, "bhxh-b09-ts"), (B02, "bhxh-b02-ts"), (B01, "bhxh-b01-ts")):
            check_official_archive(path, entry(ident))
            with ZipFile(path) as archive:
                meta = ET.fromstring(archive.read("meta.xml"))
            codes = next(e.text for e in meta.iter(q("meta:user-defined")) if e.get(q("meta:name")) == "Ký hiệu")
            with tempfile.TemporaryDirectory() as tmp:
                again = Path(tmp) / path.name
                normalize(path, again, entry(ident), codes)
                self.assertEqual(again.read_bytes(), path.read_bytes())


if __name__ == "__main__":
    unittest.main()
