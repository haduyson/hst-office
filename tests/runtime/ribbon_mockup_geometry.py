# SPDX-License-Identifier: AGPL-3.0-only
"""Derive v3 ribbon geometry from logical-pixel accessibility node boxes.

Nodes are ``(role, name, box, ancestor_boxes)``. Linux AT-SPI and Windows
MSAA provide the same shape. Mockup layout data identifies tabs, captions and
commands, but never supplies measured geometry.
"""

import json

from ribbon_mockup_rules import (BANNER_MIN_WIDTH, LEVEL, compare_states,  # noqa: F401 - re-exported
                                 is_monotonic)

RUNTIME_APP_IDS = {"writer": "writer", "calc": "sheets", "impress": "slides", "draw": "draw"}
LEGACY_TAB_IDS = {"home": "HomeLabel", "insert": "InsertLabel"}
CONTEXT_TAB_IDS = {
    "table": ("TableDesignLabel", "TableLabel"),
    "picture": ("ImageLabel",),
    "shape": ("DrawLabel",),
    "chart": ("ChartDesignLabel", "ChartFormatLabel"),
    "pivot": ("PivotLabel",),
    "header": ("HeaderFooterLabel",),
    "object": ("ObjectLabel",),
    "media": ("MediaLabel",),
    "form": ("FormLabel",),
    "three_d": ("3DObjectLabel",),
}

CAPTIONS_BY_APP = {
    "writer": {
        "home": {"clip": "Bảng tạm", "font": "Phông chữ", "para": "Đoạn văn", "edit": "Chỉnh sửa",
                 "viet": "Tiện ích Việt"},
        "insert": {"pages": "Trang", "tables": "Bảng", "illus": "Minh họa", "links": "Liên kết",
                   "comments": "Chú thích", "hf": "Đầu trang và chân trang", "text": "Văn bản",
                   "symbols": "Ký hiệu"},
    },
    "calc": {
        "home": {"clip": "Bảng tạm", "font": "Phông chữ", "align": "Căn chỉnh", "number": "Số",
                 "edit": "Chỉnh sửa", "cells": "Ô"},
        "insert": {"tables": "Bảng", "illus": "Minh họa", "charts": "Biểu đồ", "links": "Liên kết",
                   "comments": "Chú thích", "text": "Văn bản", "symbols": "Ký hiệu"},
    },
}
CAPTIONS = CAPTIONS_BY_APP["writer"]
FOLDED_BY_APP = {
    "writer": {"home": {"styles": "Kiểu"}},
    "calc": {"home": {"styles": "Kiểu", "cells": "Ô", "edit": "Chỉnh sửa"}},
}
FOLDED = FOLDED_BY_APP["writer"]

BUTTON_ROLES = ("push button", "toggle button", "push button menu", "menu button")
WIDGET_ROLES = ("combo box", "text", "spin button", "slider")
CONTROL_ROLES = BUTTON_ROLES + WIDGET_ROLES
CAPTION_MAX_H = 30
FOLDED_MIN_H = 70
LARGE_MIN_H = 40
ICON_ONLY_MAX_W = 34
GROUP_CONTENT_MIN_H = 20
RIBBON_CONTAINER_MAX_H = 230
GEOMETRY_TOLERANCE = 1
BANNER_GAP = 8


def _edges(box):
    return box[0], box[1], box[0] + box[2], box[1] + box[3]


def _contains(outer, inner, tolerance=GEOMETRY_TOLERANCE):
    left, top, right, bottom = _edges(outer)
    i_left, i_top, i_right, i_bottom = _edges(inner)
    return (i_left >= left - tolerance and i_top >= top - tolerance
            and i_right <= right + tolerance and i_bottom <= bottom + tolerance)


def _same(left, right, tolerance=GEOMETRY_TOLERANCE):
    return all(abs(a - b) <= tolerance for a, b in zip(left, right))


def _group_box(label):
    caption = label[2]
    candidates = [box for box in reversed(label[3]) if box is not None and _contains(box, caption)
                  and box[3] >= caption[3] + GROUP_CONTENT_MIN_H]
    return candidates[0] if candidates else None


def _inside_content(node, group_box, caption_box):
    box = node[2]
    return (_contains(group_box, box) and box[1] < caption_box[1]
            and box[3] > 0 and box[2] > 0)


def _dedupe_controls(nodes):
    """Keep one outer accessible control per visual item."""
    chosen = []
    for node in sorted(nodes, key=lambda item: item[2][2] * item[2][3], reverse=True):
        if any(_same(node[2], other[2]) or _contains(other[2], node[2]) for other in chosen):
            continue
        chosen.append(node)
    return sorted(chosen, key=lambda item: (item[2][0], item[2][1], item[1]))


def _columns_and_blocks(controls):
    tall = [node for node in controls if node[2][3] >= LARGE_MIN_H]
    short = [node for node in controls if node[2][3] < LARGE_MIN_H]
    columns = []
    for node in sorted(short, key=lambda item: (item[2][0], item[2][1])):
        box = node[2]
        column = next((entry for entry in columns if abs(entry[0] - box[0]) <= GEOMETRY_TOLERANCE), None)
        if column is None:
            column = [box[0], box[2], []]
            columns.append(column)
        column[2].append(box)
    blocks = [node[2] for node in tall]
    counts = []
    for _left, _width, boxes in columns:
        left = min(box[0] for box in boxes)
        top = min(box[1] for box in boxes)
        right = max(box[0] + box[2] for box in boxes)
        bottom = max(box[1] + box[3] for box in boxes)
        blocks.append((left, top, right - left, bottom - top))
        counts.append(len(boxes))
    blocks.sort(key=lambda box: (box[0], box[1]))
    return blocks, counts


def _state(buttons, folded):
    if folded or (len(buttons) == 1 and buttons[0][1][3] >= FOLDED_MIN_H):
        return "C"
    if any(box[3] >= LARGE_MIN_H for _name, box in buttons):
        return "L"
    if any(box[2] > 40 for _name, box in buttons):
        return "M"
    return "S"


def _legacy_specs(tab, app):
    return [{"key": key, "id": key, "cap": caption, "items": []}
            for key, caption in CAPTIONS_BY_APP.get(app, {}).get(tab, {}).items()]


def load_layout(path):
    """Load the generated mockup manifest used only for names and item kinds."""
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def app_tabs(layout, app, contextual=False):
    """Manifest tabs for one runtime app; contextual tabs require separate setup."""
    app_id = RUNTIME_APP_IDS.get(app, app)
    manifest_app = next((entry for entry in layout.get("apps", []) if entry.get("id") == app_id), None)
    if manifest_app is None:
        return []
    return [tab for tab in manifest_app.get("tabs", []) if bool(tab.get("ctx")) == contextual]


def tab_spec(layout, app, tab):
    """Resolve a manifest tab by legacy key, id or visible Vietnamese name."""
    wanted = LEGACY_TAB_IDS.get(tab, tab)
    return next((entry for entry in app_tabs(layout, app, contextual=False) + app_tabs(layout, app, contextual=True)
                 if entry.get("id") == wanted or entry.get("name") == wanted), None)


def context_tabs(layout, app, kind):
    """Contextual manifest tabs activated by an existing deterministic UNO fixture."""
    wanted = set(CONTEXT_TAB_IDS.get(kind, ()))
    return [tab for tab in app_tabs(layout, app, contextual=True) if tab.get("id") in wanted]


def _spec_key(spec, tab, app):
    for key, caption in CAPTIONS_BY_APP.get(app, {}).get(tab, {}).items():
        if caption == spec.get("cap"):
            return key
    return spec.get("key") or spec.get("id") or spec.get("cap")


def groups(nodes, tab, app="writer", specs=None):
    """Return measured groups; absent/disabled commands are not fabricated."""
    found = {}
    used_labels = set()
    for spec in specs or _legacy_specs(tab, app):
        caption = spec.get("cap")
        match = next(((index, node) for index, node in enumerate(nodes) if index not in used_labels
                      and node[0] == "label" and node[1] == caption and node[2][3] <= CAPTION_MAX_H), None)
        if match is None:
            continue
        label_index, label = match
        used_labels.add(label_index)
        group_box = _group_box(label)
        if group_box is None:
            continue
        controls = _dedupe_controls([node for node in nodes if node[0] in CONTROL_ROLES
                                     and _inside_content(node, group_box, label[2])])
        buttons = [(node[1], node[2]) for node in controls if node[0] in BUTTON_ROLES]
        blocks, columns = _columns_and_blocks(controls)
        large = [node[2] for node in controls if node[0] in BUTTON_ROLES and node[2][3] >= LARGE_MIN_H]
        labelled_small = [node[2] for node in controls if node[0] in BUTTON_ROLES
                          and node[2][3] < LARGE_MIN_H and node[2][2] > ICON_ONLY_MAX_W]
        widgets = [node[2] for node in controls if node[0] in WIDGET_ROLES]
        key = _spec_key(spec, tab, app)
        found[key] = {
            "state": _state(buttons, False),
            "box": group_box,
            "caption_box": label[2],
            "caption_bottom": label[2][1] + label[2][3],
            "buttons": buttons,
            "blocks": blocks,
            "columns": columns,
            "has_tall_block": bool(large or any(box[3] >= LARGE_MIN_H for box in widgets)),
            "has_large": bool(large),
            "has_small": any(node[0] in BUTTON_ROLES and node[2][3] < LARGE_MIN_H for node in controls),
            "item_sizes": {"large": [box[2:] for box in large],
                           "labelled_small": [box[2:] for box in labelled_small],
                           "widgets": [box[2:] for box in widgets]},
            "large_button_widths": [box[2] for box in large],
            "measured_controls": len(controls),
        }

    folded = FOLDED_BY_APP.get(app, {}).get(tab, {}) if specs is None else {
        _spec_key(spec, tab, app): spec.get("cap") for spec in specs
    }
    for key, caption in folded.items():
        if key in found:
            continue
        button = next((node for node in nodes if node[0] in BUTTON_ROLES and node[1] == caption
                       and node[2][3] >= FOLDED_MIN_H), None)
        if button is None:
            continue
        box = button[2]
        group_box = next((ancestor for ancestor in reversed(button[3]) if ancestor is not None
                          and _contains(ancestor, box) and ancestor[3] >= box[3]), box)
        found[key] = {"state": "C", "box": group_box, "caption_box": box,
                      "caption_bottom": box[1] + box[3],
                      "buttons": [(button[1], box)], "blocks": [box], "columns": [],
                      "has_tall_block": True, "has_large": False, "has_small": False,
                      "item_sizes": {"large": [], "labelled_small": [], "widgets": []},
                      "large_button_widths": [], "measured_controls": 1}
    return found


def named_box(nodes, name, roles=("panel", "push button", "toggle button", "label", "link")):
    node = next((node for node in nodes if node[1] == name and node[0] in roles), None)
    return node[2] if node else None


def _banner_node(nodes):
    return next((node for node in nodes if node[0] == "link" and node[2][2] > 100
                 and "— Tệp tin" not in node[1]), None)


def banner(nodes):
    node = _banner_node(nodes)
    return node[2] if node else None


def _ribbon_box(nodes, measured_groups, banner_node):
    required = [group["box"] for group in measured_groups.values()]
    if banner_node is not None:
        required.append(banner_node[2])
    if not required:
        return None
    candidates = []
    for node in nodes:
        candidates.extend(node[3])
        if node[0] in ("panel", "tool bar"):
            candidates.append(node[2])
    unique = []
    for box in candidates:
        if box is None or box[3] > RIBBON_CONTAINER_MAX_H or not all(_contains(box, item) for item in required):
            continue
        if not any(_same(box, old) for old in unique):
            unique.append(box)
    return min(unique, key=lambda box: box[2] * box[3]) if unique else None


def measure(nodes, tab, app="writer", specs=None):
    """Collect every v3 field supported by the accessibility tree.

    Unsupported fields are ``None`` and named in ``unsupported``; callers must
    preserve them so acceptance fails honestly.
    """
    measured_groups = groups(nodes, tab, app, specs)
    expected_keys = [_spec_key(spec, tab, app) for spec in (specs or _legacy_specs(tab, app))]
    missing_groups = [key for key in expected_keys if key not in measured_groups]
    banner_node = _banner_node(nodes)
    banner_box = banner_node[2] if banner_node else None
    ribbon = _ribbon_box(nodes, measured_groups, banner_node)
    unsupported = []
    if not measured_groups:
        unsupported.append("groups")
    unsupported.extend(f"group:{key}" for key in missing_groups)
    unsupported.extend(f"group:{key}:controls" for key, group in measured_groups.items()
                       if not group["measured_controls"])
    if banner_box is None:
        unsupported.append("banner")
    if ribbon is None:
        unsupported.extend(("ribbon_box", "available_banner_width", "content_available_width"))

    content_width = sum(group["box"][2] for group in measured_groups.values()) if measured_groups else None
    available_banner_width = None
    content_available_width = None
    banner_gap = None
    banner_right_gap = None
    if ribbon is not None and measured_groups:
        rightmost_group = max(group["box"][0] + group["box"][2] for group in measured_groups.values())
        available_banner_width = ribbon[0] + ribbon[2] - rightmost_group - BANNER_GAP
        content_available_width = ribbon[2] - BANNER_MIN_WIDTH - BANNER_GAP
        if banner_box is not None:
            banner_gap = banner_box[0] - rightmost_group
            banner_right_gap = ribbon[0] + ribbon[2] - banner_box[0] - banner_box[2]
    elif measured_groups:
        unsupported.extend(("available_banner_width", "content_available_width"))

    return {"groups": measured_groups, "missing_groups": missing_groups,
            "banner": banner_box, "ribbon_box": ribbon,
            "available_banner_width": available_banner_width,
            "banner_gap": banner_gap, "banner_right_gap": banner_right_gap,
            "content_available_width": content_available_width, "content_width": content_width,
            "unsupported": sorted(set(unsupported))}


def tab_geometry(nodes):
    tab_top = next((node[2][1] for node in nodes if node[0] == "page tab" and node[1] == "Trang đầu"), None)
    strip = next((node[2] for node in nodes if node[0] == "panel" and node[1] == "Thẻ tài liệu"), None)
    return tab_top, strip


def page_box(nodes, tab_top):
    """Legacy compatibility only; v3 acceptance uses measured ``ribbon_box``."""
    if tab_top is None:
        return None
    return next((node[2] for node in nodes if node[0] == "panel" and node[2][1] > tab_top
                 and node[2][2] >= 600 and node[2][3] >= 60), None)
