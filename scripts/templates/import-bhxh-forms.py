# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Import the BHXH forms of Quyết định 366/QĐ-BHXH (29/4/2026) as HST templates. Run once per new issue of the forms.

Usage (the office's own Python, which has UNO):
    <instdir>/program/python scripts/templates/import-bhxh-forms.py --zip bieumauBHXH.zip \
        --classification phan-loai-bhxh.json --soffice <instdir>/program/soffice --work DIR

The classification (one record per file: form code, official name, application, audience group, "bieu-mau" form or
"van-ban" accompanying text) is written to templates/bhxh/phan-loai-bhxh.json; pass that file again on a later run. A
record with "loai_khoi_goi": true is not packaged: the templates are forms to fill in, so the instructions for filling
them (Hướng dẫn lập) and the list of forms stay out, kept in the classification for a separate guide. Each other file is
opened by HST Office and
stored as .ott (Văn bản) or .ots (Bảng tính), so the issued layout stays (row heights are fixed at the heights the
issued file shows); the only content changes are listed in the log: hidden scratch sheets, defined names no
formula uses, links to other workbooks, formulas the issuer left as #REF!, comments, empty paragraphs right before a page
break (a blank printed page). In a workbook the office's own
"Default" page style prints no header or footer (see plain_default_page_style). scripts/templates/official.normalize then writes templates/bhxh/<id>.<ext> with neutral metadata,
and the "official" list of templates/catalog.json is rewritten. The generator and checker never need the office.
"""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from templates.official import normalize, slug  # noqa: E402
from templates.odf import BASE, EXT  # noqa: E402

BASIS = "Quyết định 366/QĐ-BHXH ngày 29/4/2026 của BHXH Việt Nam"
LICENSE = "LicenseRef-VN-Official-Document"
MODULE = {"Văn bản": "writer", "Bảng tính": "sheets"}
FILTER = {"writer": "writer8_template", "sheets": "calc8_template"}
# Output folder -> (application, group name shown), in the order of catalog.json; a form goes to the group of its
# application and audience (the reminder letter Mẫu 01-ĐĐ, a letter to fill in, with the forms of its audience).
GROUPS = {"bhxh-don-vi": ("writer", "Biểu mẫu BHXH — Đơn vị, người tham gia"),
          "bhxh-noi-bo": ("writer", "Biểu mẫu BHXH — Nội bộ"),
          "bhxh-bang-tinh-don-vi": ("sheets", "Biểu mẫu BHXH — Bảng tính đơn vị, người tham gia"),
          "bhxh-bang-tinh-noi-bo": ("sheets", "Biểu mẫu BHXH — Bảng tính nội bộ")}
AUDIENCE = {"Mẫu biểu liên quan đến đơn vị, người tham gia": "don-vi", "Mẫu biểu nội bộ": "noi-bo"}
CLEAR = 1 | 2 | 4 | 16  # VALUE | DATETIME | STRING | FORMULA (com.sun.star.sheet.CellFlags); formats stay


def entry_for(record):
    code, name, module = record["ky_hieu"].strip(), record["ten"].strip(), MODULE[record["ung_dung"]]
    letter = record["loai_van_ban"] == "van-ban-don-doc"
    ident = "bhxh-" + slug(code)
    folder = "bhxh-" + ("bang-tinh-" if module == "sheets" else "") + AUDIENCE[record["nhom_doi_tuong"]]
    if GROUPS[folder][0] != module:
        raise ValueError("group of another application: " + record["tep"])
    detail = record["ky_hieu_chi_tiet"]
    english = {"van-ban-don-doc": "Reminder letter (form 01-DD)"}
    what = "Mẫu văn bản" if letter else "Biểu mẫu"
    return {
        "id": ident, "module": module, "group": folder,
        "title": {"vi": f"{code} – {name}", "en": english.get(record["loai_van_ban"], f"Social insurance form {slug(code).upper()}")},
        "description": {"vi": f"{what} {code}: {name}. {BASIS}; nhóm: {record['nhom_doi_tuong']}"
                              + (f"; gồm {', '.join(detail)}" if detail else "")
                              + (f"; thời gian lập: {record['thoi_gian_lap']}" if record.get("thoi_gian_lap") else "")
                              + ". Giữ nguyên định dạng của tệp do BHXH Việt Nam ban hành.",
                        "en": f"Vietnam Social Security form {slug(code).upper()} as issued (Decision 366/QD-BHXH)"},
        "source": f"bhxh/{ident}.{EXT[module]}", "output": f"{folder}/{ident}.{EXT[module]}",
        "preview": f"previews/{ident}.svg", "license": LICENSE, "basis": BASIS,
        "keywords": " ".join(dict.fromkeys(["BHXH", "bảo hiểm xã hội", "QĐ 366", code, *detail, slug(code)])),
    }, (code + (" (" + ", ".join(detail) + ")" if detail else ""))


class Office:
    """One headless office with a private profile and a named pipe; stopped by process group."""

    def __init__(self, soffice, work):
        self.pipe = "hstbhxh%d" % os.getpid()
        profile = Path(work) / "profile"
        self.log = open(Path(work) / "soffice.log", "w", encoding="utf-8")
        env = {**os.environ, "SAL_USE_VCLPLUGIN": "svp", "GSETTINGS_BACKEND": "memory"}
        self.process = subprocess.Popen([soffice, "-env:UserInstallation=" + profile.as_uri(), "--headless", "--norestore",
                                         "--nologo", "--nodefault", "--nofirststartwizard",
                                         f"--accept=pipe,name={self.pipe};urp;"], env=env, stdout=self.log,
                                        stderr=subprocess.STDOUT, start_new_session=True)
        print(f"soffice PID {self.process.pid}, pipe {self.pipe}", file=sys.stderr)
        import uno
        resolver = uno.getComponentContext().ServiceManager.createInstanceWithContext(
            "com.sun.star.bridge.UnoUrlResolver", uno.getComponentContext())
        for _ in range(120):
            try:
                self.ctx = resolver.resolve(f"uno:pipe,name={self.pipe};urp;StarOffice.ComponentContext")
                break
            except Exception:  # NoConnectException until the office listens
                if self.process.poll() is not None:
                    raise RuntimeError("soffice exited early, see soffice.log")
                time.sleep(1)
        else:
            raise RuntimeError("no UNO connection to soffice")
        self.desktop = self.ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)

    def props(self, **values):
        import uno
        result = []
        for name, value in values.items():
            prop = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
            prop.Name, prop.Value = name, value
            result.append(prop)
        return tuple(result)

    def stop(self):
        try:
            self.desktop.terminate()
        except Exception:  # the bridge closes while the office exits
            pass
        try:
            self.process.wait(timeout=30)
        except subprocess.TimeoutExpired:
            os.killpg(self.process.pid, signal.SIGTERM)
            self.process.wait(timeout=10)
        self.log.close()


def formula_cells(sheet):
    found = []
    ranges = sheet.queryContentCells(16)  # FORMULA
    cells = ranges.getCells().createEnumeration()
    while cells.hasMoreElements():
        found.append(cells.nextElement())
    return found


def freeze_row_heights(sheet):
    """Keep the row heights stored in the issued file. An Excel row without a custom height is "optimal" after import
    but shown at its stored height; in an ODF file the office recomputes optimal rows on load, which shrank the
    tables of B01-TS, B06-TS, C69-HD... Setting the height it shows makes it a fixed height."""
    cursor = sheet.createCursor()
    cursor.gotoEndOfUsedArea(False)
    rows = sheet.Rows
    for index in range(cursor.RangeAddress.EndRow + 1):
        row = rows.getByIndex(index)
        if row.OptimalHeight:
            row.Height = row.Height


def plain_default_page_style(doc):
    """The "Default" page style prints no header or footer, as in a new HST Sheets workbook (and in Excel). The issued
    sheets carry their own page styles, as the issuer set them (no header, no footer in Quyết định 366); "Default" is
    the office's own style, stored in the template and given to every sheet the user adds, which printed the sheet
    name at the top and "Trang N" at the bottom. The header is emptied, so switching it on brings no sheet name back;
    the footer keeps "Trang <page number>" for Format > Page Style > Footer on."""
    style = doc.StyleFamilies.getByName("PageStyles").getByName("Default")
    style.HeaderIsOn = False
    style.FooterIsOn = False
    for name in ("RightPageHeaderContent", "LeftPageHeaderContent", "FirstPageHeaderContent"):
        if not style.PropertySetInfo.hasPropertyByName(name):  # first-page headers are newer than some offices
            continue
        content = getattr(style, name)
        for part in (content.LeftText, content.CenterText, content.RightText):
            part.setString("")
        setattr(style, name, content)


def fix_sheets(doc, log):
    plain_default_page_style(doc)
    sheets = doc.Sheets
    for name in list(sheets.ElementNames):
        if not sheets.getByName(name).IsVisible:
            sheets.removeByName(name)
            log.append(f"xóa trang tính ẩn “{name}” (bảng tính nháp, không thuộc biểu mẫu)")
    formulas = []
    for name in sheets.ElementNames:
        sheet = sheets.getByName(name)
        broken = []
        for cell in formula_cells(sheet):
            if "#REF!" in cell.Formula:
                broken.append(cell.AbsoluteName.rsplit(".", 1)[-1].replace("$", ""))
                cell.clearContents(CLEAR)
            else:
                formulas.append(cell.Formula.upper())
        if broken:
            log.append(f"“{name}”: bỏ {len(broken)} công thức tệp gốc đã lỗi #REF! ({broken[0]}…{broken[-1]}), để ô trống")
        notes = sheet.Annotations
        if notes.Count:
            log.append(f"xóa {notes.Count} ghi chú ở “{name}”")
            for i in reversed(range(notes.Count)):
                notes.removeByIndex(i)
    used = " ".join(formulas)
    names = doc.NamedRanges
    removed = 0
    for name in list(names.ElementNames):
        if name.upper() not in used:
            names.removeByName(name)
            removed += 1
    if removed:
        log.append(f"xóa {removed} tên vùng không công thức nào dùng (nhiều tên trỏ tới tệp khác hoặc #REF!)")
    for links in ("SheetLinks", "AreaLinks", "DDELinks"):
        container = getattr(doc, links)
        if container.Count if hasattr(container, "Count") else container.ElementNames:
            raise ValueError(f"{links} in a form: a template must not load other files")
    for name in sheets.ElementNames:
        freeze_row_heights(sheets.getByName(name))
    doc.calculateAll()
    errors = [c.AbsoluteName for s in sheets.ElementNames for c in formula_cells(sheets.getByName(s)) if c.getError()]
    if errors:
        raise ValueError("formula errors after recalculation: %s" % errors[:10])
    return sum(len(formula_cells(sheets.getByName(s))) for s in sheets.ElementNames)


BLANK_PORTIONS = {"Text", "SoftPageBreak"}  # the only text portions an empty paragraph without anchors or marks has


def blank(paragraph):
    """An empty paragraph with nothing anchored, bookmarked or fielded in it."""
    if paragraph.String:
        return False
    portions = paragraph.createEnumeration()
    while portions.hasMoreElements():
        if portions.nextElement().TextPortionType not in BLANK_PORTIONS:
            return False
    return True


def starts_page(paragraph):
    return paragraph.BreakType.value == "PAGE_BEFORE" or bool(paragraph.PageDescName)


def drop_blank_before_page_breaks(doc, log):
    """Empty paragraphs right before a paragraph that starts a new page print nothing; they only push to the next
    page when the page above is full. The issued TK1-TS ends page 1 with its table and then an empty paragraph and a
    paragraph holding only Word's page break (w:br w:type="page"); Word fits both on page 1 (4 pages), but HST lays the
    table a little taller, so the two empty paragraphs filled page 2 and the instructions began on page 3: one blank
    sheet in every print. Removing them changes no word and no visible spacing."""
    run, dropped = [], []
    items = doc.Text.createEnumeration()
    while items.hasMoreElements():
        item = items.nextElement()
        if not item.supportsService("com.sun.star.text.Paragraph"):
            run = []  # a table between: the empty paragraphs are not at a page break
        elif starts_page(item):
            dropped += run
            run = []
        elif blank(item):
            run.append(item)
        else:
            run = []
    for paragraph in dropped:
        paragraph.dispose()
    if dropped:
        log.append(f"bỏ {len(dropped)} đoạn trống ngay trước ngắt trang (in ra thành trang trắng)")


def fix_text(doc, log):
    if doc.Redlines.Count:
        raise ValueError("tracked changes in a form: decide which version applies")
    fields = doc.TextFields.createEnumeration()
    annotations = []
    while fields.hasMoreElements():
        field = fields.nextElement()
        if field.supportsService("com.sun.star.text.textfield.Annotation"):
            annotations.append(field)
        elif any(field.supportsService("com.sun.star.text.textfield.docinfo." + k) for k in ("CreateAuthor", "ChangeAuthor")):
            raise ValueError("author field in a form")
    for field in annotations:
        field.dispose()
    if annotations:
        log.append(f"xóa {len(annotations)} chú thích")
    drop_blank_before_page_breaks(doc, log)
    return 0


def safe_extract(archive, target):
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            path = PurePosixPath(info.filename)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError("unsafe path in the archive: " + info.filename)
        z.extractall(target)
    tops = [p for p in Path(target).iterdir() if p.is_dir()]
    return tops[0] if len(tops) == 1 else Path(target)


def catalog_lists(entries):
    """(entries in group order then by title, the groups)."""
    order = list(GROUPS)
    entries = sorted(entries, key=lambda e: (order.index(e["group"]), e["title"]["vi"]))
    return entries, [{"folder": f, "module": m, "title": t} for f, (m, t) in GROUPS.items()]


def write_catalog(entries, groups):
    """Replace the "officialGroups" and "official" lists of catalog.json, one record per line like the rest."""
    path = BASE / "templates/catalog.json"
    text = path.read_text(encoding="utf-8")
    head = text.split(',\n  "officialGroups"')[0].rstrip().removesuffix("}").rstrip()
    line = lambda v: "    " + json.dumps(v, ensure_ascii=False)  # noqa: E731
    text = (head + ',\n  "officialGroups": [\n' + ",\n".join(line(g) for g in groups) + "\n  ],\n"
            + '  "official": [\n' + ",\n".join(line(e) for e in entries) + "\n  ]\n}\n")
    json.loads(text)
    path.write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zip", required=True, type=Path)
    parser.add_argument("--classification", required=True, type=Path)
    parser.add_argument("--soffice", required=True)
    parser.add_argument("--work", type=Path, help="kept for inspection; a temporary folder when omitted")
    args = parser.parse_args()
    classification = json.loads(args.classification.read_text(encoding="utf-8"))
    work = args.work or Path(tempfile.mkdtemp(prefix="hst-bhxh-"))
    work.mkdir(parents=True, exist_ok=True)
    source = safe_extract(args.zip, work / "src")
    out = BASE / "templates/bhxh"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    # written from memory: the classification may be the copy in the folder just emptied
    (out / "phan-loai-bhxh.json").write_text(json.dumps(classification, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    office = Office(args.soffice, work)
    entries, report = [], {}
    try:
        import uno
        for record in classification["tep"]:
            if record.get("loai_khoi_goi"):
                continue
            entry, codes = entry_for(record)
            path = source / record["tep"]
            if not path.is_file():
                raise FileNotFoundError(path)
            log = []
            doc = office.desktop.loadComponentFromURL(uno.systemPathToFileUrl(str(path.resolve())), "_blank", 0,
                                                      office.props(Hidden=True, ReadOnly=False, UpdateDocMode=0))
            if doc is None:
                raise RuntimeError("cannot open " + str(path))
            try:
                formulas = (fix_sheets if entry["module"] == "sheets" else fix_text)(doc, log)
                raw = work / "raw" / PurePosixPath(entry["source"]).name
                raw.parent.mkdir(exist_ok=True)
                doc.storeToURL(uno.systemPathToFileUrl(str(raw)), office.props(FilterName=FILTER[entry["module"]]))
            finally:
                doc.close(True)
            normalize(raw, out / PurePosixPath(entry["source"]).name, entry, codes)
            entries.append(entry)
            report[entry["id"]] = {"tep": record["tep"], "formulas": formulas, "changes": log}
            print(f'{entry["id"]}: {formulas} công thức; {"; ".join(log) or "không sửa"}', file=sys.stderr)
    finally:
        office.stop()
    write_catalog(*catalog_lists(entries))
    (work / "import-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(entries)} templates in {out}; report {work / 'import-report.json'}", file=sys.stderr)


if __name__ == "__main__":
    main()
