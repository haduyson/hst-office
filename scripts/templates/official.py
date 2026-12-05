# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Templates converted from forms that a state agency issued (the BHXH forms of Quyết định 366/QĐ-BHXH).

Unlike the HST templates, these are not generated from JSON: scripts/templates/import-bhxh-forms.py converts the
agency's DOCX/XLSX/XLS with HST Office itself (to keep fonts, margins, tables and formulas as issued), then
`normalize` repackages each file without personal metadata. The generator copies the committed files unchanged;
`check_official_archive` is the checker's independent check of one of them.
"""
import re
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import PurePosixPath
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo
from . import bhxh_print
from .odf import EXT, MIME, NS, epoch, q

GENERATOR = "HST Office template generator"
CREATOR = "Bảo hiểm xã hội Việt Nam"
# Counts per application of the "official" list in templates/catalog.json.
OFFICIAL_COUNTS = {"writer": 9, "sheets": 24}
# What an imported package may contain besides the four ODF parts; nothing executable, no embedded fonts.
ALLOWED_MEMBER = re.compile(r"^(?:mimetype|META-INF/manifest\.xml|(?:content|styles|meta|settings)\.xml|manifest\.rdf"
                            r"|Thumbnails/thumbnail\.png|Pictures/[^/]+\.(?:png|jpe?g|gif|svg|svm|wmf|emf|bmp|tiff?)"
                            r"|ObjectReplacements/Object \d+)$")
DROPPED_MEMBER = re.compile(r"^(?:Configurations2/|layout-cache$)")
PRINTER_ITEMS = {"PrinterName", "PrinterSetup", "PrinterPaperFromSetup"}
FORBIDDEN_ELEMENTS = {"script", "scripts", "event-listener", "event-listeners", "font-face-uri", "table-source",
                      "dde-source", "dde-links", "dde-connection-decls", "section-source", "applet", "plugin"}
FORBIDDEN_FORMULA = re.compile(r"(?i)file:|https?:|\b(?:WEBSERVICE|DDE|HYPERLINK|FILTERXML|INFO|CALL|REGISTER)\s*\(|#REF!")


def slug(text):
    """ASCII id part of a Vietnamese form code: "Mẫu 01-ĐĐ" -> "mau-01-dd"."""
    text = unicodedata.normalize("NFD", text.replace("Đ", "D").replace("đ", "d"))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def _meta(entry, codes, version):
    root = ET.Element(q("office:document-meta"), {q("office:version"): version})
    meta = ET.SubElement(root, q("office:meta"))
    stamp = epoch().strftime("%Y-%m-%dT%H:%M:%SZ")
    for tag, text in (("meta:generator", GENERATOR), ("dc:title", entry["title"]["vi"]),
                      ("dc:description", entry["description"]["vi"]), ("dc:language", "vi-VN"),
                      ("meta:keyword", entry["keywords"]), ("meta:initial-creator", CREATOR),
                      ("meta:creation-date", stamp), ("dc:date", stamp)):
        ET.SubElement(meta, q(tag)).text = text
    for name, value in (("Nguồn", entry["basis"]), ("Ký hiệu", codes), ("License", entry["license"])):
        ET.SubElement(meta, q("meta:user-defined"), {q("meta:name"): name}).text = value
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _settings(raw):
    """settings.xml without the printer of the machine that converted the file (text edit: the XML keeps its
    namespace declarations byte for byte)."""
    names = "|".join(PRINTER_ITEMS)
    return re.sub(rb'<config:config-item config:name="(?:' + names.encode() + rb')"[^>]*?(?:/>|>[^<]*</config:config-item>)',
                  b"", raw)


OFFICIAL_LINK = re.compile(r"^https://(?:[a-z0-9-]+\.)*gov\.vn(?:/\S*)?$")
LINK = re.compile(rb'<text:a [^>]*xlink:href="([^"]*)"[^>]*>(.*?)</text:a>', re.S)


def _foreign_links(raw):
    """Writer content.xml with links only to state sites (*.gov.vn): a link elsewhere (the copy of a law on a commercial
    site in Mẫu 01-ĐĐ) keeps its words, loses the link and the link style; the site's bookmarks go too."""
    def unlink(match):
        if OFFICIAL_LINK.match(match.group(1).decode()):
            return match.group(0)
        return match.group(2).replace(b'<text:span text:style-name="Internet_20_link">', b"<text:span>")

    raw = re.sub(rb'<text:bookmark(?:-start|-end)? text:name="tvpllink_[^"]*"/>', b"", raw)
    return LINK.sub(unlink, raw)


TEXT_PROPERTIES = re.compile(rb"<style:text-properties\b[^>]*>")
# the language of Latin text (the Western one of the three ODF has); Asian and complex-script languages stay
WESTERN_LANGUAGE = re.compile(rb'\s(?:fo:language|fo:country|fo:script|style:rfc-language-tag)="[^"]*"')
VIETNAMESE = b' fo:language="vi" fo:country="VN"'


def _vietnamese(raw):
    """styles.xml or content.xml with Vietnamese (vi-VN) as the language of Latin text wherever one is set. The issued
    files carry whatever the typist's Word or Excel had: English (US) defaults of the converting office, Portuguese
    (Brazil) in TK1-TS, Afrikaans, Dutch, Swedish, "no language" (x-none) in runs, so the spelling check of HST marked
    Vietnamese words as wrong. Only the language changes; fonts, sizes and every other property stay."""
    def vietnamese(match):
        tag = match.group(0)
        if not WESTERN_LANGUAGE.search(tag):
            return tag
        tag = WESTERN_LANGUAGE.sub(b"", tag)
        end = len(tag) - (2 if tag.endswith(b"/>") else 1)
        return tag[:end] + VIETNAMESE + tag[end:]

    return TEXT_PROPERTIES.sub(vietnamese, raw)


NAME = re.compile(rb'<table:named-(?:expression|range) table:name="([^"]+)"[^>]*?/>')


def _unused_names(raw):
    """content.xml of a spreadsheet without the defined names no formula, condition or validation uses. Excel files
    carry hundreds of names left from other workbooks (paths of the issuer's computers, #REF!); the import removes
    those the API lists, these are the hidden ones it does not. Kept names must not point to another file."""
    used = b" ".join(re.findall(rb'(?:table:formula|table:condition|calcext:value|table:expression)="([^"]*)"',
                                NAME.sub(b"", raw)))

    def keep(match):
        name = re.escape(match.group(1))
        if re.search(rb"(?<![\w.$])" + name + rb"(?![\w(])", used, re.IGNORECASE):
            if re.search(rb"file:|#REF!", match.group(0)):
                raise ValueError("a formula uses a defined name that points to another file: " + match.group(1).decode())
            return match.group(0)
        return b""

    raw = NAME.sub(keep, raw)
    return re.sub(rb"<table:named-expressions>\s*</table:named-expressions>|<table:named-expressions/>", b"", raw)


def normalize(raw_path, target, entry, codes):
    """Repackage one converted ODF template reproducibly: new metadata, Vietnamese as the text language, no printer
    settings, no UI configuration, no unused defined names, no links to other than state sites, a manifest that lists
    exactly the members, mimetype first and stored, one ZIP time."""
    mime = MIME[entry["module"]]
    with ZipFile(raw_path) as archive:
        if archive.read("mimetype").decode() != mime:
            raise ValueError("converted file has the wrong ODF type: " + str(raw_path))
        parts = {n: archive.read(n) for n in archive.namelist()
                 if n not in ("mimetype", "META-INF/manifest.xml") and not n.endswith("/") and not DROPPED_MEMBER.match(n)}
        manifest = ET.fromstring(archive.read("META-INF/manifest.xml"))
    # the office refuses a package whose manifest version differs from its documents' version (ODF 1.4 today)
    version = manifest.get(q("manifest:version"))
    parts["meta.xml"] = _meta(entry, codes, version)
    if "settings.xml" in parts:
        parts["settings.xml"] = _settings(parts["settings.xml"])
    for name in ("styles.xml", "content.xml"):
        parts[name] = _vietnamese(parts[name])
    parts["styles.xml"], parts["content.xml"] = bhxh_print.fix(entry["id"], parts["styles.xml"], parts["content.xml"])
    if entry["module"] == "sheets":
        parts["content.xml"] = _unused_names(parts["content.xml"])
    else:
        parts["content.xml"] = _foreign_links(parts["content.xml"])
    unknown = sorted(n for n in parts if not ALLOWED_MEMBER.match(n))
    if unknown:
        raise ValueError(f"{raw_path}: unexpected members {unknown}")
    media = {e.get(q("manifest:full-path")): e.get(q("manifest:media-type")) for e in manifest}
    root = ET.Element(q("manifest:manifest"), {q("manifest:version"): version})
    for name in ["/", *sorted(parts)]:
        kind = mime if name == "/" else media.get(name) or ("text/xml" if name.endswith(".xml") else "")
        attrs = {q("manifest:full-path"): name, q("manifest:media-type"): kind}
        if name == "/":
            attrs[q("manifest:version")] = version
        ET.SubElement(root, q("manifest:file-entry"), attrs)
    parts["META-INF/manifest.xml"] = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    stamp = epoch().timetuple()[:6]
    with ZipFile(target, "w") as archive:
        for name in ["mimetype", *sorted(parts)]:
            info = ZipInfo(name, stamp)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = ZIP_STORED if name == "mimetype" else ZIP_DEFLATED
            archive.writestr(info, mime.encode() if name == "mimetype" else parts[name], compresslevel=9)


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def check_official_archive(path, entry):
    """Structure, safety and metadata of one imported template; returns nothing, raises ValueError."""
    with ZipFile(path) as archive:
        names = archive.namelist()
        _require(names[0] == "mimetype" and archive.getinfo("mimetype").compress_type == ZIP_STORED
                 and not archive.getinfo("mimetype").extra, "mimetype must be first, stored, without extra fields")
        _require(names[1:] == sorted(names[1:]) and len(names) == len(set(names)), "ZIP order or duplicate entry")
        _require(len({i.date_time for i in archive.infolist()}) == 1, "variable ZIP timestamps")
        _require(archive.testzip() is None, "CRC mismatch")
        _require(archive.read("mimetype").decode() == MIME[entry["module"]], "wrong ODF type")
        _require(PurePosixPath(entry["output"]).suffix == "." + EXT[entry["module"]], "extension of the application")
        bad = [n for n in names if not ALLOWED_MEMBER.match(n)]
        _require(not bad, "unexpected archive members (macros/fonts forbidden): %s" % bad)
        _require({"content.xml", "styles.xml", "meta.xml", "META-INF/manifest.xml"} <= set(names), "missing ODF part")
        trees = {}
        for name in names:
            if not name.endswith(".xml"):
                continue
            raw = archive.read(name).decode("utf-8")
            _require("�" not in raw, "damaged Unicode in " + name)
            _require("<!DOCTYPE" not in raw and "<!ENTITY" not in raw, "DTD/entities forbidden")
            _require(not re.search(r"(?i)file:/|[a-z]:\\\\users|\\\\\\\\[a-z0-9-]+\\\\", raw), "local file path in " + name)
            trees[name] = root = ET.fromstring(raw)
            for item in root.iter():
                local = item.tag.rsplit("}", 1)[-1].lower()
                # LibreOffice writes an empty office:scripts in every document; only a non-empty one carries code
                _require(local not in FORBIDDEN_ELEMENTS or (local == "scripts" and not len(item)),
                         "active content or external data: " + local)
                for key, value in item.attrib.items():
                    if key == q("table:formula"):
                        _require(not FORBIDDEN_FORMULA.search(value), "external or broken formula " + value)
                    if key == q("xlink:href"):
                        if item.tag == q("text:a"):
                            _require(OFFICIAL_LINK.match(value) or value.startswith("#"), "link to a site other than *.gov.vn")
                        else:
                            target = value.removeprefix("./")
                            _require(not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", value)
                                     and ".." not in PurePosixPath(target).parts
                                     and (target in names or any(n.startswith(target + "/") for n in names)),
                                     "linked (not embedded) or broken object " + value)
        version = trees["content.xml"].get(q("office:version"))
        _require(trees["META-INF/manifest.xml"].get(q("manifest:version")) == version
                 and all(trees[n].get(q("office:version")) == version for n in ("styles.xml", "meta.xml")),
                 "manifest and document versions differ: the office would not open the file")
        listed = {e.get(q("manifest:full-path")) for e in trees["META-INF/manifest.xml"]}
        _require(listed == (set(names) - {"mimetype", "META-INF/manifest.xml"}) | {"/"}, "manifest lists other members")
        meta = trees["meta.xml"]
        found = {t: meta.findtext(".//" + t, namespaces=NS) for t in ("meta:generator", "dc:title", "meta:initial-creator")}
        _require(found == {"meta:generator": GENERATOR, "dc:title": entry["title"]["vi"], "meta:initial-creator": CREATOR},
                 "metadata differs from the catalog")
        _require(meta.find(".//dc:creator", NS) is None and meta.find(".//meta:printed-by", NS) is None
                 and meta.find(".//meta:template", NS) is None, "personal metadata")
        user = {e.get(q("meta:name")): e.text for e in meta.iter(q("meta:user-defined"))}
        _require(user.get("License") == entry["license"] and user.get("Nguồn") == entry["basis"], "source/licence missing")
        if "settings.xml" in trees:
            items = {e.get(q("config:name")) for e in trees["settings.xml"].iter(q("config:config-item"))}
            _require(not items & PRINTER_ITEMS, "printer of the converting machine kept")
        _check_vietnamese(trees["styles.xml"], trees["content.xml"], entry["module"])
        bhxh_print.check(entry["id"], trees["styles.xml"], trees["content.xml"])
        if entry["module"] == "sheets":
            _check_sheet_page_styles(trees["styles.xml"], trees["content.xml"])
        else:
            _check_no_blank_before_page_break(trees["styles.xml"], trees["content.xml"])


DEFAULT_FAMILY = {"writer": "paragraph", "sheets": "table-cell"}


def _check_vietnamese(styles, content, module):
    """Latin text is Vietnamese everywhere a language is set, the default paragraph (Writer) or cell (Sheets) style
    included, so typing and the spelling check use Vietnamese."""
    for tree in (styles, content):
        for props in tree.iter(q("style:text-properties")):
            language = (props.get(q("fo:language")), props.get(q("fo:country")))
            _require(language in ((None, None), ("vi", "VN")) and props.get(q("style:rfc-language-tag")) is None,
                     "text language other than Vietnamese: %s-%s" % language)
    defaults = [d.find("style:text-properties", NS) for d in styles.iter(q("style:default-style"))
                if d.get(q("style:family")) == DEFAULT_FAMILY[module]]
    _require(defaults and defaults[0] is not None and defaults[0].get(q("fo:language")) == "vi",
             "the default style sets no Vietnamese language")


def _check_no_blank_before_page_break(styles, content):
    """No empty paragraph right before a paragraph that starts a new page: it can only spill into a blank page."""
    starts = {s.get(q("style:name")) for tree in (styles, content) for s in tree.iter(q("style:style"))
              if (s.find("style:paragraph-properties", NS) is not None
                  and s.find("style:paragraph-properties", NS).get(q("fo:break-before")) == "page")
              or s.get(q("style:master-page-name"))}
    for parent in content.iter():
        children = list(parent)
        for before, item in zip(children, children[1:]):
            if (item.tag == q("text:p") and item.get(q("text:style-name")) in starts and before.tag == q("text:p")
                    and not "".join(before.itertext()) and all(c.tag == q("text:soft-page-break") for c in before)):
                raise ValueError("empty paragraph before a page break prints a blank page: "
                                 + "".join(item.itertext())[:40])


HEADER_FOOTER = tuple(q("style:" + k) for k in ("header", "header-left", "header-first",
                                                "footer", "footer-left", "footer-first"))


def _shown(master):
    """The headers and footers a master page prints (an element without style:display="false")."""
    return [e for e in master if e.tag in HEADER_FOOTER and e.get(q("style:display")) != "false"]


def _check_sheet_page_styles(styles, content):
    """Like a new HST Sheets workbook (and Excel), the "Default" page style, which every sheet the user adds gets,
    prints no header or footer; no sheet prints its name at the top or bottom of the page (owner decision for 1.0.5:
    PDF and print of a form never show the sheet name). An issued form whose own page setup has one needs a decision,
    not a silent removal."""
    masters = {m.get(q("style:name")): m for m in styles.iter(q("style:master-page"))}
    _require("Default" in masters and not _shown(masters["Default"]), "the Default page style prints a header or footer")
    pages = {s.get(q("style:name")): s.get(q("style:master-page-name"))
             for s in content.iter(q("style:style")) if s.get(q("style:family")) == "table"}
    for table in content.iter(q("table:table")):
        master = masters.get(pages.get(table.get(q("table:style-name"))) or "Default")
        _require(master is not None, "sheet without a known page style: " + table.get(q("table:name")))
        _require(not any(e.find(".//text:sheet-name", NS) is not None for e in _shown(master)),
                 "sheet prints its name in a header or footer: " + table.get(q("table:name")))


def preview(entry, accent="#0b5a8a"):
    """A deterministic catalog card (not a rendering): issuer line, form code, shortened name."""
    from xml.sax.saxutils import escape
    code, _, name = entry["title"]["vi"].partition(" – ")
    name = name if len(name) <= 52 else name[:51].rstrip() + "…"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="280" viewBox="0 0 480 280">'
            f'<title>{escape(entry["title"]["vi"])} — thẻ danh mục</title><rect width="480" height="280" fill="#f4f7fa"/>'
            f'<rect width="480" height="12" fill="{accent}"/>'
            f'<g font-family="Liberation Sans, Arial, sans-serif" fill="{accent}">'
            f'<text x="24" y="65" font-size="18">Biểu mẫu BHXH · {"Văn bản" if entry["module"] == "writer" else "Bảng tính"}</text>'
            f'<text x="24" y="130" font-size="30">{escape(code)}</text>'
            f'<text x="24" y="175" font-size="15">{escape(name)}</text>'
            f'<text x="24" y="246" font-size="13">{escape(entry["basis"])}</text>'
            '</g></svg>\n').encode()
