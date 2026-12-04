# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Test source contracts, actual archives and rejection of unsafe/tampered output."""
import copy
import importlib.util
import os
import re
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts"))
from templates.catalog import load, official, safe_formula, validate
from templates.official import _vietnamese, check_official_archive, normalize, slug
from templates.odf import NS, package, q, read_json, xml
from templates.runtime_checks import fixture_copy
from templates.validation import check_archive


def script(name):
    spec = importlib.util.spec_from_file_location(name, BASE / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TemplatesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="hst-template-unit-")
        cls.directory = Path(cls.temp.name)
        cls.catalog_path = BASE / "templates/catalog.json"
        cls.generator, cls.checker = script("generate-templates"), script("check-templates")
        cls.catalog, cls.sources = load(cls.catalog_path)
        cls.rules = read_json(BASE / "data/vietnamese/nd30.json")
        with patch.dict(os.environ, SOURCE_DATE_EPOCH="1767225600"):
            cls.generator.generate(cls.directory / "first", cls.catalog_path)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_all_archives_and_catalog(self):
        manifest = self.checker.check(self.directory / "first", self.catalog_path)
        self.assertEqual(len(manifest["templates"]), len(self.catalog["templates"]))

    def test_rebuilds_are_byte_identical_and_epoch_controls_metadata(self):
        with patch.dict(os.environ, SOURCE_DATE_EPOCH="1767225600"):
            self.generator.generate(self.directory / "second", self.catalog_path)
        files = [p for p in (self.directory / "first").rglob("*") if p.is_file()]
        self.assertEqual(len(files), 2 * (len(self.catalog["templates"]) + len(self.catalog["official"])) + 1)
        for path in files:
            self.assertEqual(path.read_bytes(), (self.directory / "second" / path.relative_to(self.directory / "first")).read_bytes())
        with patch.dict(os.environ, SOURCE_DATE_EPOCH="1767312000"):
            self.generator.generate(self.directory / "later", self.catalog_path)
        with ZipFile(self.directory / "later/writer/cong-van.ott") as archive:
            self.assertIn(b"2026-01-02T00:00:00Z", archive.read("meta.xml"))
            self.assertEqual(archive.getinfo("mimetype").date_time, (2026, 1, 2, 0, 0, 0))

    def test_schema_rejects_unknown_fields_missing_layouts_and_decomposed_text(self):
        schema = read_json(BASE / "templates/schema.json")
        for mutate in [lambda d: d.update(unknown=True), lambda d: d.pop("documentType"),
                       lambda d: d.update(paragraphs=["Tie\u0302\u0301ng Vie\u0323\u0302t"])]:
            bad = copy.deepcopy(self.sources["cong-van"])
            mutate(bad)
            with self.assertRaises(ValueError):
                validate(bad, schema, schema)

    def test_external_formulas_rejected(self):
        for value in ['WEBSERVICE("https://example.invalid")', 'DDE("x";"y";"z")',
                      'HYPERLINK("file:///etc/passwd")', "['other.ods'#Sheet.A1]", "[.Z999]"]:
            with self.assertRaises(ValueError):
                safe_formula(value)
        safe_formula('IF([.B5]>0;SUM([.C5:.F5]);0)')

    def test_tampered_archives_rejected(self):
        entry = self.catalog["templates"][0]
        original = self.directory / "first" / entry["output"]
        with ZipFile(original) as archive:
            mime = archive.read("mimetype").decode()
            parts = {n: archive.read(n) for n in archive.namelist() if n not in {"mimetype", "META-INF/manifest.xml"}}
        for tag, attrs in [("office:scripts", {}), ("text:a", {q("xlink:href"): "https://example.invalid"})]:
            root = ET.fromstring(parts["content.xml"])
            ET.SubElement(root, q(tag), attrs)
            changed = {**parts, "content.xml": xml(root)}
            target = self.directory / "tampered.ott"
            package(target, mime, changed)
            with self.assertRaises(ValueError):
                check_archive(target, entry, self.sources[entry["id"]], self.rules)
        target = self.directory / "macro.ott"
        package(target, mime, {**parts, "Basic/script.xml": b"<macro/>"})
        with self.assertRaises(ValueError):
            check_archive(target, entry, self.sources[entry["id"]], self.rules)

    def test_fixture_edits_preserve_formulas_and_original_template(self):
        original = self.directory / "first/sheets/thu-chi.ots"
        before = original.read_bytes()
        changed = self.directory / "fixture.ots"
        fixture_copy(original, changed, inputs={"A5": {"date": "2026-01-01"}, "C5": 1000000})
        self.assertEqual(before, original.read_bytes())
        with ZipFile(changed) as archive:
            content = archive.read("content.xml")
            root = ET.fromstring(content)
            self.assertIn(b'xmlns:of=', content)
            self.assertIsNotNone(root.find(".//table:table-cell[@office:date-value='2026-01-01']", NS))
            self.assertEqual(len(root.findall(".//table:table-cell[@table:formula]", NS)), 8)
        with self.assertRaises(ValueError):
            fixture_copy(original, changed, inputs={"E5": 1})

    def test_writer_east_asian_font_is_the_text_font(self):
        # Word splits each Vietnamese letter U+1E00-U+1EFF into its own run when the East Asian
        # font differs, which makes a Word-saved .docx several times slower to open.
        for path in sorted((self.directory / "first/writer").glob("*.ott")):
            with ZipFile(path) as archive:
                styles = ET.fromstring(archive.read("styles.xml"))
            props = styles.find(".//style:default-style[@style:family='paragraph']/style:text-properties", NS)
            self.assertEqual(props.get(q("style:font-name-asian")), props.get(q("style:font-name")), path.name)

    def test_sheet_fit_width_layout_keeps_header_footer_geometry(self):
        # Regression: fit-to-width plus the empty header/footer styles LibreOffice writes on
        # save printed a blank page after template -> ods -> pdf.
        for path in sorted((self.directory / "first/sheets").glob("*.ots")):
            with ZipFile(path) as archive:
                styles = ET.fromstring(archive.read("styles.xml"))
            layout = styles.find(".//style:page-layout[@style:name='SheetPage']", NS)
            props = layout.find("style:page-layout-properties", NS)
            self.assertEqual(props.get(q("style:scale-to-X")), "1", path.name)
            with ZipFile(path) as archive:
                settings = ET.fromstring(archive.read("settings.xml"))
                body = ET.fromstring(archive.read("content.xml"))
            for cell in body.iterfind(".//table:table-cell[@table:formula]", NS):
                self.assertIsNone(cell.get(q("office:value")), path.name + ": stored result blocks recalculation")
            items = {i.get(q("config:name")): i.text for i in settings.iter(q("config:config-item"))}
            self.assertEqual((items["VerticalSplitMode"], items["VerticalSplitPosition"]), ("2", "4"), path.name)
            for part in ("header", "footer"):
                box = layout.find(f"style:{part}-style/style:header-footer-properties", NS)
                self.assertIsNotNone(box, f"{path.name}: {part} geometry missing")
                self.assertTrue(box.get(q("fo:min-height")), path.name)

    def test_number_formats_follow_frozen_contract(self):
        with ZipFile(self.directory / "first/sheets/du-toan.ots") as archive:
            styles = ET.fromstring(archive.read("styles.xml"))
        money = styles.find(".//number:currency-style", NS)
        self.assertEqual(money.get(q("number:language")), "vi")
        self.assertEqual(money.findtext("number:currency-symbol", namespaces=NS), "₫")
        self.assertEqual(money.find("number:number", NS).get(q("number:decimal-places")), "0")
        percent = styles.find(".//number:percentage-style/number:number", NS)
        self.assertEqual(percent.get(q("number:decimal-places")), "2")



class OfficialFormsTest(unittest.TestCase):
    """The BHXH forms (Quyết định 366/QĐ-BHXH), converted from the issued files by import-bhxh-forms.py."""

    @classmethod
    def setUpClass(cls):
        cls.catalog = read_json(BASE / "templates/catalog.json")
        cls.forms = official(cls.catalog)
        cls.records = read_json(BASE / "templates/bhxh/phan-loai-bhxh.json")["tep"]
        cls.temp = tempfile.TemporaryDirectory(prefix="hst-official-unit-")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_every_form_to_fill_in_is_one_template_of_its_application(self):
        packaged = [r for r in self.records if not r.get("loai_khoi_goi")]
        left_out = [r for r in self.records if r.get("loai_khoi_goi")]
        # the forms (bieu-mau) and the reminder letter Mẫu 01-ĐĐ; the instructions and the list of forms are no template
        self.assertEqual(len(self.forms), len(packaged), "33 files: 9 Văn bản, 24 Bảng tính")
        self.assertEqual(sorted({r["loai_van_ban"] for r in left_out}), ["danh-muc", "huong-dan-lap"])
        self.assertEqual(len(left_out), 24)
        self.assertTrue(all(r["ly_do_loai_khoi_goi"] for r in left_out))
        packaged_files = {p.name for p in (BASE / "templates/bhxh").glob("*.ot?")}
        self.assertEqual(packaged_files, {e["source"].split("/")[1] for e in self.forms})
        by_title = {e["title"]["vi"]: e for e in self.forms}
        for record in packaged:
            title = record["ky_hieu"].strip() + " – " + record["ten"].strip()
            with self.subTest(file=record["tep"]):
                entry = by_title[title]
                self.assertEqual(entry["module"], {"Văn bản": "writer", "Bảng tính": "sheets"}[record["ung_dung"]])
                self.assertEqual(entry["output"].rsplit(".", 1)[1], "ott" if record["dinh_dang"] == "docx" else "ots")
                self.assertIn(record["ky_hieu"].strip(), entry["keywords"])
                self.assertIn("BHXH", entry["keywords"])
        groups = {g["folder"]: g for g in self.catalog["officialGroups"]}
        counts = {g["title"]: sum(e["group"] == f for e in self.forms) for f, g in groups.items()}
        self.assertEqual(counts, {"Biểu mẫu BHXH — Đơn vị, người tham gia": 6, "Biểu mẫu BHXH — Nội bộ": 3,
                                  "Biểu mẫu BHXH — Bảng tính đơn vị, người tham gia": 5,
                                  "Biểu mẫu BHXH — Bảng tính nội bộ": 19})
        for entry in self.forms:  # a spreadsheet never sits in a group of Văn bản, nor the reverse
            self.assertEqual(groups[entry["group"]]["module"], entry["module"])

    def test_committed_files_pass_the_checks_and_keep_the_issued_content(self):
        for entry in self.forms:
            with self.subTest(form=entry["id"]):
                check_official_archive(BASE / "templates" / entry["source"], entry)
        with ZipFile(BASE / "templates/bhxh/bhxh-c21-ts.ots") as archive:
            sheets = ET.fromstring(archive.read("content.xml")).findall(".//table:table", NS)
        self.assertEqual([s.get(q("table:name")) for s in sheets], ["C21a-TS", "C21b-TS", "C21c-TS", "C21d-TS"])
        with ZipFile(BASE / "templates/bhxh/bhxh-b16-ts.ots") as archive:
            content = archive.read("content.xml").decode()
        self.assertNotIn("A Hùng", content, "hidden scratch sheets of the issuer are removed")
        with ZipFile(BASE / "templates/bhxh/bhxh-tk1-ts.ott") as archive:
            self.assertIn("TỜ KHAI", "".join(ET.fromstring(archive.read("content.xml")).itertext()).upper())
            self.assertIn("Thumbnails/thumbnail.png", archive.namelist())

    def test_tampered_or_personal_archives_rejected(self):
        entry = next(e for e in self.forms if e["id"] == "bhxh-d02-lt")
        source = BASE / "templates" / entry["source"]

        def repack(name, changes):
            """The committed file with some members replaced or added; everything else, the manifest included, kept."""
            target = Path(self.temp.name) / (slug(name) + ".ots")
            changes = {k: v.encode() if isinstance(v, str) else v for k, v in changes.items()}
            with ZipFile(source) as original, ZipFile(target, "w") as out:
                for info in original.infolist():
                    out.writestr(info, changes.pop(info.filename, original.read(info.filename)))
                for member, data in changes.items():
                    out.writestr(ZipInfo(member, info.date_time), data)
            return target

        check_official_archive(repack("unchanged", {}), entry)
        with ZipFile(source) as archive:
            meta, content = archive.read("meta.xml").decode(), archive.read("content.xml").decode()
        cell = '<table:table-cell table:formula="of:=#REF!" office:value-type="float" office:value="0"/>'
        for name, changed in [
                ("author", {"meta.xml": meta.replace("</office:meta>", "<dc:creator>Nguyễn Văn A</dc:creator></office:meta>")}),
                ("link to another workbook", {"content.xml": content.replace(
                    "<table:table-row", '<table:table-source xlink:href="file:///C:/Users/x/a.xls"/><table:table-row', 1)}),
                ("broken formula", {"content.xml": content.replace("<table:table-cell", cell + "<table:table-cell", 1)}),
                ("older manifest", {"META-INF/manifest.xml": ""}),
                ("macro", {"Basic/Standard/Module1.xml": b"<macro/>"})]:
            if name == "older manifest":
                with ZipFile(source) as archive:
                    changed = {"META-INF/manifest.xml": archive.read("META-INF/manifest.xml").decode().replace('"1.4"', '"1.3"')}
            with self.subTest(name), self.assertRaises(ValueError):
                check_official_archive(repack(name, changed), entry)

    def test_sheets_print_no_sheet_name_or_page_number(self):
        """The issued sheets have no header or footer; the "Default" page style a sheet added later gets has none
        either (it held the office's default "<sheet name>" header and "Trang N" footer)."""
        for entry in (e for e in self.forms if e["module"] == "sheets"):
            with self.subTest(form=entry["id"]), ZipFile(BASE / "templates" / entry["source"]) as archive:
                styles = ET.fromstring(archive.read("styles.xml"))
                masters = {m.get(q("style:name")): m for m in styles.iter(q("style:master-page"))}
                for part in ("header", "footer"):
                    element = masters["Default"].find("style:" + part, NS)
                    self.assertTrue(element is None or element.get(q("style:display")) == "false", part)
                header = masters["Default"].find("style:header", NS)
                self.assertTrue(header is None or header.find(".//text:sheet-name", NS) is None)
        entry = next(e for e in self.forms if e["id"] == "bhxh-d02-lt")
        source = BASE / "templates" / entry["source"]
        with ZipFile(source) as archive:
            styles = archive.read("styles.xml").decode()
        shown = '<style:header><text:p><text:sheet-name>???</text:sheet-name></text:p></style:header>'
        default = re.search(r'<style:master-page style:name="Default".*?</style:master-page>', styles, re.S).group(0)
        issued = re.search(r'<style:master-page style:name="PageStyle_5f_D02-LT".*?</style:master-page>', styles, re.S).group(0)
        for name, changed in [("Default header", default.replace('<style:header style:display="false"/>', shown)),
                              ("Default footer", re.sub(r'<style:footer style:display="false"', "<style:footer", default)),
                              ("issued sheet header", issued.replace('<style:header style:display="false"/>', shown))]:
            self.assertNotEqual(changed, default if name.startswith("Default") else issued, name)
            target = Path(self.temp.name) / (slug(name) + ".ots")
            with ZipFile(source) as original, ZipFile(target, "w") as out:
                for info in original.infolist():
                    data = original.read(info.filename)
                    if info.filename == "styles.xml":
                        data = styles.replace(default if name.startswith("Default") else issued, changed).encode()
                    out.writestr(info, data)
            with self.subTest(name), self.assertRaises(ValueError):
                check_official_archive(target, entry)

    def test_links_only_to_state_sites(self):
        letter = next(e for e in self.forms if e["id"] == "bhxh-mau-01-dd")
        with ZipFile(BASE / "templates" / letter["source"]) as archive:
            content = archive.read("content.xml").decode()
        self.assertNotIn("thuvienphapluat", content)
        self.assertIn("Luật Bảo hiểm xã hội", content)
        with ZipFile(BASE / "templates/bhxh/bhxh-mau-so-4.ott") as archive:
            self.assertIn('xlink:href="https://baohiemxahoi.gov.vn"', archive.read("content.xml").decode())
        raw, clean = Path(self.temp.name) / "letter.ott", Path(self.temp.name) / "letter-clean.ott"
        linked = content.replace("Luật Bảo hiểm xã hội", '<text:a xlink:type="simple" xlink:href="https://example.vn/luat">'
                                 '<text:span text:style-name="Internet_20_link">Luật Bảo hiểm xã hội</text:span></text:a>', 1)
        with ZipFile(BASE / "templates" / letter["source"]) as original, ZipFile(raw, "w") as out:
            for info in original.infolist():
                out.writestr(info, linked.encode() if info.filename == "content.xml" else original.read(info.filename))
        with self.assertRaises(ValueError):
            check_official_archive(raw, letter)
        normalize(raw, clean, letter, "Mẫu 01-ĐĐ")
        check_official_archive(clean, letter)
        with ZipFile(clean) as archive:
            cleaned = archive.read("content.xml").decode()
        self.assertNotIn("example.vn", cleaned)
        self.assertNotIn("Internet_20_link", cleaned.split("Luật Bảo hiểm xã hội")[0][-80:])
        self.assertIn("Luật Bảo hiểm xã hội", cleaned)

    def test_text_language_is_vietnamese(self):
        """The issued files set English, Portuguese (Brazil: TK1-TS), Afrikaans, Dutch, Swedish or no language;
        every form now spells Latin text as Vietnamese, the default paragraph or cell style included. Asian and
        complex-script languages are not Latin text and stay."""
        for entry in self.forms:
            with self.subTest(form=entry["id"]), ZipFile(BASE / "templates" / entry["source"]) as archive:
                for part in ("styles.xml", "content.xml"):
                    tree = ET.fromstring(archive.read(part))
                    languages = {(p.get(q("fo:language")), p.get(q("fo:country")))
                                 for p in tree.iter(q("style:text-properties"))}
                    self.assertLessEqual(languages, {(None, None), ("vi", "VN")}, part)
                    self.assertNotIn('style:rfc-language-tag="', archive.read(part).decode(), part)
        entry = next(e for e in self.forms if e["id"] == "bhxh-tk1-ts")
        source = BASE / "templates" / entry["source"]
        with ZipFile(source) as archive:
            styles = archive.read("styles.xml").decode()
        default = re.search(r'<style:default-style style:family="paragraph">.*?</style:default-style>',
                            styles, re.S).group(0)
        self.assertIn('fo:language="vi" fo:country="VN"', default)
        for name, changed in [("Portuguese default", styles.replace(default, default.replace(
                                  'fo:language="vi" fo:country="VN"', 'fo:language="pt" fo:country="BR"'))),
                              ("no default language", styles.replace(default, default.replace(
                                  ' fo:language="vi" fo:country="VN"', "")))]:
            target = Path(self.temp.name) / (slug(name) + ".ott")
            with ZipFile(source) as original, ZipFile(target, "w") as out:
                for info in original.infolist():
                    data = changed.encode() if info.filename == "styles.xml" else original.read(info.filename)
                    out.writestr(info, data)
            with self.subTest(name), self.assertRaises(ValueError):
                check_official_archive(target, entry)
            if name == "Portuguese default":  # what the import's repackaging makes of it
                clean = Path(self.temp.name) / "tk1-clean.ott"
                normalize(target, clean, entry, "TK1-TS")
                check_official_archive(clean, entry)
                with ZipFile(clean) as archive:
                    self.assertEqual(archive.read("styles.xml"), styles.encode())
        props = ('<style:text-properties style:font-name=".VnTime" fo:font-size="12pt" style:rfc-language-tag="x-none" '
                 'fo:font-weight="bold" style:rfc-language-tag-asian="x-none" style:language-complex="ar"/>')
        self.assertEqual(_vietnamese(props.encode()).decode(),
                         '<style:text-properties style:font-name=".VnTime" fo:font-size="12pt" fo:font-weight="bold" '
                         'style:rfc-language-tag-asian="x-none" style:language-complex="ar" '
                         'fo:language="vi" fo:country="VN"/>')

    def test_no_blank_page_before_a_page_break(self):
        """TK1-TS printed a blank page 2: after the table of page 1 came an empty paragraph and Word's page-break
        paragraph, which HST could not fit on page 1, and the instructions start a new page. The import drops empty
        paragraphs right before a paragraph that starts a page; the checker rejects them."""
        entry = next(e for e in self.forms if e["id"] == "bhxh-tk1-ts")
        source = BASE / "templates" / entry["source"]
        with ZipFile(source) as archive:
            content = archive.read("content.xml").decode()
        self.assertRegex(content, r'</table:table><text:p text:style-name="P\d+"[^>]*><text:span [^>]*>HƯỚNG DẪN LẬP')
        self.assertIn("TỜ KHAI", "".join(ET.fromstring(content).itertext()).upper())
        start = re.search(r'<text:p text:style-name="P\d+"[^>]*><text:span [^>]*>HƯỚNG DẪN LẬP', content).start()
        target = Path(self.temp.name) / "tk1-blank.ott"
        with ZipFile(source) as original, ZipFile(target, "w") as out:
            for info in original.infolist():
                data = original.read(info.filename)
                if info.filename == "content.xml":
                    data = (content[:start] + '<text:p text:style-name="Standard"/>' + content[start:]).encode()
                out.writestr(info, data)
        with self.assertRaises(ValueError):
            check_official_archive(target, entry)

    def test_import_drops_only_empty_paragraphs_at_a_page_break(self):
        importer = script("templates/import-bhxh-forms")

        class Item:
            def __init__(self, text="", kind="Paragraph", page=False, portions=("Text",)):
                self.String, self.kind, self.PageDescName, self.portions = text, kind, "", list(portions)
                self.BreakType = type("Break", (), {"value": "PAGE_BEFORE" if page else "NONE"})()
                self.disposed = False

            def supportsService(self, name):
                return name == "com.sun.star.text." + self.kind

            def createEnumeration(self):
                return Enumeration([type("Portion", (), {"TextPortionType": t})() for t in self.portions])

            def dispose(self):
                self.disposed = True

        class Enumeration:
            def __init__(self, items):
                self.items = list(items)

            def hasMoreElements(self):
                return bool(self.items)

            def nextElement(self):
                return self.items.pop(0)

        items = [Item("TỜ KHAI"), Item(kind="TextTable"), Item(), Item(portions=("SoftPageBreak",)),
                 Item("HƯỚNG DẪN LẬP", page=True), Item(), Item(kind="TextTable"), Item(portions=("Frame",)),
                 Item(page=True), Item("cuối")]
        doc = type("Doc", (), {"Text": type("Text", (), {"createEnumeration": lambda self: Enumeration(items)})()})()
        log = []
        importer.drop_blank_before_page_breaks(doc, log)
        self.assertEqual([i.disposed for i in items],
                         [False, False, True, True, False, False, False, False, False, False])
        self.assertEqual(log, ["bỏ 2 đoạn trống ngay trước ngắt trang (in ra thành trang trắng)"])

    def test_normalize_drops_unused_names_printer_and_people(self):
        entry = next(e for e in self.forms if e["module"] == "sheets")
        content = ('<?xml version="1.0" encoding="UTF-8"?><office:document-content office:version="1.3" xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
                   'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" xmlns:of="urn:oasis:names:tc:opendocument:xmlns:of:1.2">'
                   '<office:body><office:spreadsheet><table:table table:name="A"><table:table-row>'
                   '<table:table-cell table:formula="of:=SUM(Tong)"/></table:table-row></table:table>'
                   '<table:named-expressions><table:named-range table:name="Tong" table:base-cell-address="$A.$A$1" table:cell-range-address="$A.$A$1"/>'
                   '<table:named-expression table:name="Rac" table:base-cell-address="$A.$A$1" table:expression="[\'file://Pc22/d/Tam.xls\'#\'x\'.#REF!]"/>'
                   '</table:named-expressions></office:spreadsheet></office:body></office:document-content>')
        settings = ('<?xml version="1.0" encoding="UTF-8"?><office:document-settings xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
                    'xmlns:config="urn:oasis:names:tc:opendocument:xmlns:config:1.0"><office:settings><config:config-item-set config:name="ooo:configuration-settings">'
                    '<config:config-item config:name="PrinterName" config:type="string">Phong Thu HP</config:config-item>'
                    '<config:config-item config:name="LoadReadonly" config:type="boolean">false</config:config-item>'
                    '</config:config-item-set></office:settings></office:document-settings>')
        styles = ('<office:document-styles office:version="1.3" xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
                  'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
                  'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"><office:styles>'
                  '<style:default-style style:family="table-cell"><style:text-properties fo:font-size="10pt" '
                  'fo:language="en" fo:country="US" style:language-asian="zh"/></style:default-style></office:styles>'
                  '<office:master-styles>'
                  '<style:master-page style:name="Default"><style:header style:display="false"/>'
                  '<style:footer style:display="false"/></style:master-page></office:master-styles></office:document-styles>')
        raw, target = Path(self.temp.name) / "raw.ots", Path(self.temp.name) / "clean.ots"
        package(raw, "application/vnd.oasis.opendocument.spreadsheet-template",
                {"content.xml": content.encode(), "styles.xml": styles.encode(),
                 "settings.xml": settings.encode(), "meta.xml": b"<x/>", "Configurations2/accelerator/current.xml": b""})
        normalize(raw, target, entry, "X")
        check_official_archive(target, entry)
        with ZipFile(target) as archive:
            cleaned = archive.read("content.xml").decode()
            self.assertIn('table:name="Tong"', cleaned)
            self.assertNotIn("Rac", cleaned)
            self.assertNotIn("Phong Thu HP", archive.read("settings.xml").decode())
            self.assertIn("LoadReadonly", archive.read("settings.xml").decode())
            self.assertIn('fo:font-size="10pt" style:language-asian="zh" fo:language="vi" fo:country="VN"/>',
                          archive.read("styles.xml").decode())
            self.assertFalse(any(n.startswith("Configurations2/") for n in archive.namelist()))
            with patch.dict(os.environ, SOURCE_DATE_EPOCH="1767225600"):
                normalize(raw, Path(self.temp.name) / "again.ots", entry, "X")
            self.assertEqual(target.read_bytes(), (Path(self.temp.name) / "again.ots").read_bytes())

    def test_extension_ships_each_group_under_its_name(self):
        package_files = script("extension_package_files")
        shipped = {folder: title for _m, folder, title in package_files.official_template_groups()}
        self.assertEqual(shipped, {"hst-" + g["folder"]: g["title"] for g in self.catalog["officialGroups"]})
        self.assertTrue(all(title.startswith("Biểu mẫu BHXH — ") for title in shipped.values()))


if __name__ == "__main__":
    unittest.main()
