#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Check the layout of the four HST ribbons (owner decision of 13/11/2026).

Usage: scripts/patches/check-ribbon-layout.py --tree DIR      (a tree with the whole series applied)
       scripts/patches/check-ribbon-layout.py --shots DIR     (ribbon screenshots [win-]<app>-w<width>-<tab>.png)

--tree checks generated v3 groups against data/ribbon/ribbon-layout.json. Older trees without generated groups keep
the legacy ribbon_layout_rules.py checks. --shots measures every screenshot: a
body of --body px (default 106), the groups' caption line at one height (+-1 px) in every shot, separators 1 px
wide from 6 px under the body's top to 6 px over its bottom, the banner at least --min-banner px wide (default 200;
260 logical px, a little less where its artwork is white), and warns where --warn-room px (default 150) stay empty
right of the groups (a folded group there breaks the regrow rule, tests/unit/test_ribbon_regrow.py).
Exit code 0 when everything holds, 1 otherwise, 2 on a usage or read error.
"""
import argparse
import collections
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ribbon_layout_rules as R  # noqa: E402

SHOT = re.compile(r"^(?:win-)?(?P<app>[a-z]+)-w(?P<width>\d+)-.+\.png$")  # win-: shots taken on Windows
BAND = (62, 146)  # rows of the ribbon's group area in a screenshot of the window's top (tab row above)
SEPARATOR_INSET = 6  # px between a separator and the top or bottom of the body (mockup geometry_px)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAYOUT = os.path.join(ROOT, "data", "ribbon", "ribbon-layout.json")
APP_IDS = {"Writer": "writer", "Sheets": "sheets", "Slides": "slides", "Draw": "draw"}


def _prop(obj, name):
    found = obj.find(f"property[@name='{name}']")
    return None if found is None else found.text


def generated_failures(full, app, manifest):
    """Static v3 contract failures; manifest supplies structure, never measured geometry."""
    root = ET.parse(full).getroot()
    objects = [obj for obj in root.iter("object") if obj.get("id")]
    by_id = collections.defaultdict(list)
    for obj in objects:
        by_id[obj.get("id")].append(obj)
    failures = [f"duplicate object id {ident} ({len(found)} occurrences)"
                for ident, found in sorted(by_id.items()) if len(found) != 1]
    for relation in root.iter("relation"):
        target = relation.get("target")
        if target and target not in by_id:
            failures.append(f"relation target {target} does not exist")
    expected = [group for tab in manifest[app]["tabs"] for group in tab["groups"]]
    for group in expected:
        found = by_id.get(group["id"], [])
        if len(found) != 1:
            failures.append(f"manifest group {group['id']} has {len(found)} matching grids")
            continue
        grid = found[0]
        if grid.get("class") != "GtkGrid":
            failures.append(f"manifest group {group['id']} is {grid.get('class')}, expected GtkGrid")
        required = {"row-spacing": "2", "column-spacing": "4", "margin-top": "6",
                    "margin-bottom": "2", "valign": "fill"}
        for name, value in required.items():
            if _prop(grid, name) != value:
                failures.append(f"{group['id']} {name}={_prop(grid, name)!r}, expected {value!r}")
        row_ids = {obj.get("id") for obj in grid.findall("child/object")
                   if obj.get("id", "").startswith(f"bxHstLayout{group['id']}Row")}
        wanted_rows = {f"bxHstLayout{group['id']}Row{row}" for row in range(3)}
        if row_ids != wanted_rows:
            failures.append(f"{group['id']} generated row boxes {sorted(row_ids)}, expected {sorted(wanted_rows)}")
    return failures


def check_tree(tree):
    failures = 0
    with open(LAYOUT, encoding="utf-8") as handle:
        data = json.load(handle)
    manifest = {app["id"]: app for app in data["apps"]}
    for app, path in R.RIBBONS.items():
        full = os.path.join(tree, path)
        root = ET.parse(full).getroot()
        generated = any(obj.get("id", "").startswith("bxHstLayout") for obj in root.iter("object"))
        if generated:
            broken = generated_failures(full, APP_IDS[app], manifest)
            failures += len(broken)
            for text in broken:
                print(f"{app}: v3: {text}")
        else:
            for group, rule, items, text in R.check_root(root):
                failures += 1
                print(f"{app} {group.tab} {group.id}: {rule}: {text} ({', '.join(item.id for item in items)})")
    print(f"ribbon layout: {failures} broken rule(s) in {len(R.RIBBONS)} ribbons")
    return failures


def page_colour(image):
    """Colour of the ribbon page (theme dependent): the commonest one of its left margin, before the first group."""
    from collections import Counter
    pixels = image.load()
    top, bottom = BAND
    return Counter(pixels[x, y][:3] for x in range(9, 15) for y in range(top, bottom)).most_common(1)[0][0]


def plain_column(image, x, colour):
    pixels, (top, bottom) = image.load(), BAND
    return all(pixels[x, y][:3] == colour for y in range(top, bottom, 2))


def page_end(image):
    """x of the last column of the ribbon page (page colour all down the group band), left of the banner."""
    colour, x = page_colour(image), image.size[0] - 2
    while x > 0 and not plain_column(image, x, colour):
        x -= 1
    return x


def banner_width(image):
    """Width of the banner right of the page: the columns there in which some pixel of the group band differs
    from the window's background (the colour at the right edge; the banner's artwork may be white inside)."""
    width, _ = image.size
    pixels = image.load()
    top, bottom = BAND
    background = pixels[width - 2, top][:3]
    rows = range(top, bottom, 2)
    return sum(1 for x in range(page_end(image) + 1, width - 1)
               if any(pixels[x, y][:3] != background for y in rows))


def free_room(image):
    """Empty width at the right end of the ribbon page: the run of plain columns that ends where the page ends."""
    colour = page_colour(image)
    x = end = page_end(image)
    while x > 0 and plain_column(image, x, colour):
        x -= 1
    return end - x


def body(image):
    """(top, height) of the ribbon body: the longest run of the page colour down its left padding."""
    pixels, colour = image.load(), page_colour(image)
    x = 2 + next((x for x in range(image.size[0]) if pixels[x, sum(BAND) // 2][:3] == colour), 0)
    best, start = (0, 0), None
    for y in range(image.size[1] + 1):
        if y < image.size[1] and pixels[x, y][:3] == colour:
            start = y if start is None else start
        elif start is not None:
            best, start = max(best, (start, y - start), key=lambda run: run[1]), None
    return best


def caption_line(image, top, height):
    """Caption baseline (row from the body's top): the lowest row of the caption band with 40 % of the dark pixels
    of its darkest row (descenders hold few)."""
    pixels, end = image.load(), page_end(image)
    rows = range(top + height - 24, top + height)
    counts = [sum(1 for x in range(end) if sum(pixels[x, y][:3]) < 3 * 140) for y in rows]
    peak = max(counts, default=0)
    return max((y - top for y, n in zip(rows, counts) if peak and n >= 0.4 * peak), default=None)


def separators(image, top, height):
    """(x, width, first row, last row) of the group separators: lines of the page off its colour from 15 % to 85 %
    of the body's height (a gallery's border ends higher), not from its top to its bottom (the page's end)."""
    pixels, colour, end = image.load(), page_colour(image), page_end(image)
    left = next((x for x in range(end) if pixels[x, top + height // 2][:3] == colour), end)
    rows = range(top + height * 15 // 100, top + height * 85 // 100)
    out = []
    for x in (x for x in range(left, end) if all(pixels[x, y][:3] != colour for y in rows)):
        column = [pixels[x, y][:3] != colour for y in range(top, top + height)]
        if out and out[-1][0] + out[-1][1] == x:
            out[-1][1] += 1
        elif not (column[0] and column[-1]):
            out.append([x, 1, column.index(True), len(column) - 1 - column[::-1].index(True)])
    return [tuple(line) for line in out]


def geometry_failures(name, image, expected, captions):
    """Body and separator failures of one screenshot; its caption line goes into captions."""
    top, height = body(image)
    if abs(height - expected) > 1:
        return [f"{name}: ribbon body {height} px high (expected {expected})"]
    out = []
    for x, width, first, last in separators(image, top, height):
        if width != 1 or abs(first - SEPARATOR_INSET) > 1 or abs(height - 1 - last - SEPARATOR_INSET) > 1:
            out.append(f"{name}: separator at x {x}: {width} px wide, rows {first}-{last} of {height}")
    captions[name] = caption_line(image, top, height)
    return out


def caption_failures(captions):
    """Screenshots whose caption line is more than 1 px off the commonest one."""
    values = sorted(line for line in captions.values() if line is not None)
    common = max(set(values), key=values.count) if values else 0
    return [f"{name}: caption line at row {line} of the body (the others at {common})"
            for name, line in sorted(captions.items()) if line is not None and abs(line - common) > 1]


def check_shots(folder, minimum, room, expected_body=106):
    try:
        from PIL import Image
    except ImportError:
        print("--shots needs Pillow (python3-pil)", file=sys.stderr)
        return None
    failures = checked = warnings = 0
    captions, geometry = {}, []
    for name in sorted(os.listdir(folder)):
        if not SHOT.match(name):
            continue
        checked += 1
        with Image.open(os.path.join(folder, name)) as image:
            rgb = image.convert("RGB")
            width, empty = banner_width(rgb), free_room(rgb)
            geometry += geometry_failures(name, rgb, expected_body, captions)
        if width < minimum:
            failures += 1
            print(f"{name}: banner {width} px wide (at least {minimum})")
        if empty >= room:  # a warning: a tab whose groups are all open may leave room; one with a folded group
            warnings += 1  # should not (fitByPriority opens every folded group that fits)
            print(f"{name}: warning: {empty} px empty right of the groups")
    geometry += caption_failures(captions)
    print("\n".join(geometry + [f"ribbon geometry: {len(geometry)} failure(s) (body, caption line, separators)"]))
    print(f"ribbon banner: {failures} of {checked} screenshot(s) without the banner; "
          f"{warnings} with at least {room} px empty right of the groups (look for a folded group there)")
    return failures + len(geometry) if checked else None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tree")
    parser.add_argument("--shots")
    parser.add_argument("--min-banner", type=int, default=200)
    parser.add_argument("--warn-room", type=int, default=150)
    parser.add_argument("--body", type=int, default=106)
    args = parser.parse_args()
    if not args.tree and not args.shots:
        parser.error("give --tree, --shots or both")
    failures = 0
    try:
        if args.tree:
            failures += check_tree(args.tree)
        if args.shots:
            result = check_shots(args.shots, args.min_banner, args.warn_room, args.body)
            if result is None:
                print(f"{args.shots}: no ribbon screenshot checked", file=sys.stderr)
                return 2
            failures += result
    except (OSError, ValueError) as error:
        print(f"cannot check the ribbon layout: {error}", file=sys.stderr)
        return 2
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
