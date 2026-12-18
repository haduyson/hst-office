# SPDX-License-Identifier: AGPL-3.0-only
"""Phase 10 spacing sweep: plan and guard.

plan  TREE FILES OUT.tsv   for every .ui in FILES (paths relative to TREE): each container with open spacing findings
                           (rulebook lint, exceptions applied), the line of its <object>, the property to change, the
                           current value and the target (bordered pairs: RowGap 6 down, 6 across; other stacked
                           controls: MinGap 4), minus what margins already give.
guard BASE WORK PLAN.tsv [planned]   every changed .ui differs from BASE only in spacing property lines, and each planned
                           container now has exactly the planned value; nothing else changed.
"""
import csv
import difflib
import os
import re
import sys

from lxml import etree

sys.path.insert(0, "/home/wt-coat-p10/tests/unit")
import test_ui_layout_rulebook as lint  # noqa: E402

AXIS_PROP = {("grid", True): "row-spacing", ("grid", False): "column-spacing"}
SPACING_LINE = re.compile(r'^\s*<property name="(row-spacing|column-spacing|spacing|row_spacing|column_spacing)">'
                          r'-?\d+</property>\s*$')


def containers(root):
    for obj in root.iter("object"):
        cls = obj.get("class", "")
        if cls in ("GtkGrid", "GtkTable"):
            yield obj, "grid"
        elif cls in lint.BOXES:
            yield obj, "box"


def current(obj, family, vertical):
    if family == "grid":
        value = lint.prop(obj, "row-spacing" if vertical else "column-spacing")
        return value, lint.as_int(value)
    value = lint.prop(obj, "spacing")
    if value is None and "ButtonBox" in obj.get("class"):
        return None, lint.BUTTON_SPACING
    return value, lint.as_int(value)


def plan_file(tree, rel, exceptions):
    path = os.path.join(tree, rel)
    root = etree.parse(path).getroot()
    rows = []
    for obj, family in containers(root):
        found = lint.grid_findings(rel, obj) if family == "grid" else lint.box_findings(rel, obj)
        found = [f for f in found if f["rule"] in ("min-gap", "row-gap", "list-gap")]
        if not found:
            continue
        for vertical in (True, False):
            axis = [f for f in found if f["detail"].endswith("down" if vertical else "across")]
            if family == "box" and not axis:
                continue
            open_items = [f for f in axis if not lint.excepted(f, exceptions)]
            if not open_items:
                continue
            raw, spacing = current(obj, family, vertical)
            need = spacing
            special = []
            for f in open_items:
                gap = int(f["detail"].split()[0])
                extra = gap - spacing  # what margins give
                target = 4 if f["rule"] == "list-gap" else 6
                need = max(need, target - extra)
                if extra:
                    special.append(f"margins {extra:+d} for {' / '.join(f['between'])}")
            kept = [f for f in axis if lint.excepted(f, exceptions)]
            if kept:
                special.append("excepted pairs in the same container/axis: " +
                               "; ".join(' / '.join(f['between']) for f in kept))
            prop_name = AXIS_PROP[(family, vertical)] if family == "grid" else "spacing"
            rows.append({"file": rel, "line": obj.sourceline, "id": obj.get("id") or "", "class": obj.get("class"),
                         "property": prop_name, "current": "unset" if raw is None else raw, "target": need,
                         "findings": len(open_items),
                         "pairs": " | ".join(f"{f['rule']} {f['detail']}: {' / '.join(f['between'])}"
                                             for f in open_items),
                         "special": "; ".join(special)})
    return rows


def plan(tree, files, out):
    exceptions = lint.load_exceptions()
    with open(files, encoding="utf-8") as handle:
        names = [line.strip() for line in handle if line.strip()]
    rows = [row for rel in names for row in plan_file(tree, rel, exceptions)]
    fields = ["file", "line", "id", "class", "property", "current", "target", "findings", "pairs", "special"]
    with open(out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} changes in {len({r['file'] for r in rows})} files, "
          f"{sum(1 for r in rows if r['special'])} with notes -> {out}")


def guard(base, work, plan_path, scope="all"):
    with open(plan_path, encoding="utf-8") as handle:
        planned = list(csv.DictReader(handle, delimiter="\t"))
    by_file = {}
    for row in planned:
        by_file.setdefault(row["file"], []).append(row)
    problems = []
    changed = []
    for directory, _dirs, names in os.walk(work):
        if "/.git" in directory:
            continue
        for name in names:
            if not name.endswith(".ui"):
                continue
            rel = os.path.relpath(os.path.join(directory, name), work)
            if scope == "planned" and rel not in by_file:
                continue  # a batch run: other batches' files are not this guard's business
            with open(os.path.join(base, rel), encoding="utf-8") as a, open(os.path.join(work, rel), encoding="utf-8") as b:
                old, new = a.read().splitlines(), b.read().splitlines()
            if old != new:
                changed.append(rel)
                for line in difflib.unified_diff(old, new, lineterm="", n=0):
                    if line.startswith(("---", "+++", "@@")):
                        continue
                    if not SPACING_LINE.match(line[1:]):
                        problems.append(f"{rel}: non-spacing line changed: {line}")
    for rel in changed:
        if rel not in by_file:
            problems.append(f"{rel}: changed but not planned")
    for rel, rows in by_file.items():
        root = etree.parse(os.path.join(work, rel)).getroot()
        objects = {}
        for obj, family in containers(root):
            objects.setdefault((obj.get("id") or "", obj.get("class")), []).append((obj, family))
        for row in rows:
            candidates = objects.get((row["id"], row["class"]), [])
            if not row["id"]:
                # anonymous: same class, nearest <object> at or after the planned line (lines shift by insertions)
                candidates = sorted(candidates, key=lambda c: abs(c[0].sourceline - int(row["line"])))[:1]
            if len(candidates) != 1:
                problems.append(f"{rel}:{row['line']}: container {row['id'] or row['class']} not found once")
                continue
            obj, family = candidates[0]
            vertical = row["property"] != "column-spacing"
            if family == "box":
                vertical = lint.box_vertical(obj)
            _raw, value = current(obj, family, vertical)
            if value != int(row["target"]):
                problems.append(f"{rel}:{row['line']}: {row['id'] or row['class']} {row['property']} is {value}, "
                                f"planned {row['target']}")
    for p in problems:
        print(p)
    print(f"guard: {len(changed)} files changed, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    if sys.argv[1] == "plan":
        plan(*sys.argv[2:5])
    elif sys.argv[1] == "guard":
        sys.exit(guard(*sys.argv[2:6]))
    else:
        sys.exit(__doc__)
