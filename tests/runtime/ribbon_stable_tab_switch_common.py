# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Platform-neutral part of the stable ribbon tab switch checks (check-ribbon-stable-tab-switch.py on Linux,
check-windows-ribbon-stable-tab-switch.py on Windows): the test documents and the judgement of sampled frames.

A sampled frame is (time, grabs): one grab per view. A view is (patches, indices, slot): the patch layout of
screen_patch_compare (patches.patch(grab, n)), the patch numbers that belong to the view and the grab it reads.
"""
import screen_patch_compare as cmp
import uno_main_thread_load as mainload

INSERT, HOME = "Chèn", "Trang đầu"
SHEETS_ONLY = "Công thức"  # a ribbon tab only HST Sheets has
BOLD = "Đậm"
MISC = "/org.openoffice.Office.Common/Misc"


def prop(name, value):
    from com.sun.star.beans import PropertyValue
    p = PropertyValue()
    p.Name, p.Value = name, value
    return p


def make_writer(desktop, path, label, bold, height, pages=50):
    """A .docx of `pages` pages, every character bold or not, at `height` pt; returns its URL."""
    import uno
    from com.sun.star.style.BreakType import NONE, PAGE_BEFORE
    doc = mainload.load(desktop, "private:factory/swriter", Hidden=True)
    text = doc.Text
    cursor = text.createTextCursor()
    cursor.CharWeight = 150.0 if bold else 100.0
    cursor.CharHeight = height
    for page in range(pages):
        cursor.BreakType = PAGE_BEFORE if page else NONE
        text.insertString(cursor, "%s, trang %d. " % (label, page + 1) + "Nội dung mẫu để đo chuyển thẻ. " * 12, False)
        text.insertControlCharacter(cursor, 0, False)  # PARAGRAPH_BREAK
    url = uno.systemPathToFileUrl(path)
    doc.storeToURL(url, (prop("FilterName", "MS Word 2007 XML"),))
    doc.close(True)
    return url


def make_calc(desktop, path):
    import uno
    doc = mainload.load(desktop, "private:factory/scalc", Hidden=True)
    sheet = doc.Sheets.getByIndex(0)
    for r in range(40):
        for c in range(8):
            sheet.getCellByPosition(c, r).setFormula("=%d*%d" % (r + 1, c + 1) if c else "Dòng %d" % r)
    url = uno.systemPathToFileUrl(path)
    doc.storeToURL(url, (prop("FilterName", "Calc MS Excel 2007 XML"),))
    doc.close(True)
    return url


def _same(view, a, b):
    patches, indices, slot = view
    return all(cmp.near(patches.patch(a[slot], n), patches.patch(b[slot], n)) for n in indices)


def _odd(view, grab, before, after):
    """A patch of the view shows neither the picture before nor the one after the switch."""
    patches, indices, slot = view
    return any(not (cmp.near(patches.patch(grab[slot], n), patches.patch(before[slot], n))
                    or cmp.near(patches.patch(grab[slot], n), patches.patch(after[slot], n))) for n in indices)


def analyse(frames, ribbon, document, start, end):
    """One switch pressed at `start` and settled by `end`, from frames [(time, grabs)]: when the document view first
    changed and when it reached its final picture (ms after the key), how many distinct pictures in between showed
    neither the old nor the new state (per view), and how many ribbon patches differ before/after."""
    prior = [f for f in frames if f[0] < start]
    during = [f for f in frames if start <= f[0] <= end]
    if not prior or not during:
        return None
    before, after = prior[-1][1], during[-1][1]
    moved = next((t for t, g in during if not _same(document, g, before)), None)
    settled = next((t for t, g in during if _same(document, g, after)), None) if moved else None

    def odd_frames(view):
        slot = view[2]
        distinct = [g for i, (_t, g) in enumerate(during) if i == 0 or g[slot] != during[i - 1][1][slot]]
        return sum(1 for g in distinct if _odd(view, g, before, after))

    patches, indices, slot = ribbon
    changed = [n for n in indices if not cmp.near(patches.patch(before[slot], n), patches.patch(after[slot], n))]
    return dict(document_changed=moved is not None,
                first_change_ms=round((moved - start) * 1000) if moved else None,
                settled_ms=round((settled - start) * 1000) if settled else None,
                document_odd_frames=odd_frames(document), ribbon_odd_frames=odd_frames(ribbon),
                ribbon_patches_changed=len(changed), samples=len(during))


def same_module_checks(before_title, after_title, selected, bold, ribbon_tab, documents, calls=None,
                       rebuild_names=()):
    """[(name, ok, detail)] for one switch between two tabs of one application, from the ribbon state read after it
    (and the ribbon calls counted during it)."""
    out = [("switched to the other tab", before_title != after_title, "%s -> %s" % (before_title, after_title)),
           ("selected ribbon tab %s kept" % ribbon_tab, selected == [ribbon_tab], selected)]
    if ribbon_tab == HOME:  # Đậm is on the Home tab
        out.append(("Bold shows the new document", bold == documents.get(after_title), "bold=%s" % bold))
    if calls is not None:
        rebuilt = {k: v for k, v in calls.items() if k in rebuild_names}
        out.append(("no ribbon rebuild or relayout", not rebuilt, calls))
    return out


def timing_checks(row, budget_ms):
    """[(name, ok, detail)] from the sampled screen of one switch: the new document within budget_ms (None: no
    budget, cross-application switches), and no picture in between."""
    out = [("no intermediate picture", not row.get("document_odd_frames") and not row.get("ribbon_odd_frames"),
            "document %s, ribbon %s, %s samples" % (row.get("document_odd_frames"), row.get("ribbon_odd_frames"),
                                                    row.get("samples")))]
    if budget_ms is not None:
        out.append(("new document shown within %d ms" % budget_ms,
                    row.get("settled_ms") is not None and row["settled_ms"] <= budget_ms,
                    "first change %s ms, settled %s ms" % (row.get("first_change_ms"), row.get("settled_ms"))))
    return out
