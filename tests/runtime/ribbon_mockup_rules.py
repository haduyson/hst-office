# SPDX-License-Identifier: AGPL-3.0-only
"""Pure acceptance rules for the v3 ribbon geometry.

The runtime collectors own all screen measurements, expressed in logical px. In particular,
``available_banner_width`` is the space left for the banner after the groups
and their required gap have been measured; it is never derived here from the
window width.
"""

LEVEL = {"L": 3, "M": 2, "S": 1, "C": 0}
TOLERANCE = 1
BANNER_MIN_WIDTH = 360
BANNER_MAX_WIDTH = 960
BANNER_HEIGHT = 96
SPARSE_FREE_RATIO = 0.40
SPARSE_LARGE_WIDTH = 96
CLIPBOARD_KEYS = {"clip", "clipboard", "gdHomeClipboard"}


def expected_banner(available_width):
    """Return the v3 banner size for measured space available to the banner."""
    if available_width is None:
        raise ValueError("available banner width is required")
    width = min(BANNER_MAX_WIDTH, max(BANNER_MIN_WIDTH, round(available_width)))
    return width, BANNER_HEIGHT


def compare_states(expected, measured):
    """[(key, expected, measured)] for every differing or missing group."""
    return [(key, want, measured.get(key, {}).get("state")) for key, want in sorted(expected.items())
            if measured.get(key, {}).get("state") != want]


def is_monotonic(levels):
    """True when no group shrinks as the window widens."""
    return all(LEVEL[levels[i]] <= LEVEL[levels[i + 1]] for i in range(len(levels) - 1))


def _near(left, right):
    return abs(left - right) <= TOLERANCE


def _edges(box):
    return box[0], box[1], box[0] + box[2], box[1] + box[3]


def _contains(outer, inner):
    left, top, right, bottom = _edges(outer)
    i_left, i_top, i_right, i_bottom = _edges(inner)
    return (i_left >= left - TOLERANCE and i_top >= top - TOLERANCE
            and i_right <= right + TOLERANCE and i_bottom <= bottom + TOLERANCE)


def _uniform(values):
    return len(values) <= 1 or all(_near(value, values[0]) for value in values[1:])


def _group_geometry_findings(tag, groups):
    out = []
    boxes = [group.get("box") for group in groups.values()]
    aligned = bool(boxes) and all(box is not None for box in boxes)
    if aligned:
        tops = [box[1] for box in boxes]
        bottoms = [box[1] + box[3] for box in boxes]
        aligned = _uniform(tops) and _uniform(bottoms)
    out.append((f"{tag} group top and bottom edges align", aligned, boxes))

    for key, group in sorted(groups.items()):
        blocks = group.get("blocks")
        block_edges = None if not blocks else [(box[1], box[1] + box[3]) for box in blocks]
        has_tall = group.get("has_tall_block")
        blocks_align = has_tall is not None and blocks is not None
        if blocks_align and has_tall:
            blocks_align = bool(block_edges) and _uniform([edge[0] for edge in block_edges]) \
                and _uniform([edge[1] for edge in block_edges])
        out.append((f"{tag} {key} blocks beside a tall item align on both edges", blocks_align, block_edges))

        sizes = group.get("item_sizes")
        size_categories = ("large", "labelled_small", "widgets")
        equal_sizes = isinstance(sizes, dict) and all(category in sizes for category in size_categories)
        if equal_sizes:
            equal_sizes = all(_uniform([size[0] for size in category_sizes])
                              and _uniform([size[1] for size in category_sizes])
                              for category_sizes in (sizes[category] for category in ("large", "labelled_small")))
        out.append((f"{tag} {key} large and labelled-small items are uniform", equal_sizes, sizes))

        has_large, has_small = group.get("has_large"), group.get("has_small")
        mixed_ok = has_large is not None and has_small is not None \
            and (not (has_large and has_small) or key in CLIPBOARD_KEYS)
        out.append((f"{tag} {key} does not mix large and small items", mixed_ok,
                    {"large": has_large, "small": has_small}))

        columns = group.get("columns")
        four_items = columns is not None and sum(columns) == 4
        valid_columns = columns is not None and 1 not in columns and (not four_items or columns == [2, 2])
        if key in CLIPBOARD_KEYS:
            valid_columns = columns == [3]
        out.append((f"{tag} {key} has no lone or 3+1 columns", valid_columns, columns))
    return out


def _content_findings(tag, got):
    groups = got.get("groups") or {}
    ribbon = got.get("ribbon_box")
    measured = []
    ok = bool(groups) and ribbon is not None
    for key, group in sorted(groups.items()):
        group_box = group.get("box")
        caption = group.get("caption_box")
        blocks = group.get("blocks")
        measured.append((key, group_box, caption, blocks))
        complete = group_box is not None and caption is not None and bool(blocks)
        ok = ok and complete
        if complete:
            ok = ok and _contains(ribbon, group_box) and _contains(group_box, caption) \
                and all(_contains(group_box, block) for block in blocks)
    return [(f"{tag} captions and content are unclipped in content-driven height", bool(ok), measured)]


def _sparse_findings(tag, got):
    groups = got.get("groups") or {}
    available = got.get("content_available_width")
    used = got.get("content_width")
    detail = {"available": available, "used": used}
    if available is None or used is None or available <= 0 or not groups:
        return [(f"{tag} sparse full-size tabs widen large buttons to 96 px", False, detail)]
    free = (available - used) / available
    detail["free_ratio"] = free
    if free <= SPARSE_FREE_RATIO or not all(group.get("state") == "L" for group in groups.values()):
        return [(f"{tag} sparse full-size tabs widen large buttons to 96 px", True, detail)]
    measured_widths = [group.get("large_button_widths") for group in groups.values()]
    if any(widths is None for widths in measured_widths):
        detail["large_button_widths"] = measured_widths
        return [(f"{tag} sparse full-size tabs widen large buttons to 96 px", False, detail)]
    widths = [width for group_widths in measured_widths for width in group_widths]
    detail["large_button_widths"] = widths
    return [(f"{tag} sparse full-size tabs widen large buttons to 96 px",
             not widths or all(_near(width, SPARSE_LARGE_WIDTH) for width in widths), detail)]


def width_findings(tab, width, want_states, got, app="writer"):
    """Return v3 acceptance findings for one measured tab.

    ``got`` supplies logical-pixel ``banner``, ``available_banner_width`` (the
    post-group remainder, including the banner but excluding its 8 px gap),
    ``content_available_width``, ``content_width``, ``ribbon_box``, and groups.
    Each group supplies ``box``, ``caption_box``, visual ``blocks``,
    ``has_tall_block``, ``has_large``, ``has_small``, categorized
    ``item_sizes`` (large, labelled_small, widgets), counts for
    stacked-small-item ``columns`` (the Clipboard large Paste block is not a
    small-item column), and ``large_button_widths``.
    Missing geometry is a failure because a unit-level default cannot establish
    runtime acceptance.
    """
    tag = f"[{app} {tab} {width}]"
    groups = got.get("groups") or {}
    states = {key: value.get("state") for key, value in groups.items()}
    diff = compare_states(want_states, {key: {"state": state} for key, state in states.items()})
    out = [(f"{tag} ladder states (info)", None, diff or states)]
    missing_groups = got.get("missing_groups")
    out.append((f"{tag} all manifest group captions are measured",
                missing_groups == [], missing_groups if missing_groups is not None else "missing_groups unsupported"))

    available = got.get("available_banner_width")
    banner = got.get("banner")
    if available is None or banner is None:
        out.append((f"{tag} elastic banner uses measured available space", False,
                    {"available": available, "banner": banner}))
    else:
        expected_width, expected_height = expected_banner(available)
        banner_gap = got.get("banner_gap")
        banner_right_gap = got.get("banner_right_gap")
        gap_ok = banner_gap is not None and (banner_gap >= 8 - TOLERANCE if expected_width == BANNER_MAX_WIDTH
                                             else _near(banner_gap, 8))
        ok = (_near(banner[2], expected_width) and _near(banner[3], expected_height)
              and BANNER_MIN_WIDTH - TOLERANCE <= banner[2] <= BANNER_MAX_WIDTH + TOLERANCE
              and gap_ok and banner_right_gap is not None and _near(banner_right_gap, 0))
        out.append((f"{tag} elastic banner {expected_width}x{expected_height}", ok,
                    {"available": available, "banner": list(banner[2:]), "gap": banner_gap,
                     "right_gap": banner_right_gap}))

    out.extend(_group_geometry_findings(tag, groups))
    out.extend(_sparse_findings(tag, got))
    out.extend(_content_findings(tag, got))
    return out


def monotonic_findings(levels, tab, app="writer"):
    """Informational findings: each group's ladder level never drops as width grows."""
    out = []
    for key, series in levels.items():
        states = [state for _width, state in sorted(series)]
        ok = is_monotonic(states) if all(state in LEVEL for state in states) else False
        out.append((f"[{app} {tab}] {key} is monotonic (info)", None, "" if ok else states))
    return out
