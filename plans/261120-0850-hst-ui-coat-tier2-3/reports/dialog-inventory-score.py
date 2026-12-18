#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Score and rank the tier-3 dialog candidates (phase 09) and write the inventory and the owner's list.

Score = 3 P + 3 R + 2 M + 1 K + 2 F + 2 L, every component in 0..1 (maximum 13):
  P  Office parity and popularity (by hand, 0-3 -> /3; the MS survey reports/dialogs-msoffice-survey-261104.md)
  R  HST ribbon: per module whose notebookbar.ui (after the series) has the dialog's commands, min(placements, 2)
     plus 1 for a group launcher (?Page=), divided by 2 and averaged over the dialog's modules (all four for app-wide
     and chart dialogs); capped at 1. Repeated copies of one button do not add up.
  M  menus: menubar.xml level 1 (1) and level 2 (0.5), context menus (0.5 per popupmenu file); min(1, n / 3)
  K  a default shortcut (Accelerators.xcu after the series, en-US values, or docs/SHORTCUTS-MSOFFICE.md)
  F  feedback: 1 for a dialog the owner or users asked to rework (an hst-dlg-* patch, the 3 px report); 0.5 for a
     mention in the UX audits, the MS survey or the backlog; by hand where noted
  L  measured breakage (tests/runtime/hst_dialog_layout_check.py, gen vi_VN 100 %, plus the static lint):
     0.5 for a gap < MinGap, 0.25 for clipped text, 0.25 for a static finding or row-gap, 0.5 for a hard fit
     failure; min(1, sum)

Usage: dialog-inventory-score.py --wt <worktree> --tree <patched .ui tree> --lint lint.json --runtime DIR [...]
       [--write-list]   (writes LIST into tests/runtime/hst_dialog_layout_cases.py of the worktree)
"""
import argparse
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

PLAN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEIGHTS = {"P": 3, "R": 3, "M": 2, "K": 1, "F": 2, "L": 2}
TAKE = 80  # owner decision D12
MODULE_DIRS = {"swriter": ["sw/uiconfig/swriter"], "scalc": ["sc/uiconfig/scalc"],
               "simpress": ["sd/uiconfig/simpress", "sd/uiconfig/sdraw"], "sdraw": ["sd/uiconfig/sdraw"]}
ALL_DIRS = ["sw/uiconfig/swriter", "sc/uiconfig/scalc", "sd/uiconfig/simpress", "sd/uiconfig/sdraw"]
CHART_MENU = "chart2/uiconfig"  # the chart's own menubar, shown while a chart is edited in any app
# commands that only lead to the dialog in a state (Close shows Save Changes? only for a modified document)
NOT_DIALOG_COMMANDS = {".uno:CloseDoc"}
# ribbon routes the notebookbar.ui does not show: menus a ribbon dropdown builds in C++ (per module)
EXTRA_RIBBON = {
    "paste-special": ({"sw/uiconfig/swriter": 1, "sd/uiconfig/simpress": 1, "sd/uiconfig/sdraw": 1},
                      "Dán ▾ (menu built in C++, hst-ribbon-ux-writer-commands.patch)"),
    "paste-special-sheets": ({"sc/uiconfig/scalc": 1}, "Dán ▾ (menu built in C++, sc cellsh1.cxx Calc clipboard)"),
}
# dialogs that belong together in one batch's work: both in or both out (the higher score decides)
PAIRS = [("row-height", "column-width")]
# controllers the literal-path index cannot see (the shell name is computed, or a page loads the file too)
CXX_EXTRA = {"page-style": ["sw/source/ui/fmtui/tmpdlg.cxx"],
             "insert-chart": ["chart2/source/controller/dialogs/dlg_CreationWizard.cxx"],
             "document-properties": ["sw/source/ui/dialog/docstdlg.cxx"]}
MODULE_PO = {"cui": "cui", "sw": "sw", "sc": "sc", "sd": "sd", "svx": "svx", "sfx2": "sfx2", "vcl": "vcl",
             "xmlsecurity": "xmlsecurity", "filter": "filter", "formula": "formula", "chart2": "chart2",
             "basctl": "basctl", "desktop": "desktop", "uui": "uui", "svtools": "svtools"}

# Office parity / popularity, 0-3 (3: daily dialog with a direct Word/Excel/PowerPoint twin; 2: weekly or a close
# twin; 1: rare or power-user; 0: no twin)
PARITY = {
    "character": 3, "paragraph": 3, "page-style": 3, "columns": 2, "borders": 3, "bullets-numbering": 3,
    "insert-table": 3, "table-properties": 3, "picture": 3, "frame": 1, "insert-break": 1, "page-number": 3,
    "insert-caption": 3, "insert-footnote": 2, "footnote-settings": 2, "word-count": 3, "table-of-contents": 3,
    "bookmark": 2, "fields": 2, "line-numbering": 1, "envelope": 2, "labels": 2, "mail-merge-wizard": 2,
    "bibliography-entry": 1, "section": 1, "writer-sort": 1, "text-to-table": 2, "autotext": 1,
    "paragraph-style": 2, "outline-numbering": 1, "watermark": 2, "title-page": 1, "index-entry": 1,
    "hyphenation": 1, "insert-rows-columns": 1, "split-table": 1, "split-cells": 2,
    "format-cells": 3, "sort": 3, "standard-filter": 2, "advanced-filter": 2, "insert-cells": 3, "delete-cells": 3,
    "manage-names": 2, "define-name": 2, "insert-name": 1, "validation": 3, "conditional-format": 3,
    "conditional-format-manager": 3, "sheet-page-setup": 3, "sheet-header-footer": 2, "insert-sheet": 1,
    "row-height": 3, "column-width": 3, "optimal-row-height": 1, "text-to-columns": 3, "goal-seek": 2,
    "pivot-table": 3, "share-document": 1, "insert-chart": 3, "chart-data-table": 1, "chart-type": 3,
    "chart-data-ranges": 3, "chart-format-selection": 3, "create-table": 3, "subtotals": 2, "fill-series": 2,
    "protect-sheet": 3, "paste-special-sheets": 3, "move-copy-sheet": 3, "rename-sheet": 1, "consolidate": 2,
    "solver": 2, "function-wizard": 3, "tab-color": 1, "show-sheet": 2, "print-ranges": 1, "remove-duplicates": 3,
    "data-form": 1, "merge-cells": 2, "define-db-range": 1, "sparkline": 2, "csv-export-options": 2,
    "sheets-text-format": 1,
    "position-size": 3, "line": 2, "area": 3, "text-attributes": 2, "slides-character": 3, "slides-paragraph": 3,
    "slide-properties": 3, "slides-header-footer": 3, "slide-show-settings": 3, "slide-design": 1,
    "custom-slide-show": 2, "photo-album": 2, "duplicate": 1, "interaction": 2, "fontwork": 2,
    "slides-insert-table": 3, "slides-table-properties": 2, "slides-bullets": 3, "animation-effect-options": 2,
    "snap-point": 0, "insert-layer": 0, "dimension-line": 0, "import-slides": 2,
    "find-replace": 3, "spelling": 3, "thesaurus": 2, "hyperlink": 3, "special-characters": 3, "paste-special": 3,
    "autocorrect": 2, "options": 3, "digital-signatures": 2, "document-properties": 2, "templates": 2,
    "new-style": 2, "macros": 2, "macro-selector": 1, "customize": 2, "zoom": 2, "go-to-page": 2, "export-pdf": 3,
    "password": 2, "save-changes": 3, "edit-dictionary": 1, "insert-ole-object": 1, "number-format": 2,
    "print-dialog": 1, "color-picker": 3, "compress-image": 2, "signature-line": 2, "alt-text": 2,
    "object-name": 1, "track-changes": 2, "document-recovery": 2, "about": 1, "save-as-template": 1, "versions": 1,
    "extension-manager": 1, "ribbon-customize": 2, "printer-setup": 1,
}
# Feedback by hand (overrides the automatic value when higher): (value, evidence)
FEEDBACK = {
    "page-style": (1, "owner 20/11: margin spin boxes 3 px apart (plan.md)"),
    "paragraph": (1, "owner 20/11: indent/spacing spin boxes 3 px apart (plan.md)"),
    "spelling": (0.5, "user screenshot docs/feedback/loiviet.jpeg (Vietnamese spelling marks)"),
    "options": (0.5, "runtime audit: Options 1104x822 on a 1600x1000 screen (codex-ux-audit-261031-runtime-review)"),
}
# Shells and pages the hst-dlg-* patches reworked on request -> feedback 1 for the dialogs that own or show them
FEEDBACK_SOURCES = ["docs/BACKLOG.md"]
AUDITS = ["plans/reports/codex-ux-audit-*.md", "plans/reports/ux-audit-*.md", "plans/reports/fable52-*-ribbon-ux-audit.md",
          "plans/reports/dialogs-msoffice-survey-261104.md", "plans/reports/dialogs-*-progress.md"]


def ui_rel_to_runtime(path):
    """sw/uiconfig/swriter/ui/x.ui -> modules/swriter/ui/x.ui (the name C++ loads)."""
    parts = path.split("/")
    if parts[1] == "uiconfig" and parts[2] != "ui":
        app = parts[2]
        if parts[0] in ("sw", "sc", "sd", "starmath", "chart2"):
            return f"modules/{app}/ui/{parts[-1]}"
        if parts[0] == "basctl":
            return f"modules/BasicIDE/ui/{parts[-1]}"
    prefix = {"sfx2": "sfx", "svtools": "svt", "xmlsecurity": "xmlsec"}.get(parts[0], parts[0])
    if parts[0] == "chart2":
        return f"modules/schart/ui/{parts[-1]}"
    return f"{prefix}/ui/{parts[-1]}"


def base(command):
    return command.split("?")[0]


def commands(case):
    return {base(c) for c in ([case.command] if case.command else []) + list(case.aliases)} - NOT_DIALOG_COMMANDS


def is_chart(key):
    return key == "insert-chart" or key.startswith("chart-")


def dirs_for(case, key=""):
    return ALL_DIRS if case.batch == "D" or is_chart(key) else MODULE_DIRS.get(case.factory, ALL_DIRS)


class Sources:
    def __init__(self, tree, wt, pristine):
        self.tree, self.wt, self.pristine = tree, wt, pristine
        self.ribbon, self.launch = {}, {}
        for d in ALL_DIRS:
            path = os.path.join(tree, d, "ui", "notebookbar.ui")
            text = open(path, encoding="utf-8").read()
            for value in re.findall(r'name="action[-_]name">([^<]+)<', text):
                self.ribbon.setdefault((d, base(value)), 0)
                self.ribbon[(d, base(value))] += 1
                if "?Page" in value:
                    self.launch[(d, base(value))] = self.launch.get((d, base(value)), 0) + 1
        self.menu = {}
        for d in ALL_DIRS + [CHART_MENU]:
            path = os.path.join(tree, d, "menubar", "menubar.xml")
            root = ET.parse(path).getroot()
            ns = "{http://openoffice.org/2001/menu}"

            def walk(node, depth, top):
                for child in node:
                    if child.tag == ns + "menupopup":
                        walk(child, depth, top)
                    elif child.tag in (ns + "menuitem", ns + "menu"):
                        cmd = child.get(ns + "id")
                        if depth >= 1 and cmd:
                            self.menu.setdefault((d, base(cmd)), []).append((depth, top))
                        if child.tag == ns + "menu":
                            walk(child, depth + 1, top or cmd)
            walk(root, 0, None)
        self.popup = {}
        for d in ALL_DIRS:
            for path in glob.glob(os.path.join(tree, d, "popupmenu", "*.xml")):
                for cmd in set(re.findall(r'menu:id="(\.uno:[A-Za-z]+)', open(path, encoding="utf-8").read())):
                    self.popup.setdefault((d, cmd), set()).add(os.path.basename(path)[:-4])
        acc = open(os.path.join(tree, "officecfg/registry/data/org/openoffice/Office/Accelerators.xcu"),
                   encoding="utf-8").read()
        self.keys = {}
        for key, block in re.findall(r'<node oor:name="([^"]+)" oor:op="replace">\s*<prop oor:name="Command">(.*?)</prop>',
                                     acc, re.S):
            for module, cmd in re.findall(r'xml:lang="en-US"(?: install:module="([^"]+)")?>(\.uno:[A-Za-z]+)', block):
                if module in ("", "unxwnt"):  # Windows and Linux keys; macOS has its own
                    self.keys.setdefault(cmd, set()).add(key)
        self.shortcut_doc = open(os.path.join(wt, "docs/SHORTCUTS-MSOFFICE.md"), encoding="utf-8").read()
        self.audits = []
        for pattern in AUDITS:
            for path in sorted(glob.glob(os.path.join("/home/office", pattern))):
                self.audits.append((os.path.relpath(path, "/home/office"), open(path, encoding="utf-8").read()))
        for rel in FEEDBACK_SOURCES:
            self.audits.append((rel, open(os.path.join(wt, rel), encoding="utf-8").read()))
        self.dlg_patches = {}
        for path in glob.glob(os.path.join(wt, "patches/libreoffice/hst-dlg-*.patch")) + \
                glob.glob(os.path.join(wt, "patches/libreoffice/hst-sheets-sheet-options-launcher.patch")):
            touched = set(re.findall(r"^\+\+\+ b/(\S+\.ui)", open(path, encoding="utf-8").read(), re.M))
            self.dlg_patches[os.path.basename(path)] = touched
        self.cxx = {}
        for line in open(os.path.join(os.path.dirname(tree), "ui-cxx-index.txt"), encoding="utf-8"):
            path, _n, ui = line.rstrip("\n").split(":", 2)
            if any(skip in path for skip in ("/qt5/", "/qa/", "jsdialog", "salvtables", "/uitest/")):
                continue
            self.cxx.setdefault(ui.strip('"'), set()).add(path[2:] if path.startswith("./") else path)
        for path in glob.glob(os.path.join(wt, "patches/libreoffice/*.patch")):
            current = None
            for line in open(path, encoding="utf-8", errors="replace"):
                if line.startswith("+++ b/"):
                    current = line[6:].strip()
                elif line.startswith("+") and current and current.endswith((".cxx", ".hxx")):
                    for ui in re.findall(r'"([a-z0-9/]+/ui/[A-Za-z0-9_-]+\.ui)"', line):
                        self.cxx.setdefault(ui, set()).add(current + " (HST patch)")
        self.po = {}

    def title(self, ui):
        """(English title, Vietnamese title) of the .ui's dialog from its title property and the vi catalogues."""
        path = os.path.join(self.tree, ui)
        try:
            root = ET.parse(path).getroot()
        except (ET.ParseError, OSError):
            return None, None
        for obj in root.iter("object"):
            if obj.get("class") in ("GtkDialog", "GtkMessageDialog", "GtkAssistant", "GtkWindow"):
                for prop in obj.findall("property"):
                    if prop.get("name") == "title" and prop.text:
                        context = prop.get("context") or ""
                        return prop.text, self.translate(ui.split("/")[0], context, prop.text)
        return None, None

    def translate(self, module, context, msgid):
        catalogue = self.catalogue(MODULE_PO.get(module, module))
        return catalogue.get((context, msgid)) or catalogue.get((context, None))

    def catalogue(self, module):
        if module in self.po:
            return self.po[module]
        table = {}
        po = f"/data/hst-upstream/libreoffice-26.8.3.1/translations/source/vi/{module}/messages.po"
        if os.path.exists(po):
            text = open(po, encoding="utf-8").read()
            for ctx, mid, mstr in re.findall(r'msgctxt "([^"]*)"\nmsgid "((?:[^"\\]|\\.)*)"\nmsgstr "((?:[^"\\]|\\.)*)"', text):
                if mstr:
                    table[(ctx, mid)] = mstr
                    table.setdefault((ctx, None), mstr)
        for overlay in (os.path.join(self.wt, "l10n/vi", module + ".jsonl"), os.path.join(self.wt, "l10n/vi-overrides.jsonl")):
            if not os.path.exists(overlay):
                continue
            for line in open(overlay, encoding="utf-8"):
                entry = json.loads(line)
                if entry.get("file", "").split("/")[0] != module or not entry.get("msgstr"):
                    continue
                table[(entry["msgctxt"], entry["msgid"])] = entry["msgstr"]
                table[(entry["msgctxt"], None)] = entry["msgstr"]
        self.po[module] = table
        return table


EXCEPTIONS = []


def excepted(item, exceptions):
    """Same matching as tests/unit/test_ui_layout_rulebook.py: file, rule, container, and the pair when given."""
    return any(e["file"] == item["file"] and e["rule"] == item["rule"] and
               e.get("container", "*") in ("*", item["container"]) and
               ("between" not in e or e["between"] == item["between"]) for e in exceptions)


def score_case(key, case, src, lint, runtime, runtime125):
    ev = {}
    cmds = commands(case)
    # R
    where, per_module = [], []
    dirs = dirs_for(case, key)
    extra, extra_note = EXTRA_RIBBON.get(key, ({}, ""))
    for d in dirs:
        occ = sum(src.ribbon.get((d, cmd), 0) for cmd in cmds) + extra.get(d, 0)
        launch = sum(src.launch.get((d, cmd), 0) for cmd in cmds)
        per_module.append(min(occ, 2) + min(launch, 1))
        for cmd in cmds:
            n, lnc = src.ribbon.get((d, cmd), 0), src.launch.get((d, cmd), 0)
            if n:
                where.append(f"{d.split('/')[-1]}:{cmd[5:]}×{n}" + (f" (↘{lnc})" if lnc else ""))
    if extra:
        where.append(extra_note)
    R = min(1.0, sum(per_module) / len(per_module) / 2) if per_module else 0.0
    ev["ribbon"] = where
    # M
    msum, mwhere = 0.0, []
    for d in dirs + ([CHART_MENU] if is_chart(key) else []):
        for cmd in cmds:
            for depth, top in src.menu.get((d, cmd), []):
                if depth <= 2:
                    msum += 1 if depth == 1 else 0.5
                    mwhere.append(f"{d.split('/')[-1]} {top[5:] if top else '?'}›{cmd[5:]} (L{depth})")
            pops = src.popup.get((d, cmd), set())
            msum += 0.5 * len(pops)
            if pops:
                mwhere.append(f"{d.split('/')[-1]} context: {', '.join(sorted(pops))}")
    M = min(1.0, msum / 3)
    ev["menus"] = mwhere
    # K
    keys = sorted({k for cmd in cmds for k in src.keys.get(cmd, ())})
    doc = [cmd for cmd in cmds if cmd in src.shortcut_doc]
    K = 1.0 if keys or doc else 0.0
    ev["shortcuts"] = keys[:4] + ([f"SHORTCUTS-MSOFFICE.md {', '.join(doc)}"] if doc else [])
    # F
    F, fwhere = 0.0, []
    files = set(case.ui) | set(case.uses)
    for patch, touched in src.dlg_patches.items():
        if touched & set(case.ui) or (touched & files and case.ui[0] in touched):
            F = 1.0
            fwhere.append(f"{patch} (reworked on request)")
    names = [os.path.basename(u)[:-3] for u in case.ui[:1]] + sorted(cmds)
    for rel, text in src.audits:
        hits = [n for n in names if re.search(r"(?<![A-Za-z])" + re.escape(n) + r"(?![A-Za-z])", text)]
        if hits:
            F = max(F, 0.5)
            fwhere.append(f"{rel}: {', '.join(hits[:2])}")
    if key in FEEDBACK and FEEDBACK[key][0] >= F:
        F = FEEDBACK[key][0]
        fwhere.insert(0, FEEDBACK[key][1])
    elif key in FEEDBACK:
        fwhere.insert(0, FEEDBACK[key][1])
    ev["feedback"] = fwhere[:5]
    # L
    static = [f for f in lint if f["file"] in case.ui and not excepted(f, EXCEPTIONS)]
    run = merged(runtime.get(key, []))
    lsum, lwhere = 0.0, []
    if run and run.get("pages"):
        finds = [dict(f, run=p.get("run", "")) for p in run["pages"] for f in p["findings"]]
        gaps = [f for f in finds if f["kind"] == "gap"]
        clips = [f for f in finds if f["kind"] == "clipped"]
        fits = [f for f in finds if f["kind"] == "fit" and not f.get("warning")]
        rows = [f for f in finds if f["kind"] == "row-gap"]
        def runs_of(found):  # the runs where these findings were measured
            return "+".join(sorted({f["run"] for f in found}))
        if gaps:
            lsum += 0.5
            lwhere.append(f"runtime ({runs_of(gaps)}): {len(gaps)} gap(s) < 4 px (min {min(f['px'] for f in gaps)} px)")
        if clips:
            lsum += 0.25
            lwhere.append(f"runtime ({runs_of(clips)}): {len(clips)} clipped text ({clips[0]['text'][:30]!r})")
        if fits:
            lsum += 0.5
            lwhere.append(f"runtime ({runs_of(fits)}): larger than {fits[0]['target']} ({fits[0]['size'][0]}x{fits[0]['size'][1]})")
        if rows:
            lwhere.append(f"runtime ({runs_of(rows)}): {len(rows)} row gap(s) < 6 px")
    elif run and run.get("error"):
        lwhere.append(f"runtime: {run['error'][:80]}")
    elif not case.command:
        lwhere.append("runtime: no automatic route (static only)")
    big = merged(runtime125.get(key, []))
    if big and big.get("pages"):
        fits = [f for p in big["pages"] for f in p["findings"] if f["kind"] == "fit"]
        hard = [f for f in fits if not f.get("warning")]
        if hard and not any("larger than" in w for w in lwhere):
            lsum += 0.5
        for f in hard[:1] + [f for f in fits if f.get("warning")][:1]:
            lwhere.append(f"runtime 125 %: {f['size'][0]}x{f['size'][1]} > {f['target']}"
                          + (" (report only)" if f.get("warning") else ""))
    if static or (run and any(f["kind"] == "row-gap" for p in run.get("pages", []) for f in p["findings"])):
        lsum += 0.25
        if static:
            rules = sorted({f["rule"] for f in static})
            lwhere.append(f"static: {len(static)} ({', '.join(rules)}) in {len({f['file'] for f in static})} .ui")
    L = min(1.0, lsum)
    ev["breakage"] = lwhere
    P = PARITY[key] / 3
    comps = {"P": P, "R": R, "M": M, "K": K, "F": F, "L": L}
    total = round(sum(WEIGHTS[c] * v for c, v in comps.items()), 2)
    sources = sum(bool(x) for x in (ev["ribbon"], ev["menus"], ev["shortcuts"], ev["feedback"],
                                      [w for w in lwhere if not w.startswith("runtime: no") and "error" not in w
                                       and "no dialog" not in w])) + (1 if PARITY[key] >= 2 else 0)
    en_title, vi_title = src.title(case.ui[0])
    gen = [r for r in runtime.get(key, []) if r.get("pages") and r.get("title") and r.get("run", "").startswith("gen-vi")]
    if gen or (run and run.get("title")):
        vi_title = (gen[0] if gen else run)["title"]
    cxx = sorted({c for ui in case.ui for c in src.cxx.get(ui_rel_to_runtime(ui), ())} | set(CXX_EXTRA.get(key, [])))
    return {"id": key, "batch": case.batch, "en": case.en, "en_title": en_title, "vi": vi_title,
            "command": case.command, "aliases": list(case.aliases), "ui": list(case.ui), "uses": list(case.uses),
            "cxx": cxx, "components": {c: round(v, 2) for c, v in comps.items()}, "score": total,
            "evidence": ev, "sources": sources, "measured": bool(run and run.get("pages"))}


def load_runtime(dirs):
    """{id: [result, ...]}: the check's per-dialog JSON files under the run directories (sub-directories included),
    newest first; for each run directory (a plugin, language and scale) only its newest result per dialog counts."""
    per_run = {}
    for directory in dirs:
        paths = [p for p in glob.glob(os.path.join(directory, "**", "*.json"), recursive=True)
                 if os.path.basename(p) != "summary.json" and "/work/" not in p]
        newest = {}
        for path in sorted(paths, key=os.path.getmtime):
            data = json.load(open(path, encoding="utf-8"))
            if "id" in data and (data.get("pages") or not newest.get(data["id"], {}).get("pages")):
                data["run"] = os.path.basename(os.path.normpath(directory))
                newest[data["id"]] = data
        for key, data in newest.items():
            per_run.setdefault(key, []).append(data)
    return per_run


def merged(results):
    """One result from several runs: every run's pages, the first title, an error only when no run measured it."""
    if not results:
        return None
    measured = [r for r in results if r.get("pages")]
    if not measured:
        return results[0]
    pages = [dict(p, run=r["run"]) for r in measured for p in r["pages"]]
    return {"id": measured[0]["id"], "title": measured[0].get("title"), "pages": pages,
            "runs": sorted({r["run"] for r in measured})}


# The name users know the dialog by, where the measured or catalogue title is not it (first step of a multi-step
# dialog, a title the selection fills in, a wrong shipped translation, no title in the .ui): (name, note for the owner)
VI_NAME = {
    "pivot-table": ("Bố trí bảng tổng hợp", "bước đầu tên “Chọn nguồn”"),
    "slides-insert-table": ("Chèn bảng", "gói đang hiện tiêu đề dịch sai “Chèn tệp tin” (cui newtabledialog), "
                                         "sửa ở phase 15"),
    "chart-format-selection": ("Định dạng lựa chọn", "tên lệnh; tiêu đề là tên phần tử đang chọn, ví dụ “Trục Y”"),
    "hyphenation": ("Gạch nối từ", None),
    "csv-export-options": ("Xuất tệp văn bản", "tiêu đề do mã đặt; .ui ghi “Nhập tệp tin”"),
    "animation-effect-options": ("Tùy chọn hiệu ứng", None),
    "versions": ("Phiên bản", "tên lệnh; tiêu đề có tên tài liệu"),
    "ribbon-customize": ("Tùy chỉnh Ribbon", "hộp thoại HST; tên theo thuật ngữ Office của bản dịch"),
    "dimension-line": ("Đường kích thước", None),
    "insert-rows-columns": ("Chèn hàng/cột", "hai lệnh, một hộp thoại"),
    "sheets-text-format": ("Ký tự / Đoạn văn (chữ trong hình)", None),
    "document-properties": ("Thuộc tính tài liệu", "tiêu đề có tên tài liệu: “Thuộc tính của …”"),
}


def display_title(title):
    """The dialog title without the parts the document fills in (style, cell, language, document name)."""
    if not title:
        return title
    title = title.replace("%PRODUCTNAME", "HST Office")
    # a parenthesis first: it may hold a colon ("Đầu/Chân trang (Kiểu dáng trang: Mặc định)")
    for pattern in (r"\s*\(.*\)$", r":\s.*$", r"\s+-\s+HST Office.*$", r"\s+cho\s+\$?[A-Z]+\$?\d+.*$",
                    r"\s+của\s+“.*”$"):
        title = re.sub(pattern, "", title)
    return title.strip()


def reason(row):
    parts = []
    c, ev = row["components"], row["evidence"]
    if c["P"] >= 1:
        parts.append("hộp thoại hằng ngày, có bản tương đương trong Word/Excel/PowerPoint")
    elif c["P"] >= 0.66:
        parts.append("có bản tương đương trong bộ tham chiếu")
    if ev["ribbon"]:
        count = sum(int(m.group(1)) for w in ev["ribbon"] for m in [re.search(r"×(\d+)", w)] if m)
        parts.append((f"ribbon {count} chỗ" if count else "ribbon (menu thả xuống)")
                     + (" + nút mở rộng nhóm" if any("↘" in w for w in ev["ribbon"]) else ""))
    if ev["menus"]:
        parts.append("menu/chuột phải")
    if ev["shortcuts"]:
        parts.append("có phím tắt")
    if c["F"] >= 1:
        parts.append("đã được yêu cầu làm lại")
    elif c["F"] > 0:
        parts.append("có trong báo cáo UX/khảo sát")
    if any(w.startswith("runtime") and "gap(s) < 4 px" in w for w in ev["breakage"]):
        parts.append("đo được khoảng hở < 4 px")
    if any(w.startswith("static") for w in ev["breakage"]):
        parts.append("lỗi tĩnh trong .ui")
    if any(w.startswith("runtime") and "clipped" in w for w in ev["breakage"]):
        parts.append("chữ bị sát/cắt")
    if any("larger than" in w or ("125 %" in w and "report only" not in w) for w in ev["breakage"]):
        targets = sorted({m.group(1) for w in ev["breakage"] for m in [re.search(r"larger than (\S+)", w)] if m})
        gtk_only = all("gtk3" in w.split("larger")[0] and "gen" not in w.split("larger")[0]
                       for w in ev["breakage"] if "larger than" in w)
        parts.append("không vừa màn hình " + ", ".join(targets) + (" (đo trên gtk3; gen vừa)" if gtk_only else ""))
    return "; ".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--wt", required=True)
    parser.add_argument("--tree", required=True)
    parser.add_argument("--lint", required=True)
    parser.add_argument("--runtime", action="append", default=[], help="run directories at 100 %")
    parser.add_argument("--runtime125", action="append", default=[], help="run directories at 125 %")
    parser.add_argument("--pristine", default="/data/hst-upstream/libreoffice-26.8.3.1-pristine")
    parser.add_argument("--write-list", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, os.path.join(args.wt, "tests", "runtime"))
    import hst_dialog_layout_cases as cases
    src = Sources(args.tree, args.wt, args.pristine)
    lint = json.load(open(args.lint, encoding="utf-8"))["findings"]
    EXCEPTIONS.extend(json.load(open(os.path.join(args.wt, "tests/unit/data/ui-layout-exceptions.json"),
                                     encoding="utf-8"))["exceptions"])
    runtime, runtime125 = load_runtime(args.runtime), load_runtime(args.runtime125)
    rows = [score_case(k, c, src, lint, runtime, runtime125) for k, c in cases.CANDIDATES.items()]
    rows.sort(key=lambda r: (-r["score"], -r["components"]["P"], r["id"]))
    for rank, row in enumerate(rows, 1):
        row["rank"] = rank
        row["listed"] = rank <= TAKE
        row["reason"] = reason(row)
        name, note = VI_NAME.get(row["id"], (None, None))
        row["vi_display"] = (name or display_title(row["vi"])) + (f" ({note})" if note else "")
    # the same title in two apps: the app from the English name tells them apart ("Thiết lập trang (Sheets)")
    seen = {}
    for row in rows:
        seen.setdefault(row["vi_display"], []).append(row)
    for same in seen.values():
        for row in same if len(same) > 1 else []:
            app = re.search(r"\((Sheets|Slides/Draw|Slides|Writer)\)", row["en"])
            if app:
                row["vi_display"] += f" ({app.group(1)})"
    by_id = {r["id"]: r for r in rows}
    for first, second in PAIRS:
        a, b = by_id[first], by_id[second]
        if a["listed"] != b["listed"]:
            inside, outside = (a, b) if a["listed"] else (b, a)
            # the pair goes in together when the one inside ranks in the list on its own merits; the lowest-ranked
            # other entry makes room
            victim = [r for r in rows if r["listed"] and r["id"] not in (first, second)][-1]
            victim["listed"], outside["listed"] = False, True
            outside["adjusted"] = f"vào cùng {inside['id']} (một cặp); thay {victim['id']}"
            victim["adjusted"] = f"nhường chỗ cho cặp {first}/{second}"
    listed = [r for r in rows if r["listed"]]
    # ownership: every .ui of the list in exactly one batch
    owner = {}
    for r in listed:
        for ui in r["ui"]:
            if ui in owner:
                raise SystemExit(f"{ui} owned by {owner[ui]} and {r['id']}")
            owner[ui] = r["id"]
    unowned = sorted({u for r in listed for u in r["uses"]} - set(owner))
    out = {"formula": "3P + 3R + 2M + 1K + 2F + 2L, components 0..1, max 13", "take": TAKE,
           "runtime": args.runtime, "runtime125": args.runtime125, "candidates": rows, "unowned_shared": unowned}
    reports = os.path.join(PLAN, "reports")
    with open(os.path.join(reports, "dialog-inventory.json"), "w", encoding="utf-8") as handle:
        json.dump(out, handle, ensure_ascii=False, indent=1)
    write_md(rows, unowned, os.path.join(reports, "dialog-inventory.md"))
    write_owner_list(listed, rows, os.path.join(PLAN, "dialog-list.md"))
    if args.write_list:
        path = os.path.join(args.wt, "tests", "runtime", "hst_dialog_layout_cases.py")
        text = open(path, encoding="utf-8").read()
        ids = [r["id"] for r in listed]
        block = "LIST = [\n" + "".join(f"    {i!r},\n" for i in ids) + "]"
        text = re.sub(r"LIST = \[[^\]]*\]", lambda _m: block, text, count=1)
        open(path, "w", encoding="utf-8").write(text)
    batches = {}
    for r in listed:
        batches[r["batch"]] = batches.get(r["batch"], 0) + 1
    print("listed", len(listed), "batches", dict(sorted(batches.items())), "cut-off score", listed[-1]["score"],
          "unowned shared", unowned)


def write_md(rows, unowned, path):
    lines = ["# Kiểm kê hộp thoại tầng 3 — xếp hạng đầy đủ (phase 09)", "",
             "Sinh bởi `reports/dialog-inventory-score.py`; dữ liệu máy đọc: `dialog-inventory.json`. "
             "Điểm = 3P + 3R + 2M + 1K + 2F + 2L (mỗi thành phần 0..1, tối đa 13). P parity (chấm tay), R ribbon, "
             "M menu/chuột phải, K phím tắt, F phản hồi, L hỏng bố cục đo được (gen, vi_VN, 100 %).", "",
             "| Hạng | Đợt | id | Tên (VI / EN) | Lệnh | Điểm | P R M K F L | Nguồn | Trong danh sách |",
             "|---:|:-:|---|---|---|---:|---|---:|:-:|"]
    for r in rows:
        c = r["components"]
        comp = " ".join(f"{c[k]:.2f}".rstrip("0").rstrip(".") for k in "PRMKFL")
        lines.append(f"| {r['rank']} | {r['batch']} | `{r['id']}` | {r['vi'] or '—'} / {r['en']} | "
                     f"`{r['command'] or (r['aliases'][0] if r['aliases'] else '—')}` | {r['score']:.2f} | {comp} | "
                     f"{r['sources']} | {'✓' if r['listed'] else ''} |")
    lines += ["", "## Bằng chứng và tệp từng mục", ""]
    for r in rows:
        ev = r["evidence"]
        lines += [f"### {r['rank']}. {r['vi'] or r['en']} / {r['en']} (`{r['id']}`, đợt {r['batch']}, {r['score']:.2f})", "",
                  f"- Lệnh: `{r['command'] or '—'}`" + (f"; cùng hộp thoại: {', '.join('`'+a+'`' for a in r['aliases'])}"
                                                      if r["aliases"] else ""),
                  f"- `.ui` sở hữu: {', '.join('`'+u+'`' for u in r['ui'])}"]
        if r["uses"]:
            lines.append(f"- `.ui` dùng chung (đợt khác sở hữu): {', '.join('`'+u+'`' for u in r['uses'])}")
        lines.append(f"- `.cxx` điều khiển: {', '.join('`'+c+'`' for c in r['cxx']) or '—'}")
        for label, keyname in (("Ribbon", "ribbon"), ("Menu", "menus"), ("Phím tắt", "shortcuts"),
                               ("Phản hồi", "feedback"), ("Bố cục", "breakage")):
            if ev[keyname]:
                lines.append(f"- {label}: {'; '.join(ev[keyname])}")
        lines.append("")
    if unowned:
        lines += ["## Tệp dùng chung không thuộc đợt nào", "", *[f"- `{u}`" for u in unowned], ""]
    open(path, "w", encoding="utf-8").write("\n".join(lines))


def write_owner_list(listed, rows, path):
    batch_names = {"A": "Writer và trang chữ/đoạn/trang/viền/vùng dùng chung (phase 11)",
                   "B": "Sheets và biểu đồ (phase 12)", "C": "Slides, Draw và hình vẽ (phase 13)",
                   "D": "Hộp thoại chung toàn ứng dụng (phase 14)"}
    lines = ["# Danh sách 80 hộp thoại làm lại bố cục (tầng 3) — chờ chủ dự án duyệt", "",
             "Đề xuất của phase 09 theo quyết định D12 (80 hộp thoại, 4 đợt). Xếp hạng theo điểm công khai "
             "3P + 3R + 2M + 1K + 2F + 2L (tối đa 13): P tương đương Word/Excel/PowerPoint và mức phổ biến, "
             "R có trên ribbon HST ở mỗi ứng dụng liên quan (tối đa 2 chỗ mỗi ứng dụng, nút mở rộng nhóm cộng 1; nhiều bản sao "
             "của cùng một nút không cộng dồn), M menu và menu chuột phải, K phím tắt, "
             "F phản hồi người dùng/chủ dự án, L lỗi bố cục đo được (khoảng hở < 4 px, chữ bị cắt, không vừa màn hình). "
             "Tên tiếng Việt là tiêu đề người dùng thấy trên gói thử (gen, vi_VN) hoặc bản dịch của tiêu đề.", "",
             "Chi tiết từng mục (tệp `.ui`, `.cxx`, bằng chứng): [reports/dialog-inventory.md](reports/dialog-inventory.md). "
             "Sổ quy tắc: [reports/layout-rulebook.md](reports/layout-rulebook.md).", ""]
    counts = {}
    for r in listed:
        counts[r["batch"]] = counts.get(r["batch"], 0) + 1
    lines.append("Số hộp thoại mỗi đợt: " + ", ".join(f"{b} {counts.get(b, 0)}" for b in "ABCD") + ".")
    lines.append("")
    for b in "ABCD":
        lines += [f"## Đợt {b} — {batch_names[b]}", "", "| Hạng | Tên tiếng Việt | English | Điểm | Lý do |",
                  "|---:|---|---|---:|---|"]
        for r in [r for r in listed if r["batch"] == b]:
            lines.append(f"| {r['rank']} | {r['vi_display'] or '—'} | {r['en']} | {r['score']:.2f} | {r['reason']} |")
        lines.append("")
    cut = [r for r in rows if not r["listed"]]
    lines += ["## Ứng viên không vào danh sách (để chủ dự án đổi nếu muốn)", "",
              "| Hạng | Tên tiếng Việt | English | Đợt | Điểm |", "|---:|---|---|:-:|---:|"]
    lines += [f"| {r['rank']} | {r['vi_display'] or '—'} | {r['en']} | {r['batch']} | {r['score']:.2f} |" for r in cut]
    lines.append("")
    open(path, "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
