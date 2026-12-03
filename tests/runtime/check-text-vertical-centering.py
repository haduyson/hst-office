#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Text must sit in the vertical centre of its field: measure every text field, combo box and spin field in the
screenshots made by text_vcenter_shots.py and fail when one is off by more than the tolerance.

Usage:
  check-text-vertical-centering.py --shots DIR [--tolerance PX] [--all] [--csv FILE]
      measure the <stem>-<natural|probe>.png/.json pairs in DIR (made on Linux or Windows)
  check-text-vertical-centering.py --instdir DIR --work DIR [--plugin gen|gtk3] [--theme light|dark] [case ...]
      Linux: start the office on $DISPLAY, make the shots into WORK/shots, then measure them

Editable fields showing the probe text are judged on their capital band (see text_vcenter_measure); --all also lists
buttons, tabs, list rows and labels, which are reported but not judged. Needs Pillow (system python)."""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from text_vcenter_measure import ROLES, measure  # noqa: E402
from text_vcenter_shots import EDITABLE_ROLES, probe_for  # noqa: E402

# a combo box or spin field is judged through its text child (its own box holds the button too)
JUDGED = {"TEXT", "COMBO_BOX", "SPIN_BOX"}


def clipped(row):
    """Ink lies against an edge of the field: a glyph may be cut by it (see text_vcenter_measure.edge_ink)."""
    return row["edge_ink"]


def rows_of(png, data, roles):
    from PIL import Image
    image = Image.open(png).convert("RGB")
    ox, oy = data["origin"]
    scale = data.get("scale", 100)
    rows = []
    for node in data["nodes"]:
        if node["role"] not in roles:
            continue
        x, y, w, h = node["box"]
        # fields: their own text only (their name is the label beside them); other controls show their name
        text = node.get("text") or "" if node["role"] in JUDGED else node.get("text") or node.get("name") or ""
        result = measure(image, (x - ox, y - oy, w, h), text)
        if result is None:
            continue
        rows.append(dict(node=node, text=text, scale=scale, **result))
    return rows


def report(shots, tolerance, everything, csv_path=None):
    failures, lines, seen = [], [], set()
    for png in sorted(glob.glob(os.path.join(shots, "*.png"))):
        stem = os.path.splitext(png)[0]
        if not os.path.exists(stem + ".json"):
            continue
        with open(stem + ".json", encoding="utf-8") as handle:
            data = json.load(handle)
        for row in rows_of(png, data, ROLES if everything else JUDGED):

            offset = row.get("offset_cap")
            role = row["node"]["role"]
            # judged: editable fields showing the probe their width calls for (known glyphs; read-only text views are
            # not fields). A field narrower than NARROW_WIDTH gets the capital alone, so no glyph is scrolled out.
            judged = (role in EDITABLE_ROLES and row["node"].get("editable") and offset is not None and row["bordered"]
                      and row["text"] == probe_for(row["node"]["box"][2], row["scale"]))
            # a judged field with ink against its edge is not judged: its probe scrolled a glyph out of view
            cut = judged and clipped(row)
            judged = judged and not cut
            # a spin typed into on its own shot ("-typed<k>") repeats the judged fields of its case: each once
            key = (re.sub(r"-typed\d+", "", stem), tuple(row["node"]["box"]))
            if judged:
                if key in seen:
                    continue
                seen.add(key)
            bad = judged and abs(offset) > tolerance
            line = (f"{os.path.basename(stem)}\t{role}\t{row['text'][:40]!r}\tbox {row['node']['box'][2]}x{row['node']['box'][3]}"
                    f"\tframe {row['frame_top']}..{row['frame_bottom']}"
                    f"\tcap {row.get('cap_top', '-')}..{row.get('cap_bottom', '-')}\toffset_cap {offset if offset is not None else '-'}"
                    f"\tink {row['ink_top']}..{row['ink_bottom']}\toffset_ink {row['offset_ink']}"
                    + ("\tBAD" if bad else "") + ("\tCLIPPED?" if cut else ""))
            lines.append((os.path.basename(stem), role, row["text"][:40], row["node"]["box"][2],
                          row["frame_bottom"] - row["frame_top"] - 1, offset, row["offset_ink"],
                          bad if judged else None, cut))
            if bad or cut or everything:
                print(line)
            if bad:
                failures.append(line)
    if csv_path:
        import csv
        with open(csv_path, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["shot", "role", "text", "box_width", "inner_height", "offset_cap", "offset_ink", "bad",
                             "clipped"])
            writer.writerows(lines)
    judged = [line for line in lines if line[7] is not None]
    cut = [line for line in lines if line[8]]
    print(f"{len(judged)} fields judged, {len(failures)} off centre by more than {tolerance} px; "
          f"{len(cut)} probe fields not judged because ink lies against their edge (the probe scrolled a glyph out)")
    return 1 if failures else 0


def shoot_linux(args):
    """Run text_vcenter_shots.py with the office's python on the current display."""
    out = os.path.join(args.work, "shots")
    env = dict(os.environ, HST_VCLPLUGIN=args.plugin)
    python = os.path.join(args.instdir, "program", "python")
    cmd = [python, os.path.join(HERE, "text_vcenter_shots.py"), "--instdir", args.instdir,
           "--work", os.path.join(args.work, "office"), "--out", out, "--theme", args.theme,
           "--label", f"linux-{args.plugin}-{args.theme}"] + args.cases
    subprocess.run(cmd, env=env, check=False, timeout=1800)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--shots")
    parser.add_argument("--instdir")
    parser.add_argument("--work")
    parser.add_argument("--plugin", default="gen", choices=["gen", "gtk3"])
    parser.add_argument("--theme", default="light", choices=["light", "dark"])
    parser.add_argument("--tolerance", type=float, default=1.0)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--csv")
    parser.add_argument("cases", nargs="*")
    args = parser.parse_args()
    if not args.shots:
        if not (args.instdir and args.work):
            parser.error("--shots, or --instdir with --work")
        args.shots = shoot_linux(args)
    return report(args.shots, args.tolerance, args.all, args.csv)


if __name__ == "__main__":
    sys.exit(main())
