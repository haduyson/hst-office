# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""A document tab switch keeps the ribbon (Linux, gtk3, X display of the caller).

Two 50-page Writer documents (A: bold 14 pt, B: regular 11 pt) are tabs of one HST Writer window; A shows the ribbon
tab "Chèn" (Insert), then "Trang đầu" (Home). Every switch (Ctrl+Alt+. and Ctrl+Alt+, pressed through XTEST) must:
  - build, close or lay out no ribbon (gdb counts SystemWindow::SetNotebookBar, CloseNotebookBar,
    makeNotebookbarTabControl, SystemWindow::Resize, LayoutManager::doLayout; --no-gdb skips that pass);
  - keep the selected ribbon tab and show the ribbon states of the new document (Đậm pressed in A only);
  - show the new document within --budget-ms (default 50) of the key press, with no picture in between that shows
    neither the old nor the new state (ribbon band and document band, rows sampled with XGetImage).
Tab B dragged out of the window and back keeps the ribbon tab. Then the HST Office window (a Start Center, documents opened from it): Writer A2, Writer B2 and Sheets C as tabs;
Writer to Writer keeps the ribbon tab, Sheets shows the Sheets ribbon and Writer its own again.
Ribbon state is read through AT-SPI (the shown window only).
Usage: python3 tests/runtime/check-ribbon-stable-tab-switch.py --instdir DIR [--display :93] [--out DIR]
[--switches 8] [--budget-ms 50] [--no-gdb] [--shots] [--appearance light|dark] [--scale 125]
[--scenario writer_window|office_window]. Started as root it runs itself as the build user under
dbus-run-session (AT-SPI) and attaches gdb for it (Yama allows that only to root).
Writes results.json and switches.jsonl to --out; exit 1 on any FAIL.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hst_gui  # noqa: E402
import ribbon_stable_tab_switch_common as common  # noqa: E402
import ribbon_stable_tab_switch_probe as probe  # noqa: E402
import uno_main_thread_load as mainload  # noqa: E402

PORT = 22405  # deterministic per check (see hst_gui)
WIDTH, HEIGHT = 1280, 900
SCREEN = (1280, 960)  # the Xvfb screen the check expects (-screen 0 1280x960x24)
CHORDS = (("Control_L", "Alt_L", "period"), ("Control_L", "Alt_L", "comma"))
RESULTS = []


def record(name, ok, detail=""):
    RESULTS.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": str(detail)})
    print("%s  %s  %s" % ("PASS" if ok else "FAIL", name, detail), flush=True)
    return ok


def xdo(display, *args):
    subprocess.run(["xdotool", *args], env=dict(os.environ, DISPLAY=display), check=False, timeout=15)


# --- ribbon state through AT-SPI ------------------------------------------------------------------------------------

def shown_window(title):
    """The AT-SPI frame of the office window titled `title` (parked tab windows are frames too)."""
    import ribbon_tabs_gui as rt
    app = rt.office_app()
    for index in range(app.childCount if app else 0):
        child = app.getChildAtIndex(index)
        if child is not None and child.getRoleName() == "frame" and child.name == title:
            return child
    return None


def ribbon_nodes(frame):
    """(name, role, state, box, node) of the showing nodes of the window of `frame`."""
    import pyatspi
    import ribbon_tabs_gui as rt
    for node in rt.walk(shown_window(frame.Title)):
        try:
            state = node.getState()
            if state.contains(pyatspi.STATE_SHOWING):
                yield node.name or "", node.getRoleName(), state, rt.extents(node), node
        except Exception:  # noqa: BLE001 - widgets come and go
            continue


def ribbon_state(frame):
    """(selected ribbon tab names, ribbon tab names, Bold pressed or None) of the window of `frame`."""
    import pyatspi
    tabs, selected, bold = [], [], None
    for name, role, state, box, _node in ribbon_nodes(frame):
        if role == "page tab" and name and box[1] < 140:
            tabs.append(name)
            if state.contains(pyatspi.STATE_SELECTED):
                selected.append(name)
        elif role in ("toggle button", "push button") and name == common.BOLD and bold is None:
            bold = state.contains(pyatspi.STATE_CHECKED) or state.contains(pyatspi.STATE_PRESSED)
    return selected, tabs, bold


def select_ribbon_tab(display, frame, name):
    import ribbon_tabs_gui as rt
    box = next((b for n, role, _s, b, _node in ribbon_nodes(frame) if role == "page tab" and n == name and b[1] < 140),
               None)
    if box is None:
        return False
    rt.click(display, box)
    time.sleep(1)
    return name in ribbon_state(frame)[0]


def band_rects(frame):
    """(ribbon rect, document rect) on the screen: ribbon = window top to above the component window, left 60 % (the
    advertising banner on the right animates by itself); document = the component window below the ruler, with the
    sidebar's tab bar at its right."""
    pos = frame.getContainerWindow().getPosSize()
    comp = frame.getComponentWindow().getPosSize()
    pos.Width, pos.Height = min(pos.Width, SCREEN[0] - pos.X), min(pos.Height, SCREEN[1] - pos.Y)
    top = max(comp.Y, 120)  # the component window starts below ribbon, toolbars and document tab strip
    bottom = min(top + comp.Height, pos.Height) - 60
    return ((pos.X + 4, pos.Y + 2, pos.X + int(pos.Width * 0.6), pos.Y + top - 40),
            (pos.X + 60, pos.Y + top + 60, pos.X + pos.Width - 8, pos.Y + bottom))


# --- switching ----------------------------------------------------------------------------------------------------

def current(office):
    return office.desktop().getCurrentFrame()


def focus_shown(office, display):
    frame = current(office)
    wid = next((w for w, name in hst_gui.toplevels(display, office.pid) if frame and name == frame.Title), None)
    if wid:
        xdo(display, "windowfocus", "--sync", wid)


def switches(office, args, keys, label, count, judge, gdb=None, timing=False, chords=CHORDS):
    """`count` switches in the shown window; judge(before, after, state, row) -> [(name, ok, detail)]. A timing pass
    samples the screen and reads no ribbon state: an AT-SPI walk keeps the office's main thread busy answering for
    a while, which would delay the next switch; the other passes read the state after each switch and then let the
    office settle."""
    focus_shown(office, args.display)
    bands = probe.Bands(args.display, *band_rects(current(office))) if timing else None
    if bands:
        bands.start()
        time.sleep(0.5)
    rows = []
    for k in range(count):
        before = current(office)
        mark = gdb.mark() if gdb else 0
        wall = time.time()
        start = keys.chord(*chords[k % len(chords)])
        time.sleep(1.6)
        after = current(office)
        row = dict(scenario=label, pass_="timing" if timing else ("gdb" if gdb else "state"),
                   chord="+".join(chords[k % len(chords)]), before=before.Title, after=after.Title, at=wall, monotonic=start)
        if gdb:
            row["calls"] = gdb.counts_since(mark)
        state = (None, None, None)
        if bands:
            row.update(common.analyse(bands.frames, *bands.views(), start, start + 1.5) or {})
        else:
            state = ribbon_state(after)
            row.update(selected=state[0], tabs=state[1], bold=state[2])
            time.sleep(1.5)
        for name, ok, detail in judge(before.Title, after.Title, state, row):
            record("[%s %s] %s" % (label, row["pass_"], name), ok, detail)
        rows.append(row)
    if bands:
        bands.close()
    return rows


def announced_selection(action, name):
    """Run `action` while listening to AT-SPI: the ribbon tab `name` must announce that it is selected (a screen
    reader learns a selection it did not cause from this event; the state alone is read on demand)."""
    import threading
    import pyatspi
    heard, others = [], []  # others: focus changes, proof that the listener hears the office at all

    def listen(event):
        try:
            if event.type.endswith(":selected"):
                heard.append((event.source.getRoleName(), event.source.name, event.detail1))
            else:
                others.append(event.type)
        except Exception as error:  # noqa: BLE001 - a node gone meanwhile
            heard.append(("?", repr(error)[:60], event.detail1))
    pyatspi.Registry.registerEventListener(listen, "object:state-changed:selected", "object:state-changed:focused")
    loop = threading.Thread(target=pyatspi.Registry.start, daemon=True)
    loop.start()
    try:
        time.sleep(1)
        action()
        time.sleep(3)
    finally:
        pyatspi.Registry.stop()
        loop.join(5)
        pyatspi.Registry.deregisterEventListener(listen, "object:state-changed:selected",
                                                 "object:state-changed:focused")
    return ("page tab", name, 1) in heard, (heard[:12], len(others))


def same_module(args, documents, ribbon_tab, counted):
    def judge(before, after, state, row):
        if row["pass_"] == "timing":
            return common.timing_checks(row, args.budget_ms)
        return common.same_module_checks(before, after, state[0], state[2], ribbon_tab, documents,
                                         row.get("calls") if counted else None, probe.REBUILD + probe.LAYOUT)
    return judge


def cross_module(before, after, state, row):
    if row["pass_"] == "timing":
        return common.timing_checks(row, None)
    calc = "xlsx" in after
    return [("ribbon of the shown application", (common.SHEETS_ONLY in state[1]) == calc,
             "%s: %s" % (after, state[1][:12]))]


# --- scenarios ----------------------------------------------------------------------------------------------------

def place(office):
    frame = current(office)
    frame.getContainerWindow().setPosSize(0, 0, WIDTH, HEIGHT, 15)
    frame.activate()
    time.sleep(2)
    return frame


def ensure_shown(office, keys, title_part):
    for _ in range(3):
        if title_part in current(office).Title:
            return
        keys.chord(*CHORDS[0])
        time.sleep(2)


def writer_window(office, args, keys, folder):
    desktop = office.desktop()
    a = common.make_writer(desktop, os.path.join(folder, "tai-lieu-A.docx"), "Tài liệu A", True, 14.0)
    b = common.make_writer(desktop, os.path.join(folder, "tai-lieu-B.docx"), "Tài liệu B", False, 11.0)
    office.set_config(common.MISC, "DocumentTabsWriter", True)
    for url in (a, b):  # as from the file manager: one HST Writer window, two tabs
        mainload.load(office.desktop(), url, Referer="private:OpenEvent")
        time.sleep(4)
    place(office)
    focus_shown(office, args.display)
    documents = {}
    for _ in range(2):
        documents[current(office).Title] = "A.docx" in current(office).Title
        keys.chord(*CHORDS[0])
        time.sleep(2)
    record("two Writer documents are tabs of one window", len(documents) == 2, sorted(documents))
    rows = []
    for ribbon_tab in (common.INSERT, common.HOME):  # chosen in A; B keeps the tab it had unless the ribbon follows
        ensure_shown(office, keys, "A.docx")
        record("ribbon tab %s selected in A" % ribbon_tab, select_ribbon_tab(args.display, current(office), ribbon_tab))
        if args.shots:
            office.screenshot(os.path.join(args.out, "writer-A-%d.png" % len(rows)))
        if not args.no_gdb and ribbon_tab == common.INSERT:
            gdb = probe.RibbonCounter(office.pid, args.out)
            try:
                rows += switches(office, args, keys, "writer", args.switches,
                                 same_module(args, documents, ribbon_tab, True), gdb)
            finally:
                gdb.stop()
            time.sleep(2)
            ensure_shown(office, keys, "A.docx")
        if ribbon_tab == common.HOME:  # B's ribbon has been read (AT-SPI nodes exist) and showed Chèn: set while hidden
            ok, heard = announced_selection(lambda: keys.chord(*CHORDS[0]), common.HOME)
            record("AT-SPI announces the ribbon tab %s selected on the switch" % common.HOME, ok, heard)
            ensure_shown(office, keys, "A.docx")
            ok, heard = announced_selection(
                lambda: select_ribbon_tab(args.display, current(office), common.INSERT), common.INSERT)
            record("AT-SPI announces the ribbon tab %s selected on a click (the listener hears selections)"
                   % common.INSERT, ok, heard)
            select_ribbon_tab(args.display, current(office), common.HOME)
        judge = same_module(args, documents, ribbon_tab, False)
        rows += switches(office, args, keys, "writer", args.switches, judge)
        rows += switches(office, args, keys, "writer", args.switches, judge, timing=True)
    ensure_shown(office, keys, "A.docx")
    if record("ribbon tab %s selected in A before dragging" % common.INSERT,
              select_ribbon_tab(args.display, current(office), common.INSERT)):
        drag_out_and_back(office, args, common.INSERT)
    if args.shots:
        office.screenshot(os.path.join(args.out, "writer-after-switches.png"))
        # every distinct picture of one switch A -> B and back, from the key press on
        pos = current(office).getContainerWindow().getPosSize()
        rect = (max(pos.X, 0), max(pos.Y, 0), min(pos.X + pos.Width, SCREEN[0]), min(pos.Y + pos.Height, SCREEN[1]))
        for n, chord in enumerate(CHORDS):
            time.sleep(2)
            pictures = probe.film(args.display, rect, keys, chord, os.path.join(args.out, "film-writer-%d" % n))
            print("INFO  film of switch %d: %d distinct pictures of %s" % (n, pictures, rect), flush=True)
    new_tab_from_plus(office, args, keys)
    return rows


# --- dragging a tab out of the window and back ------------------------------------------------------------------

def shown_tab_span(display, frame, scale):
    """(left, right, y) on the screen of the shown tab in the document tab strip of `frame`'s window: the module
    colour drawn across its top. The strip lies below the ribbon (about 100 to 260 px from the window top at 100 %),
    away from the blue File button at the top."""
    pos = frame.getContainerWindow().getPosSize()
    top = max(pos.Y + 100 * scale // 100, 0)
    rect = (max(pos.X, 0), top, min(pos.X + pos.Width, SCREEN[0]), min(pos.Y + 260 * scale // 100, SCREEN[1]))
    return probe.accent_span(display, rect)


def drag(display, start, end, steps=12):
    """Press the left button at `start`, move to `end` in steps (the tab bar tracks the moves), release."""
    xdo(display, "mousemove", str(start[0]), str(start[1]))
    time.sleep(0.2)
    xdo(display, "mousedown", "1")
    for k in range(1, steps + 1):
        xdo(display, "mousemove", str(start[0] + (end[0] - start[0]) * k // steps),
            str(start[1] + (end[1] - start[1]) * k // steps))
        time.sleep(0.05)
    xdo(display, "mouseup", "1")
    # off the tab strip: a pointer resting on a tab shows its tooltip in the pictures taken later
    xdo(display, "mousemove", str(SCREEN[0] - 2), str(SCREEN[1] - 2))
    time.sleep(3)


def writer_windows(office, display):
    return sorted(name for _w, name in hst_gui.toplevels(display, office.pid) if name.endswith("HST Writer"))


def drag_out_and_back(office, args, ribbon_tab):
    """Tab B dragged out of the window gets its own window with the ribbon tab of the window it came from; dropped
    on the strip of A's window it is a tab there again, and the ribbon tab stays."""
    frame_a = current(office)
    span = shown_tab_span(args.display, frame_a, args.scale)
    if not record("drag: tab strip of A's window found", span is not None, span):
        return
    left, right, y = span
    tab_b = (right + (right - left) // 2, y + 10)  # B is the tab after A, its title is as long
    drag(args.display, tab_b, (tab_b[0] + 260, tab_b[1] + 320))
    windows = writer_windows(office, args.display)
    record("drag: tab B dragged out is a window of its own", len(windows) == 2, windows)
    frames = office.desktop().getFrames()
    frame_b = next((frames.getByIndex(i) for i in range(frames.getCount())
                    if "B.docx" in frames.getByIndex(i).Title), None)
    if not record("drag: B's frame found", frame_b is not None):
        return
    selected = ribbon_state(frame_b)[0]
    record("drag: the new window shows the ribbon tab %s" % ribbon_tab, selected == [ribbon_tab], selected)
    # without a window manager the new window may cover A's: move it below A's tab strip
    frame_b.getContainerWindow().setPosSize(300, 420, 960, 520, 15)
    time.sleep(1.5)
    span_b = shown_tab_span(args.display, frame_b, args.scale)
    if not record("drag: tab strip of B's window found", span_b is not None, span_b):
        return
    drag(args.display, ((span_b[0] + span_b[1]) // 2, span_b[2] + 10), (right + 60, y + 10))
    windows = writer_windows(office, args.display)
    record("drag: B dropped on A's tab strip is a tab there again", len(windows) == 1, windows)
    selected = ribbon_state(current(office))[0]
    record("drag: after the drop the ribbon tab %s stays" % ribbon_tab, selected == [ribbon_tab],
           "%s: %s" % (current(office).Title, selected))


def new_tab_from_plus(office, args, keys):
    """The "+" of the tab strip, New HST Writer document: the new tab shows the ribbon tab its window showed."""
    ensure_shown(office, keys, "B.docx")
    focus_shown(office, args.display)
    if not record("plus: ribbon tab %s selected in B" % common.INSERT,
                  select_ribbon_tab(args.display, current(office), common.INSERT)):
        return
    before = writer_windows(office, args.display)
    span = shown_tab_span(args.display, current(office), args.scale)
    if not record("plus: tab strip of the window found", span is not None, span):
        return
    _left, right, y = span
    xdo(args.display, "mousemove", str(right + 18 * args.scale // 100), str(y + 10 * args.scale // 100))
    time.sleep(0.3)
    xdo(args.display, "click", "1")
    time.sleep(1.5)
    xdo(args.display, "key", "Down", "Return")  # the first entry: a new document of this application
    xdo(args.display, "mousemove", str(SCREEN[0] - 2), str(SCREEN[1] - 2))
    deadline = time.time() + 30
    while time.time() < deadline and "B.docx" in current(office).Title:
        time.sleep(0.5)
    time.sleep(4)
    title = current(office).Title
    after, deadline = writer_windows(office, args.display), time.time() + 10
    while after != [title] and time.time() < deadline:  # the window of the tab left is hidden when idle
        time.sleep(0.5)
        after = writer_windows(office, args.display)
    record("plus: a new Writer document is the shown tab of the same window",
           "B.docx" not in title and after == [title] and len(before) == 1,
           "%s; windows before %s, after %s" % (title, before, after))
    selected = ribbon_state(current(office))[0]
    record("plus: the new tab shows the ribbon tab %s" % common.INSERT, selected == [common.INSERT],
           "%s: %s" % (title, selected))
    if args.shots:
        office.screenshot(os.path.join(args.out, "writer-plus-new-tab.png"))


def office_window(office, args, keys, folder):
    """The office started with its Start Center (an HST Office window): Writer A2, Writer B2 and Sheets C opened from
    it are its tabs."""
    import uno
    # Xvfb has no window manager: the keyboard follows the pointer, which the Writer scenario left off its windows
    xdo(args.display, "mousemove", str(SCREEN[0] // 2), str(SCREEN[1] // 2))
    desktop = office.desktop()
    for name, bold, size in (("A", True, 14.0), ("B", False, 11.0)):
        source = os.path.join(folder, "tai-lieu-%s.docx" % name)
        if not os.path.exists(source):  # --scenario office_window: the Writer scenario did not make them
            common.make_writer(desktop, source, "Tài liệu %s" % name, bold, size)
        shutil.copy(source, os.path.join(folder, "van-phong-%s.docx" % name))
    c = common.make_calc(desktop, os.path.join(folder, "bang-tinh-C.xlsx"))
    for url in [uno.systemPathToFileUrl(os.path.join(folder, "van-phong-%s.docx" % n)) for n in "AB"] + [c]:
        mainload.load(office.desktop(), url)
        time.sleep(4)
    place(office)
    # Ctrl+Alt+. only: around the strip (Start Center, Writer, Writer, Sheets), every kind of switch
    rows = switches(office, args, keys, "office", 8, cross_module, chords=CHORDS[:1])
    rows += switches(office, args, keys, "office", 8, cross_module, timing=True, chords=CHORDS[:1])
    titles = {r["after"] for r in rows}
    record("HST Office window shows Writer and Sheets tabs",
           any("xlsx" in t for t in titles) and any("docx" in t for t in titles), sorted(titles))
    if args.shots:
        office.screenshot(os.path.join(args.out, "office-after-switches.png"))
    return rows


def run(args, folder):
    """The HST Writer window in one office (started without a window), the HST Office window in a second one."""
    keys = probe.Keys(args.display)
    rows = []
    try:
        for scenario, nodefault in ((writer_window, True), (office_window, False)):
            if args.scenario and scenario.__name__ != args.scenario:
                continue
            appearance = ("/org.openoffice.Office.Common/Appearance", "ApplicationAppearance",
                          "2" if args.appearance == "dark" else "1")
            office = hst_gui.Office(args.instdir, args.out, PORT, display=args.display, nodefault=nodefault,
                                    config=[appearance], env={"SAL_FORCEDPI": str(96 * args.scale // 100),
                                         "GTK_THEME": "Adwaita:dark" if args.appearance == "dark" else "Adwaita"})
            office.start()
            try:
                rows += scenario(office, args, keys, folder)
            except Exception as error:  # noqa: BLE001 - report the harness failure as a FAIL
                record("%s ran" % scenario.__name__, False, repr(error))
            finally:
                office.stop()
    finally:
        keys.close()
    return rows


def as_build_user(args):
    """Root: run this check as the build user under its own session bus (AT-SPI) and serve its gdb requests."""
    os.makedirs(args.out, exist_ok=True)
    subprocess.run(["chown", "-R", hst_gui.BUILD_USER, args.out], check=True)
    sidecar = probe.GdbSidecar(args.out)
    child = subprocess.Popen(["runuser", "-u", hst_gui.BUILD_USER, "--", "dbus-run-session", "--", sys.executable,
                              os.path.abspath(__file__)] + sys.argv[1:])
    sidecar.serve(child)
    return child.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--instdir", default=os.path.join(hst_gui.ROOT, "upstream/libreoffice/instdir"))
    parser.add_argument("--out", default=os.path.join(hst_gui.ROOT, "tests/output/ribbon-stable-tab-switch"))
    parser.add_argument("--display", default=":93")
    parser.add_argument("--switches", type=int, default=8)
    parser.add_argument("--budget-ms", type=int, default=50)
    parser.add_argument("--no-gdb", action="store_true")
    parser.add_argument("--shots", action="store_true")
    parser.add_argument("--appearance", default="light", choices=("light", "dark"))
    parser.add_argument("--scale", type=int, default=100, help="UI scale in percent (SAL_FORCEDPI = 96 * scale / 100)")
    parser.add_argument("--scenario", choices=("writer_window", "office_window"), help="only this scenario")
    args = parser.parse_args()
    if os.geteuid() == 0:
        return as_build_user(args)
    hst_gui.setup_uno(args.instdir)
    folder = os.path.join(args.out, "docs")
    os.makedirs(folder, exist_ok=True)
    rows = run(args, folder)
    with open(os.path.join(args.out, "switches.jsonl"), "w", encoding="utf-8") as handle:
        handle.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    with open(os.path.join(args.out, "results.json"), "w", encoding="utf-8") as handle:
        json.dump(RESULTS, handle, ensure_ascii=False, indent=1)
    failed = sum(r["status"] == "FAIL" for r in RESULTS)
    print("%d checks, %d failed" % (len(RESULTS), failed))
    return 1 if failed or not RESULTS else 0


if __name__ == "__main__":
    raise SystemExit(main())
