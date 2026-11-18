#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Windows: every visible main ribbon tab against v3 geometry on an installed HST Office.

Run in the console session (under C:\\hst-test\\console-lock.txt) with the office's python.exe:
  "<install>\\program\\python.exe" tests/runtime/windows-ribbon-mockup.py --install DIR --out DIR [--sweep-step 10]
The checks are those of check-ribbon-mockup.py (rules in ribbon_mockup_rules.py). The window is resized through UNO
(setPosSize on the frame's container window); the tab is selected and the ribbon is read through MSAA with
windows-msaa-ribbon.ps1 (select-tab) and windows-ribbon-nodes.ps1 (the node dump), the same tree the keytips tools read.
MSAA screen pixels are logical pixels only at 100 % scaling; set the display to 100 % before the run. Deterministic
UNO objects, document view commands and the real Calc Table dialog activate every contextual tab.
Evidence: <out>/results.json, <out>/measured.json, <out>/nodes-<tab>-<width>.tsv (the dump of each measured width).
"""
import argparse
import json
import os
import subprocess
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import windows_gui as wg  # noqa: E402
import windows_gui_input as win_input  # noqa: E402
import ribbon_mockup_geometry as geo  # noqa: E402
import ribbon_mockup_msaa as msaa  # noqa: E402
from ribbon_contextual_objects import make_objects, park  # noqa: E402
from ribbon_mockup_contexts import (context_tab_id, make_context_target, mode_contexts,
                                    prepare_calc_table, target_kinds, unsupported_reason)  # noqa: E402
from ribbon_mockup_rules import monotonic_findings, width_findings  # noqa: E402

EXPECTED = {"writer": os.path.join(HERE, "ribbon-mockup-expected.json"),
            "calc": os.path.join(HERE, "ribbon-mockup-expected-sheets.json")}  # by app
FACTORY = {"writer": "private:factory/swriter", "calc": "private:factory/scalc",
           "impress": "private:factory/simpress", "draw": "private:factory/sdraw"}
APP = ["writer"]  # set by main
LAYOUT = os.path.join(os.path.dirname(HERE), "..", "data", "ribbon", "ribbon-layout.json")
V3_WIDTHS = (1280, 1366, 1440, 1536, 1600, 1710, 1920, 2560)
HEIGHT = 900
POWERSHELL = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]
OUT = [""]  # the evidence folder, set by main


SKIPS = []  # (name, detail) of the checks that are information or not measurable through MSAA


def emit(res, name, ok, detail):
    """A result to the Results log; a None result is a SKIP with its reason (kept in measured.json)."""
    if ok is None:
        SKIPS.append({"check": name, "detail": str(detail)})
        print(f"SKIP  {name}  {detail}", flush=True)
        return
    res(name, ok, detail)


def _run(script, *args):
    result = subprocess.run(POWERSHELL + [os.path.join(HERE, script), *args], capture_output=True, check=False)
    return result.stdout.decode("utf-8", errors="replace")


def select_tab(pids, name):
    """Selects the shown ribbon tab `name` through MSAA; True when the tool reports OK."""
    for pid in pids:
        if _run("windows-msaa-ribbon.ps1", "-Action", "select-tab", "-OfficePid", str(pid), "-Name", name).startswith("OK"):
            return True
    return False


def dump_nodes(pids, tab, width):
    """The ribbon band nodes of the first office process whose tree holds page tabs; keeps the raw dump as evidence."""
    for pid in pids:
        text = _run("windows-ribbon-nodes.ps1", "-OfficePid", str(pid))
        if "\t37\t" in text or "\t37\r" in text:  # MSAA PAGETAB
            tab_id = tab["id"] if isinstance(tab, dict) else tab
            with open(os.path.join(OUT[0], f"nodes-{tab_id}-{width}.tsv"), "w", encoding="utf-8") as handle:
                handle.write(text)
            return msaa.parse(text)
    return []


def set_width(office, width):
    frame = office.desktop.getCurrentFrame()
    frame.getContainerWindow().setPosSize(0, 0, width, HEIGHT, 12)  # POSSIZE_WIDTH | POSSIZE_HEIGHT
    time.sleep(3)


def measure(nodes, tab):
    return geo.measure(nodes, tab["id"], APP[0], tab["groups"])


def run_tab(res, office, tab, widths, expected, measured):
    levels = {}
    for width in widths:
        set_width(office, width)
        pids = sorted(office.bin_pids_of_profile())
        if not select_tab(pids, tab["name"]):
            res(f"[{APP[0]} {tab['id']} {width}] tab selected through MSAA", False, tab["name"])
            continue
        time.sleep(2)
        nodes = dump_nodes(pids, tab, width)
        got = measure(nodes, tab)
        states = {k: v["state"] for k, v in got["groups"].items()}
        key = f"{tab['id']}-{width}"
        got["nodes"] = len(nodes)
        measured[key] = got
        legacy = {"HomeLabel": "home", "InsertLabel": "insert"}.get(tab["id"])
        want = expected.get(f"{legacy}-{width}", {}).get("states", {}) if legacy else {}
        for name, ok, detail in width_findings(tab["id"], width, want, got, APP[0]):
            emit(res, name, ok, detail)
        for group, value in got["groups"].items():
            levels.setdefault(group, []).append((width, value["state"]))
    return levels


class _ParkAdapter:
    """Give the shared contextual helper the synchronous dispatch surface it needs."""

    def __init__(self, office):
        self.office = office

    def dispatch(self, frame, command):
        thread = self.office.dispatch_async(frame, command)
        thread.join(10)
        if thread.is_alive():
            raise RuntimeError(f"dispatch did not finish: {command}")


def run_contextual_tabs(res, office, doc, layout, widths, expected, measured, image_url):
    """Create known UNO contexts and measure their real MSAA tabs."""
    attempted = set()
    try:
        objects = make_objects(APP[0], doc, image_url)
    except Exception as error:  # noqa: BLE001
        res(f"[{APP[0]}] contextual objects created", False, repr(error))
        objects = {}
    for kind in target_kinds(APP[0]):
        try:
            objects[kind] = make_context_target(APP[0], doc, kind)
        except Exception as error:  # noqa: BLE001
            res(f"[{APP[0]} {kind}] contextual object created", False, repr(error))
    order = {"pivot": -1, "chart": 1}
    adapter = _ParkAdapter(office)
    for kind, target in sorted(objects.items(), key=lambda item: order.get(item[0], 0)):
        tabs = geo.context_tabs(layout, APP[0], kind)
        if not tabs:
            continue
        try:
            doc.CurrentController.select(target)
            time.sleep(2)
            for tab in tabs:
                attempted.add(tab["id"])
                levels = run_tab(res, office, tab, widths, expected, measured)
                for name, ok, detail in monotonic_findings(levels, tab["id"], APP[0]):
                    emit(res, name, ok, detail)
        except Exception as error:  # noqa: BLE001
            res(f"[{APP[0]} {kind}] contextual geometry collected", False, repr(error))
        finally:
            try:
                park(APP[0], doc, adapter)
            except Exception as error:  # noqa: BLE001
                res(f"[{APP[0]} {kind}] contextual selection cleared", False, repr(error))
    for context in mode_contexts(APP[0]):
        tab = geo.tab_spec(layout, APP[0], context.tab_id)
        if tab is None:
            res(f"[{APP[0]} {context.kind}] contextual manifest tab resolved", False, context.tab_id)
            continue
        try:
            target = prepare_calc_table(doc) if context.kind == "calc_table" else None
            adapter.dispatch(doc.CurrentController.Frame, context.enter)
            if context.accept_dialog:
                time.sleep(1)
                dialogs = wg.dialogs(office)
                if len(dialogs) != 1:
                    raise RuntimeError(f"expected one Calc Table dialog, got {[title for _window, title in dialogs]}")
                hwnd = wg.dialog_hwnd(dialogs[0][0])
                if not hwnd:
                    raise RuntimeError("Calc Table dialog has no unambiguous Win32 handle")
                win_input.keys("enter", target=hwnd)
                time.sleep(2)
                doc.CurrentController.select(target)
            time.sleep(2)
            attempted.add(tab["id"])
            levels = run_tab(res, office, tab, widths, expected, measured)
            for name, ok, detail in monotonic_findings(levels, tab["id"], APP[0]):
                emit(res, name, ok, detail)
        except Exception as error:  # noqa: BLE001
            res(f"[{APP[0]} {context.kind}] contextual geometry collected", False, repr(error))
        finally:
            try:
                adapter.dispatch(doc.CurrentController.Frame, context.leave)
                time.sleep(1)
            except Exception as error:  # noqa: BLE001
                res(f"[{APP[0]} {context.kind}] contextual mode left", False, repr(error))
    return attempted


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--install", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--port", type=int, default=2391)
    parser.add_argument("--sweep-step", type=int, default=0,
                        help="replace v3 presets with a 1100-1920 monotonic sweep in steps of N px")
    parser.add_argument("--app", default="writer", choices=sorted(FACTORY))
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    OUT[0] = args.out
    APP[0] = args.app
    expected = {}
    if args.app in EXPECTED:
        with open(EXPECTED[args.app], encoding="utf-8") as handle:
            expected = json.load(handle)["states"]
    if args.app == "calc":  # Sheets: the cell styles are part of Kiểu (owner decision)
        for value in expected.values():
            value["states"].pop("cellstyles", None)
    profile = os.path.join(args.out, "profile")
    layout = geo.load_layout(os.path.abspath(LAYOUT))
    main_tabs = geo.app_tabs(layout, args.app)
    contextual_tabs = geo.app_tabs(layout, args.app, contextual=True)
    res = wg.Results(args.out, profile)
    office = wg.WinOffice(args.install, profile, args.port, args.out, nodefault=True)
    office.start(fresh=True)
    measured = {}
    attempted_contexts = set()
    try:
        time.sleep(15)
        office.ctx = office._connect()
        wg.dismiss_startup(office, os.path.join(args.out, "startup.png"))
        doc = office.load(FACTORY[args.app])
        time.sleep(6)
        wg.dismiss_startup(office, os.path.join(args.out, "doc-startup.png"), timeout=8, settle=2)
        for tab in main_tabs:
            widths = list(V3_WIDTHS)
            if args.sweep_step:
                widths = list(range(1100, 1921, args.sweep_step))
            levels = run_tab(res, office, tab, widths, expected, measured)
            for name, ok, detail in monotonic_findings(levels, tab["id"], APP[0]):
                emit(res, name, ok, detail)
        image = "file:///" + os.path.join(args.install, "program", "about.png").replace("\\", "/").lstrip("/")
        if not os.path.exists(os.path.join(args.install, "program", "about.png")):
            image = "file:///" + os.path.join(
                args.install, "share", "extensions", "hst-vietnamese-tools", "banners", "aios@1x.png"
            ).replace("\\", "/").lstrip("/")
        context_widths = list(V3_WIDTHS) if not args.sweep_step else list(range(1100, 1921, args.sweep_step))
        attempted_contexts = run_contextual_tabs(
            res, office, doc, layout, context_widths, expected, measured, image)
    finally:
        office.stop()
    declared = {tab_id for kind in ("object", "media", "form", "three_d")
                if (tab_id := context_tab_id(kind))}
    declared.update(context.tab_id for context in mode_contexts(args.app))
    unsupported_tabs = [{"id": tab["id"], "name": tab["name"],
                         "reason": unsupported_reason(args.app, tab["id"], tab["id"] in declared)}
                        for tab in contextual_tabs if tab["id"] not in attempted_contexts]
    if unsupported_tabs:
        res(f"[{args.app}] contextual tabs measured", False, unsupported_tabs)
    with open(os.path.join(args.out, "measured.json"), "w", encoding="utf-8") as handle:
        json.dump({"measured": measured, "skipped": SKIPS, "unsupported_tabs": unsupported_tabs},
                  handle, ensure_ascii=False, indent=1, default=str)
    # results.json is written even when no check ran (every finding was a skip): the evidence of the run
    with open(os.path.join(args.out, "results.json"), "w", encoding="utf-8") as handle:
        json.dump({"profile": profile, "results": res.rows,
                   "failed": sum(r["status"] == "FAIL" for r in res.rows), "skipped": SKIPS},
                  handle, ensure_ascii=False, indent=1)
    return res.exit_code()


if __name__ == "__main__":
    sys.exit(main())
