# SPDX-License-Identifier: AGPL-3.0-only
"""Checks every visible main ribbon tab against the v3 geometry rules through Linux AT-SPI.

Usage: python3 tests/runtime/check-ribbon-mockup.py --instdir DIR [--display :281] [--out DIR] [--sweep-step 10]
All geometry is collected from showing accessibility nodes in logical pixels. Deterministic UNO objects, document
view commands and the real Calc Table dialog activate every contextual tab; failed setup remains an explicit failure.
Writes <out>/results.json and <out>/measured.json. Runs as the build user (dbus-run-session, AT-SPI); exit 1 on any FAIL.
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hst_gui  # noqa: E402
import ribbon_tabs_gui as gui  # noqa: E402
import ribbon_mockup_atspi as atspi  # noqa: E402
import ribbon_mockup_geometry as geo  # noqa: E402
from ribbon_contextual_objects import make_objects, park  # noqa: E402
from ribbon_mockup_contexts import (context_tab_id, make_context_target, mode_contexts,
                                    prepare_calc_table, target_kinds, unsupported_reason)  # noqa: E402
from ribbon_mockup_rules import monotonic_findings, width_findings  # noqa: E402

EXPECTED = {"writer": os.path.join(HERE, "ribbon-mockup-expected.json"),
            "calc": os.path.join(HERE, "ribbon-mockup-expected-sheets.json")}  # by app
APP = ["writer"]  # the app under test, set by main (writer: Writer; calc: Sheets)
LAYOUT = os.path.join(hst_gui.ROOT, "data", "ribbon", "ribbon-layout.json")
V3_WIDTHS = (1280, 1366, 1440, 1536, 1600, 1710, 1920, 2560)
ROWS = []
WINDOW = [None]  # AT-SPI window id of the office under test, set by main


def record(name, ok, detail=""):
    if ok is None:  # information or a measurement this tree cannot make: listed, never a failure
        ROWS.append({"check": name, "status": "SKIP", "detail": str(detail)})
        print(f"SKIP  {name}  {detail}", flush=True)
        return
    ROWS.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": str(detail)})
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}", flush=True)


def measure(tab):
    """All supported v3 geometry at one width of one visible tab."""
    nodes = atspi.ribbon_nodes()
    return geo.measure(nodes, tab["id"], APP[0], tab["groups"])


def check_width(tab, width, want_states, got):
    for name, ok, detail in width_findings(tab["id"], width, want_states, got, APP[0]):
        record(name, ok, detail)


def run_tab(display, tab, widths, expected, measured):
    tabs = {t[0]: t for t in gui.ribbon_tabs()}
    name = tab["name"]
    if name in tabs and not tabs[name][2]:
        gui.click(display, tabs[name][1])
        time.sleep(1)
    elif name not in tabs:
        record(f"[{APP[0]} {tab['id']}] tab is visible", False, name)
        return {}
    levels = {}
    for width in widths:
        gui.xdo(display, "windowsize", WINDOW[0], str(width), "900")
        time.sleep(3)
        got = measure(tab)
        key = f"{tab['id']}-{width}"
        measured[key] = got
        legacy = {"HomeLabel": "home", "InsertLabel": "insert"}.get(tab["id"])
        want = expected.get(f"{legacy}-{width}", {}).get("states", {}) if legacy else {}
        check_width(tab, width, want, got)
        for key, value in got["groups"].items():
            levels.setdefault(key, []).append((width, value["state"]))
    return levels


def monotonic(levels, tab):
    for name, ok, detail in monotonic_findings(levels, tab["id"], APP[0]):
        record(name, ok, detail)


def run_contextual_tabs(office, display, layout, widths, expected, measured, image_url):
    """Create known UNO contexts and measure only the contextual tabs they deterministically expose."""
    attempted = set()
    doc = office.desktop().getCurrentComponent()
    try:
        objects = make_objects(APP[0], doc, image_url)
    except Exception as error:  # noqa: BLE001 - evidence must retain setup failures
        record(f"[{APP[0]}] contextual objects created", False, repr(error))
        objects = {}
    for kind in target_kinds(APP[0]):
        try:
            objects[kind] = make_context_target(APP[0], doc, kind)
        except Exception as error:  # noqa: BLE001 - each unsupported setup must be attributable
            record(f"[{APP[0]} {kind}] contextual object created", False, repr(error))
    order = {"pivot": -1, "chart": 1}
    for kind, target in sorted(objects.items(), key=lambda item: order.get(item[0], 0)):
        tabs = geo.context_tabs(layout, APP[0], kind)
        if not tabs:
            continue
        try:
            doc.CurrentController.select(target)
            time.sleep(2)
            visible = set(gui.visible_names())
            record(f"[{APP[0]} {kind}] contextual tabs visible",
                   all(tab["name"] in visible for tab in tabs), sorted(visible))
            for tab in tabs:
                attempted.add(tab["id"])
                monotonic(run_tab(display, tab, widths, expected, measured), tab)
        except Exception as error:  # noqa: BLE001 - continue to preserve the remaining context evidence
            record(f"[{APP[0]} {kind}] contextual geometry collected", False, repr(error))
        finally:
            try:
                park(APP[0], doc, office)
            except Exception as error:  # noqa: BLE001
                record(f"[{APP[0]} {kind}] contextual selection cleared", False, repr(error))
    for context in mode_contexts(APP[0]):
        tab = geo.tab_spec(layout, APP[0], context.tab_id)
        if tab is None:
            record(f"[{APP[0]} {context.kind}] contextual manifest tab resolved", False, context.tab_id)
            continue
        try:
            target = prepare_calc_table(doc) if context.kind == "calc_table" else None
            before = {wid for wid, _name in hst_gui.toplevels(display, office.pid)}
            office.dispatch(doc.CurrentController.Frame, context.enter)
            if context.accept_dialog:
                time.sleep(1)
                dialogs = [(wid, name) for wid, name in hst_gui.toplevels(display, office.pid) if wid not in before]
                if len(dialogs) != 1:
                    raise RuntimeError(f"expected one Calc Table dialog, got {dialogs}")
                gui.xdo(display, "key", "--window", dialogs[0][0], "Return")
                time.sleep(2)
                doc.CurrentController.select(target)
            time.sleep(2)
            visible = set(gui.visible_names())
            record(f"[{APP[0]} {context.kind}] contextual tab visible", tab["name"] in visible, sorted(visible))
            attempted.add(tab["id"])
            monotonic(run_tab(display, tab, widths, expected, measured), tab)
        except Exception as error:  # noqa: BLE001
            record(f"[{APP[0]} {context.kind}] contextual geometry collected", False, repr(error))
        finally:
            try:
                office.dispatch(doc.CurrentController.Frame, context.leave)
                time.sleep(1)
            except Exception as error:  # noqa: BLE001
                record(f"[{APP[0]} {context.kind}] contextual mode left", False, repr(error))
    return attempted


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--instdir", required=True)
    parser.add_argument("--display", default=":281")
    parser.add_argument("--out", default=os.path.join(hst_gui.ROOT, "tests/output/ribbon-mockup"))
    parser.add_argument("--sweep-step", type=int, default=0,
                        help="replace v3 presets with a 1100-1920 monotonic sweep in steps of N px (0: off)")
    parser.add_argument("--app", default="writer", choices=("writer", "calc", "impress", "draw"))
    args = parser.parse_args()
    if os.geteuid() == 0:
        os.makedirs(args.out, exist_ok=True)
        subprocess.run(["chown", "-R", hst_gui.BUILD_USER, args.out], check=False)
        os.execvp("runuser", ["runuser", "-u", hst_gui.BUILD_USER, "--", "env", "NO_AT_BRIDGE=0",
                              "GTK_MODULES=gail:atk-bridge", "dbus-run-session", "--", sys.executable] + sys.argv)
    args.instdir, args.out = os.path.abspath(args.instdir), os.path.abspath(args.out)
    APP[0] = args.app
    expected = {}
    if args.app in EXPECTED:
        with open(EXPECTED[args.app], encoding="utf-8") as handle:
            expected = json.load(handle)["states"]
    if args.app == "calc":  # Sheets: the cell styles are part of Kiểu (owner decision), compared as the Kiểu group
        for value in expected.values():
            value["states"].pop("cellstyles", None)
    hst_gui.setup_uno(args.instdir)
    layout = geo.load_layout(LAYOUT)
    main_tabs = geo.app_tabs(layout, args.app)
    contextual_tabs = geo.app_tabs(layout, args.app, contextual=True)
    office, wid, _ = gui.start(args.instdir, args.app, args.display, os.path.join(args.out, "work"), 7601)
    WINDOW[0] = wid
    measured = {}
    attempted_contexts = set()
    try:
        for tab in main_tabs:
            widths = list(V3_WIDTHS)
            if args.sweep_step:
                widths = list(range(1100, 1921, args.sweep_step))
            monotonic(run_tab(args.display, tab, widths, expected, measured), tab)
        image = "file://" + os.path.join(args.instdir, "program", "about.png")
        if not os.path.exists(image[7:]):
            image = "file://" + os.path.join(
                args.instdir, "share", "extensions", "hst-vietnamese-tools", "banners", "aios@1x.png")
        context_widths = list(V3_WIDTHS) if not args.sweep_step else list(range(1100, 1921, args.sweep_step))
        attempted_contexts = run_contextual_tabs(
            office, args.display, layout, context_widths, expected, measured, image)
    finally:
        office.stop()
    declared = {tab_id for kind in ("object", "media", "form", "three_d")
                if (tab_id := context_tab_id(kind))}
    declared.update(context.tab_id for context in mode_contexts(args.app))
    unsupported_tabs = [{"id": tab["id"], "name": tab["name"],
                         "reason": unsupported_reason(args.app, tab["id"], tab["id"] in declared)}
                        for tab in contextual_tabs if tab["id"] not in attempted_contexts]
    if unsupported_tabs:
        record(f"[{args.app}] contextual tabs measured", False, unsupported_tabs)
    with open(os.path.join(args.out, "results.json"), "w", encoding="utf-8") as handle:
        json.dump(ROWS, handle, ensure_ascii=False, indent=1)
    with open(os.path.join(args.out, "measured.json"), "w", encoding="utf-8") as handle:
        json.dump({"measured": measured, "unsupported_tabs": unsupported_tabs}, handle,
                  ensure_ascii=False, indent=1, default=str)
    failed = sum(r["status"] == "FAIL" for r in ROWS)
    print(f"{len(ROWS)} checks, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
