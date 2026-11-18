#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Apply the approved ribbon placement contract to existing command widgets.

The input tree must contain the complete patch series. Commands, menu models,
accelerators and accessible identities are retained; only their containers move.
"""
import argparse
import collections
import copy
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from ribbon_ux_lib_core import prop, set_prop, serialize_like

ROOT = Path(__file__).resolve().parents[2]
PATHS = dict(zip(('writer', 'sheets', 'slides', 'draw'), (
    'sw/uiconfig/swriter/ui/notebookbar.ui', 'sc/uiconfig/scalc/ui/notebookbar.ui',
    'sd/uiconfig/simpress/ui/notebookbar.ui', 'sd/uiconfig/sdraw/ui/notebookbar.ui')))
BUTTONS = {'GtkToolButton', 'GtkMenuToolButton', 'GtkToggleToolButton', 'GtkRadioToolButton'}


def command_key(obj):
    action = prop(obj, 'action-name')
    if action:
        return action[5:].split('?', 1)[0] if action.startswith('.uno:') else action
    return obj.get('id', '').split(':', 1)[0]


def visible(obj, parents, boundary):
    while obj is not boundary:
        if prop(obj, 'visible') == 'False':
            return False
        obj = parents[obj]
    return True


def commands(root):
    return collections.Counter((obj.get('id'), prop(obj, 'action-name'))
                               for obj in root.iter('object') if prop(obj, 'action-name'))


def attach(grid, obj, left, top, width=1, height=1):
    child = ET.SubElement(grid, 'child')
    child.append(obj)
    packing = ET.SubElement(child, 'packing')
    for name, value in [('left-attach', left), ('top-attach', top), ('width', width), ('height', height)]:
        set_prop(packing, name, str(value))


def balanced(items):
    columns = (len(items) + 2) // 3
    if not columns:
        return []
    base, extra = divmod(len(items), columns)
    out, offset = [], 0
    for column in range(columns):
        count = base + (column < extra)
        out.append(items[offset:offset + count])
        offset += count
    return out


def blocks(group, state='L', promoted=False):
    """Port the reference's effective kinds and packItems/packRun."""
    def effective(item):
        kind = item['kind']
        if kind in ('W', 'G') or item['k'] == 'Paste' or len(group['items']) == 1 and kind == 'L':
            return kind
        if state == 'L':
            return 'L' if promoted and kind in ('M', 'S') else kind
        return 'M' if state == 'M' and kind == 'L' else kind if state == 'M' else 'S'
    items = [dict(item, kind=effective(item)) for item in group['items']]
    if group.get('rows'):
        by_key = {item['k']: item for item in items}
        used = set(key for row in group['rows'] for key in row)
        return ([('tall', [item]) for item in items if item['k'] not in used]
                + [('row', [by_key.get(key) for key in row]) for row in group['rows']])
    out, small, at = [], [], None
    for item in items:
        if item['kind'] in ('L', 'G'):
            out.append(('tall', [item]))
        else:
            if at is None:
                at = len(out)
            small.append(item)
    if not small:
        return out
    labels = [item for item in small if item['kind'] == 'M']
    icons = [item for item in small if item['kind'] != 'M']
    widgets = any(item['kind'] == 'W' for item in icons)
    tall = bool(out)
    def rows(xs, labelled=False):
        size = (len(xs) + 2) // 3
        return [('row', [dict(item, kind='M') if labelled and item['kind'] == 'S' else item
                         for item in xs[i:i + size]]) for i in range(0, len(xs), size)]
    def cols(xs, labelled=False):
        return [('column', [dict(item, kind='M') if labelled and item['kind'] == 'S' else item
                            for item in column]) for column in balanced(xs)]
    if len(small) <= 3:
        run = rows(small, bool(labels)) if tall and len(small) < 3 else cols(small, bool(labels) or (widgets and len(icons) > 1))
    elif labels and not widgets and len(small) <= 6 and (len(icons) <= 2 or len(labels) == 1 and len(icons) <= 3):
        run = rows(small, True) if tall and len(small) % 3 else cols(small, True)
    elif (tall and (len(labels) % 3 or 0 < len(icons) < 3)) or len(labels) == 1:
        run = rows(small)
    else:
        parts = [icons, labels] if labels and icons and small.index(icons[0]) < small.index(labels[0]) else [labels, icons]
        run = []
        for part in parts:
            if part:
                run += cols(part) if part[0]['kind'] == 'M' or len(part) <= 3 else rows(part)
    return out[:at] + run + out[at:]


def style_widget(item, obj, parents):
    source = obj
    obj = copy.deepcopy(obj)
    kind = item['kind']
    if obj.get('class') in BUTTONS:
        # Controllers retain their toolbox identity, properties and child packing.
        parent = parents[parents[source]]
        controller = kind in ('W', 'G')
        siblings = [child for child in parent.findall('child/object') if child.get('class') in BUTTONS]
        ident = parent.get('id') if controller and siblings and siblings[0] is source else 'bxHstLayout' + obj.get('id')
        box = copy.deepcopy(parent) if controller else ET.Element('object', {'class': 'sfxlo-NotebookbarToolBox', 'id': ident})
        box.set('id', ident)
        for child in list(box.findall('child')):
            box.remove(child)
        for name, value in [('visible', 'True'), ('can-focus', 'False'), ('show-arrow', 'False'),
                            ('toolbar-style', 'both' if kind == 'L' else 'both-horiz' if kind == 'M' else 'icons'),
                            ('icon_size', '5' if item['k'] == 'Paste' else '3' if kind == 'L' else '1'),
                            ('valign', 'start'), ('halign', 'start')]:
            set_prop(box, name, value)
        child = copy.deepcopy(parents[source])
        for old in list(child.findall('object')):
            child.remove(old)
        child.insert(0, obj)
        box.append(child)
        if kind == 'W':
            set_prop(box, 'width-request', str(item['w']))
        return box
    label = prop(obj, 'label')
    if kind == 'S' and label:
        if not prop(obj, 'tooltip-text'):
            source = obj.find("property[@name='label']")
            tip = copy.deepcopy(source); tip.set('name', 'tooltip-text'); obj.insert(0, tip)
        # Keep the source label for promotion and accessibility. Runtime hides its paint.
    set_prop(obj, 'image-position', 'top' if kind == 'L' else 'left')
    set_prop(obj, 'valign', 'start')
    set_prop(obj, 'vexpand', 'False')
    return obj


def apply_layout(root, app):
    before = commands(root)
    parents = {child: parent for parent in root.iter() for child in parent}
    objects = {obj.get('id'): obj for obj in root.iter('object')}
    for tab in app['tabs']:
        for spec in tab['groups']:
            grid = objects[spec['id']]
            caption, separator, leftovers, labels = [], [], [], []
            for child in list(grid.findall('child')):
                obj = child.find('object')
                if obj is None:
                    continue
                if obj.get('class') == 'GtkSeparator':
                    separator.append(copy.deepcopy(obj))
                elif obj.get('class') == 'GtkLabel' and any(
                        relation.get('target') != spec['id'] for relation in obj.findall(".//relation[@type='label-for']")):
                    labels.append(copy.deepcopy(obj))
                elif obj.get('class') == 'GtkLabel' or obj.find(".//object[@class='GtkLabel']") is not None:
                    caption.append(copy.deepcopy(obj))
                grid.remove(child)
            pool = collections.defaultdict(list)
            original = objects[spec['id']]
            # The original tree's parent links remain usable after detaching containers.
            for obj in parents:
                if obj.tag != 'object' or not (obj.get('class') in BUTTONS or obj.get('class') == 'svtlo-ManagedMenuButton'):
                    continue
                ancestor = obj
                while ancestor in parents and ancestor is not original:
                    ancestor = parents[ancestor]
                if ancestor is original and not obj.get('id', '').startswith('btnHstLaunch'):
                    if visible(obj, parents, original):
                        pool[command_key(obj)].append(obj)
                    else:
                        leftovers.append(copy.deepcopy(obj))
            for item in spec['items']:
                if not pool[item['k']]:
                    # Solutions and token setup move into Extensions in the approved placement.
                    matches = [obj for obj in parents if obj.tag == 'object' and prop(obj, 'action-name') == item['k']]
                    if len(matches) != 1:
                        raise ValueError(f"{app['id']}/{tab['id']}/{spec['id']}: cannot locate {item['k']}")
                    obj = matches[0];pool[item['k']].append(obj)
                    parents[obj].remove(obj)
            if any(len(pool[item['k']]) != 1 for item in spec['items']):
                raise ValueError(f"Ambiguous command in {app['id']}/{spec['id']}")
            x, row, row_start, row_width = 0, 0, 0, 0
            widget_ids = {}
            row_boxes = set()
            for mode, items in blocks(spec):
                if mode != 'row' and row:
                    x = row_start + row_width;row = 0;row_width = 0
                if mode == 'row' and row == 0:
                    row_start = x
                column_x = row_start if mode == 'row' else x
                row_box = None
                if mode == 'row':
                    row_box = ET.Element('object', {'class': 'GtkBox', 'id': f"bxHstLayout{spec['id']}Row{row}"})
                    set_prop(row_box, 'visible', 'True')
                    set_prop(row_box, 'spacing', '0')
                    set_prop(row_box, 'halign', 'start')
                    set_prop(row_box, 'valign', 'start')
                    attach(grid, row_box, row_start, row)
                    row_boxes.add(row)
                for index, item in enumerate(items):
                    if item is None:
                        gap = ET.Element('object', {'class': 'GtkBox', 'id': f"bxHstLayout{spec['id']}Gap{row}_{index}"})
                        set_prop(gap, 'visible', 'True');set_prop(gap, 'width-request', '6')
                        ET.SubElement(row_box, 'child').append(gap)
                        continue
                    obj = pool[item['k']].pop()
                    widget = style_widget(item, obj, parents)
                    widget_ids[item['k']] = widget.get('id')
                    top = index if mode == 'column' else row if mode == 'row' else 0
                    if row_box is not None:
                        ET.SubElement(row_box, 'child').append(widget)
                    else:
                        attach(grid, widget, column_x, top, height=3 if mode == 'tall' else 1)
                    if mode != 'column':
                        column_x += 1
                if mode == 'row':
                    row_width = 1;row += 1
                else:
                    x = column_x if mode == 'tall' else x + 1
            if row:
                x = row_start + row_width
            for obj in caption:
                attach(grid, obj, 0, 3, width=max(1, x))
            for obj in separator:
                attach(grid, obj, x, 0, height=4)
            for obj in labels:
                set_prop(obj, 'visible', 'False')
                attach(grid, obj, 0, 0)
            for index in range(3):
                if index not in row_boxes:
                    box = ET.Element('object', {'class': 'GtkBox', 'id': f"bxHstLayout{spec['id']}Row{index}"})
                    set_prop(box, 'visible', 'False')
                    set_prop(box, 'spacing', '0')
                    set_prop(box, 'valign', 'start')
                    set_prop(box, 'halign', 'start')
                    attach(grid, box, 0, index)
            for obj in leftovers:
                box = ET.Element('object', {'class': 'sfxlo-NotebookbarToolBox', 'id': 'bxHstLayoutHidden' + obj.get('id')})
                set_prop(box, 'visible', 'False');ET.SubElement(box, 'child').append(obj)
                attach(grid, box, 0, 0)
            if any(pool.values()):
                raise ValueError(f"Unplaced commands in {app['id']}/{spec['id']}")
            for name, value in [('row-spacing', '2'), ('column-spacing', '4'), ('margin-top', '6'),
                                ('margin-bottom', '2'), ('valign', 'fill')]:
                set_prop(grid, name, value)
            spec['widgets'] = widget_ids
    # The command moved into Add-ins; its former empty group must not consume space.
    for obj in root.iter('object'):
        if obj.get('id') == 'gdExtensionHstSolutions':
            if any(prop(child, 'action-name') for child in obj.iter('object')):
                raise ValueError('Solutions group still owns a command')
            parents[parents[obj]].remove(parents[obj])
            break
    if commands(root) != before:
        raise ValueError(f"Command identity changed: {before - commands(root)}, {commands(root) - before}")
    ids = [obj.get('id') for obj in root.iter('object') if obj.get('id')]
    duplicates = [ident for ident, count in collections.Counter(ids).items() if count > 1]
    if duplicates:
        raise ValueError(f"Duplicate widget identities: {duplicates}")


def cells(group, state, promoted=False):
    out = []
    x = row = row_start = row_width = 0
    for mode, items in blocks(group, state, promoted):
        if mode != 'row' and row:
            x = row_start + row_width;row = row_width = 0
        if mode == 'row' and row == 0:
            row_start = x
        column_x = row_start if mode == 'row' else x
        for index, item in enumerate(items):
            if item is not None:
                out.append((group['widgets'][item['k']], item['kind'], column_x,
                            index if mode == 'column' else row if mode == 'row' else 0,
                            3 if mode == 'tall' else 1, row if mode == 'row' else -1,
                            item.get('w', 0)))
            else:
                out.append((f"bxHstLayout{group['id']}Gap{row}_{index}", 'X', column_x, row, 1, row, 6))
            if mode != 'column':
                column_x += 1
        if mode == 'row':
            row_width = 1;row += 1
        else:
            x = column_x if mode == 'tall' else x + 1
    return out


def header(data):
    lines = ['// Generated by scripts/patches/generate-ribbon-layout.py; do not edit.',
             '// SPDX-License-Identifier: MPL-2.0', '#pragma once', '#include <string_view>',
             'namespace hst::ribbon::layout {',
             'struct Cell { std::u16string_view id; char kind; int column, row, height, rowBox, width; int tiles[3]; };',
             'struct State { const Cell* cells; unsigned count; };',
             'struct Group { std::u16string_view module, id; State states[4]; bool fill, gallery; };']
    groups = []
    for app in data['apps']:
        module = PATHS[app['id']].split('/')[2]
        for tab in app['tabs']:
            for group in tab['groups']:
                name = 'g' + str(len(groups));states = []
                for index, (state, promoted) in enumerate([('L', False), ('M', False), ('S', False), ('L', True)]):
                    entries = cells(group, state, promoted)
                    ident = name + 's' + str(index)
                    lines.append(f'inline constexpr Cell {ident}[] = {{')
                    for id_, kind, col, row, height, row_box, width in entries:
                        item = next((i for i in group['items'] if group['widgets'][i['k']] == id_), {})
                        tiles = item.get('g', [0, [0, 0, 0]])[1]
                        lines.append(f'    {{ u"{id_}", \'{kind}\', {col}, {row}, {height}, {row_box}, {width}, {{ {", ".join(map(str, tiles))} }} }},')
                    lines.append('};')
                    states.append(f'{{ {ident}, {len(entries)} }}')
                fill = (not group.get('rows') and not group.get('nofill') and group['id'] != 'gdHomeClipboard'
                        and not any(i['kind'] == 'W' for i in group['items'])
                        and any(i['kind'] in ('M', 'S') for i in group['items']))
                gallery = any(i['kind'] == 'G' for i in group['items'])
                groups.append(f'    {{ u"{module}", u"{group["id"]}", {{ {", ".join(states)} }}, {str(fill).lower()}, {str(gallery).lower()} }},')
    lines += ['inline constexpr Group groups[] = {', *groups, '};', '}']
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tree', type=Path, required=True)
    parser.add_argument('--header', type=Path)
    args = parser.parse_args()
    data = json.loads((ROOT / 'data/ribbon/ribbon-layout.json').read_text())
    for app in data['apps']:
        path = args.tree / PATHS[app['id']]
        old = path.read_text();root = ET.fromstring(old)
        apply_layout(root, app)
        path.write_text(serialize_like(old, root))
        print(app['id'], 'placed', sum(len(tab['groups']) for tab in app['tabs']), 'groups, commands unchanged')
    if args.header:
        args.header.write_text(header(data))


if __name__ == '__main__':
    main()
