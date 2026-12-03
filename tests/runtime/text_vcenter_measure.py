# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Pixel measurement of how text sits vertically in its control, from a screenshot and the control's box.

The reference is the capital band: the ink rows of a leading capital without marks or descenders (the probe text
starts with H). A control is centred when the space above that band equals the space below it inside the control's
visible frame (its border when it has one, else its box). offset > 0: the text sits above the centre."""
from collections import Counter

INK = 70           # luminance difference from the fill that counts as ink
FRAME = 18         # luminance difference that counts as a border pixel
REACH = 20         # how far outside its box a field's drawn frame may lie (a borderless entry in a drawn field)
FLAT_TOP = set("BDEFHIKLMNPRTUVWXZ1234579")

ROLES = {"TEXT", "COMBO_BOX", "SPIN_BOX", "PUSH_BUTTON", "TOGGLE_BUTTON", "BUTTON_DROPDOWN", "BUTTON_MENU",
         "PAGE_TAB", "LIST_ITEM", "CHECK_BOX", "RADIO_BUTTON", "LABEL", "MENU_ITEM", "MENU", "TREE_ITEM",
         "TABLE_CELL", "STATIC", "PUSH_BUTTON_MENU"}


def lum(pixel):
    return 0.299 * pixel[0] + 0.587 * pixel[1] + 0.114 * pixel[2]


def _fill(px, x0, x1, y0, y1):
    return lum(Counter(px[x, y] for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)).most_common(1)[0][0])


def _frame(px, size, x0, x1, y0, y1, fill):
    """Border rows of a field around (x0..x1, y0..y1): the nearest rows, up to REACH px outside the box, whose pixels
    differ from the fill over at least 80 % of the box's width. Falls back to the box's own edges."""
    width, height = size

    def is_border(y):
        if y < 0 or y >= height:
            return False
        cols = range(max(0, x0 + 3), min(width - 1, x1 - 3) + 1)
        n = sum(1 for x in cols if abs(lum(px[x, y]) - fill) > FRAME)
        return n >= 0.8 * max(1, len(cols))

    mid = (y0 + y1) // 2
    top = next((y for y in range(mid, y0 - REACH - 1, -1) if is_border(y)), None)
    bottom = next((y for y in range(mid, y1 + REACH + 1) if is_border(y)), None)
    if top is None or bottom is None or bottom - top < 8:
        return y0 - 1, y1 + 1, False
    return top, bottom, True


def edge_ink(px, width, box_columns, rows, fill):
    """True when ink lies in the two columns just inside either side of the box: a glyph that the field's edge cuts
    is drawn there, while the text of a field sits further in (its inset is about 4 px)."""
    left, right = box_columns
    columns = (left + 1, left + 2, right - 2, right - 1)
    return any(abs(lum(px[c, r]) - fill) > INK for c in columns if 0 <= c < width for r in rows)


def measure(image, box, text=""):
    """dict(frame_top, frame_bottom, ink_top, ink_bottom, cap_top, cap_bottom, offset_ink, offset_cap, bordered)
    for the control at `box` (x, y, w, h in image pixels), or None when it shows no ink."""
    px = image.load()
    width, height = image.size
    x, y, w, h = box
    if w < 12 or h < 8 or x < 0 or y < 0 or x + w > width or y + h > height:
        return None
    x0, x1, y0, y1 = x + 2, x + w - 3, y, y + h - 1
    fill = _fill(px, x0, x1, y0, y1)
    top, bottom, bordered = _frame(px, (width, height), x0, x1, y0, y1, fill)
    rows = range(max(top + 1, y0), min(bottom - 1, y1) + 1)
    cols = [c for c in range(x0 + 2, x1 - 1) if any(abs(lum(px[c, r]) - fill) > INK for r in rows)]
    if not cols:
        return None
    ink_rows = [r for r in rows if any(abs(lum(px[c, r]) - fill) > INK for c in cols)]
    # the first glyph: the first run of ink columns
    first = [cols[0]]
    for c in cols[1:]:
        if c != first[-1] + 1:
            break
        first.append(c)
    cap_rows = [r for r in rows if any(abs(lum(px[c, r]) - fill) > INK for c in first)]
    inner_top, inner_bottom = top + 1, bottom - 1
    result = dict(frame_top=top, frame_bottom=bottom, bordered=bordered,
                  ink_top=min(ink_rows), ink_bottom=max(ink_rows),
                  edge_ink=edge_ink(px, width, (x, x + w - 1), rows, fill),
                  offset_ink=((inner_bottom - max(ink_rows)) - (min(ink_rows) - inner_top)) / 2)
    if text[:1] in FLAT_TOP and cap_rows:
        result.update(cap_top=min(cap_rows), cap_bottom=max(cap_rows),
                      offset_cap=((inner_bottom - max(cap_rows)) - (min(cap_rows) - inner_top)) / 2)
    return result
