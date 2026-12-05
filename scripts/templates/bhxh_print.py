# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Print setup of three issued BHXH forms that printed blank, nearly blank or cut-off pages (owner decision for 1.0.6).

Only the print setup changes: no cell, text, format, row height or column width of the form does.

- B09-TS, sheet "Mẫu B09b-TS": rows 1-32 fill page 2; rows 33-34 are empty and visible, rows 35-45 are hidden (the
  issuer's list of audience groups). The office prints a page whose only content is in hidden rows, so rows 33-45 made
  a blank page 3. With the two empty rows hidden as well, page 3 has no visible row and is not printed. A print area
  (A1:H32) would also drop the page, but rows 35-45 would then never print, even after the user shows them; with
  this fix they print on page 3 as soon as they are shown.
- B02-TS: the six sheets are wider than the A3 landscape page at the issued 50 %, so the last columns of each sheet
  printed on extra pages, the lower one holding nothing but the grid of the last columns. The page style (one for all
  six sheets) fits every sheet to one page wide, as many pages tall as it needs: 12 pages instead of 24, no row or
  column left out.
- B01-TS: the same for its three sheets (A4 portrait, issued at 90 %): column G ("Chuyển kỳ sau") of B01a-TS printed
  on pages of its own.

`fix` runs in `official.normalize` (so a new import keeps it); `check` is the checker's test of the result.
"""
import re

from .odf import q

B09_SHEET = "Mẫu B09b-TS"
B09_EMPTY_ROWS = (33, 34)  # 1-based, directly above the hidden rows 35-45
B09_HIDDEN_FROM = 35
# the page layout of the sheets of a form that is fitted to one page wide (one layout shared by all its sheets)
FIT_WIDTH = {"bhxh-b02-ts": "Mpm3", "bhxh-b01-ts": "Mpm3"}
ROW_START = re.compile(r"<table:table-row\b([^>]*?)(/?)>")


def _rows(text, sheet):
    """(1-based row, match of its start tag, its XML) for the rows of `sheet` up to row 64, repeated rows expanded."""
    start = text.index(f'<table:table table:name="{sheet}"')
    end = text.index("</table:table>", start)
    row, found = 1, []
    for match in ROW_START.finditer(text, start, end):
        close = match.end() if match.group(2) else text.index("</table:table-row>", match.end())
        repeat = re.search(r'table:number-rows-repeated="(\d+)"', match.group(1))
        found.append((row, match, text[match.start():close]))
        row += int(repeat.group(1)) if repeat else 1
        if row > 64:
            break
    return found


def _fix_b09(content):
    text = content.decode("utf-8")
    rows = {row: (match, xml) for row, match, xml in _rows(text, B09_SHEET)}
    if 'table:visibility="collapse"' not in rows[B09_HIDDEN_FROM][1].split(">", 1)[0]:
        raise ValueError(f"{B09_SHEET}: row {B09_HIDDEN_FROM} is not hidden; the issued form changed")
    edits = []
    for row in B09_EMPTY_ROWS:
        match, xml = rows[row]
        if "number-rows-repeated" in match.group(1) or "<text:p" in xml:
            raise ValueError(f"{B09_SHEET}: row {row} is not a single empty row; the issued form changed")
        if "table:visibility=" not in match.group(1):
            edits.append(match.start(1))
    for position in reversed(edits):
        text = text[:position] + ' table:visibility="collapse"' + text[position:]
    return text.encode("utf-8")


def _fit_width(styles, layout):
    text = styles.decode("utf-8")
    match = re.search(rf'<style:page-layout style:name="{layout}">\s*<style:page-layout-properties\b[^>]*>', text)
    if not match:
        raise ValueError(f"page layout {layout} missing; the issued form changed")
    tag = match.group(0)
    if 'style:scale-to-X="1"' in tag:
        return styles
    fitted, count = re.subn(r'style:scale-to="[^"]*"', 'style:scale-to-X="1"', tag)
    if count != 1:
        raise ValueError(f"page layout {layout} has no scale; the issued form changed")
    return (text[:match.start()] + fitted + text[match.end():]).encode("utf-8")


def fix(ident, styles, content):
    """(styles.xml, content.xml) of the template `ident` with its print fix; other templates unchanged."""
    if ident == "bhxh-b09-ts":
        content = _fix_b09(content)
    elif ident in FIT_WIDTH:
        styles = _fit_width(styles, FIT_WIDTH[ident])
    return styles, content


def check(ident, styles, content):
    """Raise ValueError when the template `ident` lacks its print fix (styles, content: ElementTree roots)."""
    if ident == "bhxh-b09-ts":
        table = next(t for t in content.iter(q("table:table")) if t.get(q("table:name")) == B09_SHEET)
        hidden, row = set(), 1
        for item in table.iter(q("table:table-row")):
            count = int(item.get(q("table:number-rows-repeated"), "1"))
            if item.get(q("table:visibility")) == "collapse":
                hidden.update(range(row, row + count))
            row += count
            if row > 64:
                break
        if not {*B09_EMPTY_ROWS, B09_HIDDEN_FROM} <= hidden:
            raise ValueError(f"{B09_SHEET}: rows 33-34 visible, page 3 prints blank")
    elif ident in FIT_WIDTH:
        layouts = {p.get(q("style:name")): p.find(q("style:page-layout-properties"))
                   for p in styles.iter(q("style:page-layout"))}
        used = {m.get(q("style:page-layout-name")) for m in styles.iter(q("style:master-page"))
                if m.get(q("style:name")).startswith("PageStyle_")}
        for name in used:
            props = layouts[name]
            if props.get(q("style:scale-to-X")) != "1" or props.get(q("style:scale-to")) is not None:
                raise ValueError(f"page layout {name} does not fit the sheet to one page wide")
