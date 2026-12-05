# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Layout "spaces" of fs-new-tab-probe.py: document tabs in native full screen, one Space per tab.
run(P, office): P is the driver module (osa, shot, locate_tab_row, tab_targets, front, ax_alive, log, Office).
Every step ends in a VERDICT line: OK when the active document's window is visible, key and on the active Space
(full screen where the step expects it), no titled office window is visible outside the active Space, and System
Events still sees a window of the process; BAD otherwise. Evidence only."""
import os
import subprocess
import time


def _windows(st):
    ns = (st or {}).get("ns", {})
    return ns, [w for w in ns.get("windows", []) if w.get("visible") and w.get("title")
                and "ImplGetDef" not in w["title"]]


def verdict(P, office, step, want_fs, settle=6.0):
    time.sleep(settle)
    st = office.state(f"spaces-{step}")
    P.shot(f"spaces-{step}")
    ns, shown = _windows(st)
    key = ns.get("app", {}).get("key")
    active = [f["title"] for f in (st or {}).get("frames", []) if f.get("active")]
    rows = [f"{w['n']}:{w['title'][:16]}:{'F' if w['fullscreen'] else ''}{'S' if w['active_space'] else 'o'}"
            f"{'K' if w['key'] else ''}" for w in shown]
    bad = []
    on_space = [w for w in shown if w["active_space"]]
    if [w for w in shown if not w["active_space"]]:
        bad.append("window outside the active Space")
    if not any(w["n"] == key for w in on_space):
        bad.append("key window not on the active Space")
    if want_fs is not None and any(bool(w["fullscreen"]) != want_fs for w in on_space if w["n"] == key):
        bad.append("full screen" if not want_fs else "not full screen")
    alive = P.ax_alive()
    if not alive[0] or not alive[2]:
        bad.append(f"System Events sees no window ({alive[2][:60]})")
    print(f"VERDICT {P.LABEL} {step}: {'BAD ' + '; '.join(bad) if bad else 'OK'} active {active} key {key} "
          f"shown {rows}", flush=True)
    return st


def _row(P, name):
    path = f"{P.OUT}/{P.LABEL}-spaces-{name}.png"
    subprocess.run(["screencapture", "-x", path], check=False)
    return P.locate_tab_row(path)


def click_tab(P, office, index, step, want_fs=True):
    _x, _y, _f, info = _row(P, step)
    labels = P.tab_targets(info)
    if not labels or not info.get("x_row") or index >= len(labels):
        print(f"VERDICT {P.LABEL} {step}: BAD tab {index + 1} not found ({len(labels)} tabs)", flush=True)
        return None
    subprocess.run(["cliclick", f"c:{labels[index]},{info['x_row']}"], check=False, timeout=20)
    return verdict(P, office, step, want_fs)


def plus_new(P, office, step):
    px, py, _f, info = _row(P, step)
    if px is None:
        print(f"VERDICT {P.LABEL} {step}: BAD no + found {info}", flush=True)
        return None
    subprocess.run(["cliclick", f"m:{px},{py}", "w:300", f"c:{px},{py}"], check=False, timeout=20)
    time.sleep(1.2)
    P.osa('tell application "System Events" to key code 125')
    time.sleep(0.3)
    P.osa('tell application "System Events" to key code 36')
    return verdict(P, office, step, True, settle=8.0)


def close_shown_by_x(P, office, step):
    """Activate the rightmost tab, then click its close glyph (the "x" right of its label)."""
    _x, _y, _f, info = _row(P, step + "-locate")
    glyphs = sorted(set(info.get("x_glyphs", [])))
    labels = P.tab_targets(info)
    if not labels or not info.get("x_row"):
        print(f"VERDICT {P.LABEL} {step}: BAD no tab row", flush=True)
        return None
    subprocess.run(["cliclick", f"c:{labels[-1]},{info['x_row']}"], check=False, timeout=20)
    time.sleep(5)
    subprocess.run(["cliclick", f"c:{glyphs[-1]},{info['x_row']}"], check=False, timeout=20)
    return verdict(P, office, step, True)


def run(P, office):
    P.front()
    P.osa('tell application "System Events" to keystroke "n" using command down')
    time.sleep(6)
    P.log("calc", office.call("load", "private:factory/scalc"))
    time.sleep(6)
    verdict(P, office, "01-two-tabs-windowed", False, settle=1)
    P.front()
    rc, out = P.osa(f'tell application "System Events" to tell {P.PROC} to set value of attribute "AXFullScreen" '
                    f'of window 1 to true', 20)
    P.log("fullscreen", rc, out)
    verdict(P, office, "02-two-tabs-then-full-screen", True)
    click_tab(P, office, 0, "03-switch-to-tab-1")
    click_tab(P, office, 1, "04-switch-to-tab-2")
    click_tab(P, office, 0, "05-switch-to-tab-1-again")
    plus_new(P, office, "06-plus-new-document")
    click_tab(P, office, 0, "07-switch-after-plus")
    # a dialog of the document (modal, run from the main thread loop) and Escape
    P.log("dialog", office.call("dispatch", ".uno:FontDialog"))
    verdict(P, office, "08-document-dialog-open", None, settle=4)
    P.osa('tell application "System Events" to key code 53')
    verdict(P, office, "09-document-dialog-closed", True, settle=3)
    # open a document through the file panel (a sheet of the full screen window, or a modal panel)
    # one pair per run: a document left open by an earlier run is locked ("document in use" dialog)
    sheet_doc = f"/tmp/hst-probe-{P.LABEL}-panel.odt"
    finder_doc = f"/tmp/hst-probe-{P.LABEL}-finder.odt"
    for path in (sheet_doc, finder_doc):
        P.log("save copy", office.call("save_copy", "file://" + path))
    P.log("open panel", office.call("dispatch", ".uno:Open"))
    time.sleep(3)
    P.shot("spaces-10-open-panel")
    P.osa('tell application "System Events" to keystroke "g" using {command down, shift down}')
    time.sleep(1.5)
    P.osa(f'tell application "System Events" to keystroke "{sheet_doc}"')
    time.sleep(1)
    P.osa('tell application "System Events" to key code 36')
    time.sleep(1.5)
    P.osa('tell application "System Events" to key code 36')
    verdict(P, office, "10-opened-through-panel", True, settle=10)
    # open a document from the Finder (LaunchServices) while in full screen
    app = os.environ.get("HST_APP", "")
    subprocess.run(["open", "-a", app, finder_doc] if app else ["open", finder_doc], check=False, timeout=30)
    verdict(P, office, "11-opened-from-finder", True, settle=10)
    # Command-W on the shown tab (it owns the Space), then the tab strip close button
    P.front()
    P.osa('tell application "System Events" to keystroke "w" using command down')
    verdict(P, office, "12-cmd-w-space-owner", True)
    close_shown_by_x(P, office, "13-close-button-space-owner")
    click_tab(P, office, 0, "14-switch-after-closing")
    # leave full screen, switch as plain windows, enter full screen again with several tabs
    P.front()
    rc, out = P.osa(f'tell application "System Events" to tell {P.PROC} to set value of attribute "AXFullScreen" '
                    f'of window 1 to false', 20)
    P.log("leave fullscreen", rc, out)
    verdict(P, office, "15-left-full-screen", False)
    click_tab(P, office, 1, "16-windowed-switch", want_fs=False)
    click_tab(P, office, 0, "17-windowed-switch-back", want_fs=False)
    P.front()
    rc, out = P.osa(f'tell application "System Events" to tell {P.PROC} to set value of attribute "AXFullScreen" '
                    f'of window 1 to true', 20)
    P.log("fullscreen again", rc, out)
    verdict(P, office, "18-full-screen-again", True)
    click_tab(P, office, 1, "19-switch-in-full-screen-again")
