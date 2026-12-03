#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Screenshots of HST Office windows and dialogs, each with the boxes of its accessible controls, for the vertical
text-centering check (check-text-vertical-centering.py measures them).

Run with the office's own python (Windows: in the console user's session, remote.py HOST ui ...; Linux: any python
that imports uno after hst_gui.setup_uno, with HST_VCLPLUGIN=gen|gtk3 and an X display):
    text_vcenter_shots.py --instdir DIR --work DIR --out DIR [--theme light|dark] [--label NAME] [--port N] [case ...]
For every case: <out>/<label>-<case>.png and <out>/<label>-<case>.json ({"origin": [x, y], "nodes": [...]}: screen
position of the image's top-left pixel, and every showing accessible node with role, name, text, editable flag and
screen box). Editable single-line fields are filled with PROBE first (NARROW_PROBE when narrower than NARROW_WIDTH),
so every field shows capitals, stacked Vietnamese marks and descenders; a second shot (<case>-natural) keeps the
fields' own text. The sidebar-writer and sidebar-calc cases open the Properties deck of the sidebar.
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WINDOWS = os.name == "nt"

# The first glyph (H, alone before a space) has neither marks nor descenders: its ink is the capital band. Then
# stacked Vietnamese marks and descenders.
PROBE = "H ẾỞỮ gyp"
PROBE_LOG = []  # disabled spin fields of the run, written to probe-log.txt in the shot folder
# A field narrower than NARROW_WIDTH px cannot show the whole PROBE: it scrolls, and its first glyph is cut. Such a
# field gets the capital alone, which fits in any field that shows a capital at all.
NARROW_PROBE = "H"
NARROW_WIDTH = 100
SIDEBAR_DECK = ".uno:SidebarDeck.PropertyDeck"


EDITABLE_ROLES = ("TEXT", "SPIN_BOX")


def probe_for(width, scale=100):
    """The text a field of `width` screen pixels is filled with at a display scale of `scale` percent: a field
    narrower than NARROW_WIDTH logical pixels, i.e. NARROW_WIDTH * scale / 100 screen pixels, gets NARROW_PROBE."""
    return PROBE if width >= NARROW_WIDTH * scale / 100 else NARROW_PROBE


# name: (document factory or None for the document window itself, command or None)
CASES = {
    "writer": ("swriter", None),
    "calc": ("scalc", None),
    "impress": ("simpress", None),
    "find-replace": ("swriter", ".uno:SearchDialog"),
    "options": ("swriter", ".uno:OptionsTreeDialog"),
    "character": ("swriter", ".uno:FontDialog"),
    "paragraph": ("swriter", ".uno:ParagraphDialog"),
    "insert-table": ("swriter", ".uno:InsertTable"),
    "format-cells": ("scalc", ".uno:FormatCellDialog"),
    "special-character": ("swriter", ".uno:InsertSymbol"),
    "hyperlink": ("swriter", ".uno:HyperlinkDialog"),
    "templates": ("swriter", ".uno:NewDoc"),
    "page-style": ("swriter", ".uno:PageDialog"),
    "nd30": ("swriter", "org.hst.office.vi:Nd30Wizard"),
    "feature-search": ("swriter", ".uno:CommandPopup"),
    # views inside the document window: shot as that window
    "backstage": ("swriter", ".uno:HSTBackstage"),
    "start-center": ("start", None),
    "pdf": ("pdf", None),
    # the Properties deck of the sidebar, in a new document of its own (the sidebar stays open in it)
    "sidebar-writer": ("swriter", SIDEBAR_DECK),
    "sidebar-calc": ("scalc", SIDEBAR_DECK),
}
NO_PROMPTS = [("/org.openoffice.Office.HSTUpdate", "AutoCheck", "false"),
              ("/org.hasontech.hstoffice.UpdateCheck", "AutoCheck", "false")]
MAX_NODES = 4000


def role_names():
    import uno
    names = {}
    for name in ("TEXT", "COMBO_BOX", "SPIN_BOX", "PUSH_BUTTON", "TOGGLE_BUTTON", "BUTTON_DROPDOWN", "BUTTON_MENU",
                 "PAGE_TAB", "LABEL", "LIST_ITEM", "CHECK_BOX", "RADIO_BUTTON", "MENU_ITEM", "MENU", "STATUS_BAR",
                 "PARAGRAPH", "TREE_ITEM", "TABLE_CELL", "PANEL", "TOOL_BAR", "LIST", "TREE", "PAGE_TAB_LIST",
                 "SCROLL_PANE", "FILLER", "STATIC", "HEADING", "ROOT_PANE", "DIALOG", "FRAME", "WINDOW", "GROUP_BOX",
                 "SEPARATOR", "SCROLL_BAR", "PROGRESS_BAR", "SLIDER", "TOOL_TIP", "ICON", "PUSH_BUTTON_MENU",
                 "MENU_BAR", "NOTIFICATION", "BLOCK_QUOTE", "EDIT_BAR", "DOCUMENT_TEXT", "DOCUMENT_SPREADSHEET",
                 "DOCUMENT_PRESENTATION", "DOCUMENT", "OPTION_PANE", "TABLE", "COLUMN_HEADER", "ROW_HEADER"):
        try:
            names[uno.getConstantByName("com.sun.star.accessibility.AccessibleRole." + name)] = name
        except Exception:  # noqa: BLE001 - a role this version does not have
            continue
    return names


def state_flag(name):
    import uno
    return uno.getConstantByName("com.sun.star.accessibility.AccessibleStateType." + name)


def accessible_root(window):
    """Toolkit windows (VCLXWindow) hand their XAccessible out as a property."""
    try:
        return window.getAccessibleContext()
    except AttributeError:
        try:
            return window.getProperty("XAccessible").getAccessibleContext()
        except Exception:  # noqa: BLE001 - disposed, or no accessibility
            return None


def nodes(window, roles):
    """Showing accessible nodes below `window`, depth first, with screen boxes."""
    root = accessible_root(window)
    if root is None:
        return []
    showing, editable, multi = state_flag("SHOWING"), state_flag("EDITABLE"), state_flag("MULTI_LINE")
    enabled = state_flag("ENABLED")
    found, stack = [], [(root, 0)]
    while stack and len(found) < MAX_NODES:
        context, depth = stack.pop()
        try:
            states = context.getAccessibleStateSet()
            if not states & showing:
                continue
            role = roles.get(context.getAccessibleRole(), str(context.getAccessibleRole()))
            loc, size = context.getLocationOnScreen(), context.getSize()
            text = ""
            try:
                text = context.getText()[:120]
            except Exception:  # noqa: BLE001 - not an XAccessibleText
                pass
            found.append(dict(role=role, name=(context.getAccessibleName() or "")[:120], text=text,
                              editable=bool(states & editable), multiline=bool(states & multi),
                              enabled=bool(states & enabled), box=[loc.X, loc.Y, size.Width, size.Height],
                              depth=depth, id=len(found)))
            count = min(context.getAccessibleChildCount(), 400)
            for i in reversed(range(count)):
                child = context.getAccessibleChild(i)
                if child is not None:
                    stack.append((child.getAccessibleContext(), depth + 1))
        except Exception:  # noqa: BLE001 - nodes go away while a window builds itself
            continue
    return found


def fill_probe(window, roles, scale=100):
    """Put probe_for(width, scale) into every showing, enabled, editable single-line text or spin field below
    `window`. Returns (how many were filled, [(context, width)] of the spin fields among the candidates). A spin field
    is its own editable text (no TEXT child); some refuse setText, and some lose the probe when the window repaints,
    so the caller checks the spin fields on the shot itself (unshown_spins)."""
    filled, spins = 0, []
    for node_context in _contexts(window):
        try:
            states = node_context.getAccessibleStateSet()
            if roles.get(node_context.getAccessibleRole()) not in EDITABLE_ROLES:
                continue
            if not (states & state_flag("SHOWING") and states & state_flag("EDITABLE") and states & state_flag("ENABLED")):
                continue
            if states & state_flag("MULTI_LINE"):
                continue
            width = node_context.getSize().Width
        except Exception:  # noqa: BLE001 - not an accessible field
            continue
        if roles.get(node_context.getAccessibleRole()) == "SPIN_BOX":
            spins.append((node_context, width))
        try:
            node_context.setText(probe_for(width, scale))
            filled += 1
        except Exception:  # noqa: BLE001 - not an XAccessibleEditableText, or a read-only field
            continue
    return filled, spins


def unshown_spins(spins, scale):
    """The spin fields (from fill_probe) that do not show their probe in the shot just taken, as (failed, disabled)
    lists of widths. A disabled spin field cannot be typed into: it is reported apart from the enabled ones."""
    failed, disabled = [], []
    for context, width in spins:
        try:
            if context.getText() == probe_for(width, scale):
                continue
            enabled = bool(context.getAccessibleStateSet() & state_flag("ENABLED"))
        except Exception:  # noqa: BLE001 - the field went away
            continue
        (failed if enabled else disabled).append(f"{width} px")
    return failed, disabled


def _contexts(window):
    stack = [accessible_root(window)]
    seen = 0
    while stack and seen < MAX_NODES:
        context = stack.pop()
        if context is None:
            continue
        seen += 1
        yield context
        try:
            for i in range(min(context.getAccessibleChildCount(), 400)):
                child = context.getAccessibleChild(i)
                if child is not None:
                    stack.append(child.getAccessibleContext())
        except Exception:  # noqa: BLE001
            continue


class Platform:
    """Office start, window handles and window captures for the running OS."""

    def __init__(self, args):
        self.args = args
        self.scale = args.scale
        config = list(NO_PROMPTS) + [("/org.openoffice.Office.Common/Appearance", "ApplicationAppearance",
                                      "2" if args.theme == "dark" else "1")]
        if args.ui_lang:
            config.append(("/org.openoffice.Office.Linguistic/General", "UILocale", args.ui_lang))
        env = {"HST_UI_COAT": "0"} if args.coat_off else {}
        if WINDOWS:
            import hst_gui_windows
            self.office = hst_gui_windows.Office(args.instdir, args.work, args.port, config=config, env=env, ui=True)
        else:
            import hst_gui
            hst_gui.setup_uno(args.instdir)
            self.office = hst_gui.Office(args.instdir, args.work, args.port, display=os.environ.get("DISPLAY", ":97"),
                                         lang=args.lang, config=config, env=env)

    def top_windows(self):
        toolkit = self.office.service("com.sun.star.awt.Toolkit")
        return [toolkit.getTopWindow(i) for i in range(toolkit.getTopWindowCount())]

    def capture(self, window, path):
        """PNG of `window`; returns the screen position of the image's top-left pixel, or None."""
        if WINDOWS:
            import windows_gui_dialogs
            hwnd = windows_gui_dialogs.dialog_hwnd(window)
            if not hwnd:
                return None
            shot = os.path.join(HERE, "coat-window-shot.ps1")
            done = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", shot,
                                   "-Hwnd", str(hwnd), "-Path", path], capture_output=True, text=True, timeout=120)
            if done.returncode != 0:
                print(done.stdout, done.stderr, flush=True)
                return None
            return list(window_rect(hwnd)[:2])
        done = subprocess.run(["import", "-display", os.environ.get("DISPLAY", ":97"), "-window", "root", path],
                              capture_output=True, text=True, timeout=60)
        return [0, 0] if done.returncode == 0 else None


def window_rect(hwnd):
    import ctypes
    from ctypes import wintypes
    ctypes.windll.user32.SetProcessDPIAware()
    rect = wintypes.RECT()
    ctypes.windll.user32.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(rect))
    return rect.left, rect.top, rect.right, rect.bottom


def repaint(window):
    """Make the window paint again. A capture of a window in a disconnected Windows session (PrintWindow) shows its
    last composed picture, which an invalidated control alone does not renew; a size change does."""
    time.sleep(0.5)
    try:
        rect = window.getPosSize()
        window.setPosSize(rect.X, rect.Y, rect.Width + 1, rect.Height, 15)
        time.sleep(0.7)
        window.setPosSize(rect.X, rect.Y, rect.Width, rect.Height, 15)
    except Exception:  # noqa: BLE001 - a window without a size of its own
        pass
    time.sleep(1.0)


def shoot(platform, window, roles, out, stem, probe):
    """Natural shot, then (probe) the same window with probe texts in its fields. Returns the failures of the case: a
    shot that could not be taken, and an enabled spin field that does not show its probe in the probe shot."""
    results = []
    for kind in ("natural", "probe") if probe else ("natural",):
        spins = []
        if kind == "probe":
            filled, spins = fill_probe(window, roles, platform.scale)
            if not filled:
                break
            repaint(window)
        png = os.path.join(out, f"{stem}-{kind}.png")
        origin = platform.capture(window, png)
        if origin is None:
            results.append(f"{stem}-{kind}: capture failed")
            continue
        with open(os.path.join(out, f"{stem}-{kind}.json"), "w", encoding="utf-8") as handle:
            json.dump({"origin": origin, "nodes": nodes(window, roles), "scale": platform.scale}, handle,
                      ensure_ascii=False)
        if kind != "probe":
            continue
        failed, disabled = unshown_spins(spins, platform.scale)
        for width in failed:
            results.append(f"{stem}: enabled spin field of {width} does not show its probe")
        for width in disabled:
            PROBE_LOG.append(f"{stem}: spin field of {width} is disabled, not probed")
    return results


def run(args):
    platform = Platform(args)
    args.platform = platform
    roles = role_names()
    failures = []
    platform.office.start()
    try:
        ui = platform.office.service("com.sun.star.ui.test.UITest")
        docs = {}
        for name in args.cases or list(CASES):
            factory, command = CASES[name]
            if command == SIDEBAR_DECK:
                failures += _sidebar(platform, ui, factory, args, roles, f"{args.label}-{name}")
                continue
            if factory == "start":
                frame_window = _start_center(platform)
                time.sleep(4)
            else:
                if factory not in docs:
                    url = _pdf_url(args) if factory == "pdf" else f"private:factory/{factory}"
                    docs[factory] = platform.office.load(url)
                    time.sleep(4)
                frame_window = _frame_of(platform, docs[factory]).getContainerWindow()
            if command is None:
                frame_window.setPosSize(0, 0, args.width, args.height, 15)
                time.sleep(2)
                # the Start Center's one field gets the probe; document windows keep their own text
                failures += shoot(platform, frame_window, roles, args.out, f"{args.label}-{name}",
                                  probe=factory == "start")
                continue
            before = {id(w): w for w in platform.top_windows()}
            frame_window.setFocus()
            ui.executeDialog(command)
            time.sleep(args.wait)
            new = [w for w in platform.top_windows() if all(w != other for other in before.values())
                   and _visible(w)]
            if not new:
                failures += shoot(platform, frame_window, roles, args.out, f"{args.label}-{name}", probe=False)
                _escape(platform, frame_window)
                continue
            dialog = new[0]
            failures += shoot(platform, dialog, roles, args.out, f"{args.label}-{name}", probe=True)
            _close(dialog)
    finally:
        platform.office.stop()
    return failures


def _sidebar(platform, ui, factory, args, roles, stem):
    """A new document with the Properties deck open in its sidebar, probed like a dialog. The document is closed
    after the shot, so no other case sees the sidebar."""
    doc = platform.office.load(f"private:factory/{factory}", hidden=False)
    try:
        frame_window = _frame_of(platform, doc).getContainerWindow()
        frame_window.setPosSize(0, 0, args.width, args.height, 15)
        time.sleep(4)
        frame_window.setFocus()
        ui.executeCommand(SIDEBAR_DECK)
        time.sleep(args.wait)
        return shoot(platform, frame_window, roles, args.out, stem, probe=True)
    finally:
        doc.close(True)


def _frame_of(platform, component):
    """The frame of a loaded document; a viewer component (HST PDF) without a model: the active frame."""
    try:
        return component.getCurrentController().getFrame()
    except AttributeError:
        try:
            return component.getFrame()
        except AttributeError:
            return platform.office.desktop().getCurrentFrame()


def _start_center(platform):
    """A new frame showing the Start Center, as the office opens it when no document is open."""
    office = platform.office
    frame = office.desktop().findFrame("_blank", 0)
    container = frame.getContainerWindow()
    module = office.smgr.createInstanceWithArgumentsAndContext("com.sun.star.frame.StartModule", (container,),
                                                               office.ctx)
    frame.setComponent(module, module)
    module.attachFrame(frame)
    container.setVisible(True)
    return container


def _pdf_url(args):
    """A one-page PDF for the HST PDF viewer (made with the office's own export when not given)."""
    import uno
    path = args.pdf or os.path.join(args.work, "probe.pdf")
    if not os.path.exists(path):
        from com.sun.star.beans import PropertyValue
        doc = args.platform.office.load("private:factory/swriter", hidden=True)
        doc.getText().setString("HST Office: H ẾỞỮ gyp")
        prop = PropertyValue()
        prop.Name, prop.Value = "FilterName", "writer_pdf_Export"
        doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath(path)), (prop,))
        doc.close(True)
    return uno.systemPathToFileUrl(os.path.abspath(path))


def _visible(window):
    try:
        return window.isVisible()
    except Exception:  # noqa: BLE001
        return False


def _close(window):
    if WINDOWS:
        import windows_gui_dialogs
        windows_gui_dialogs.close_dialog(window)
        return
    try:
        window.endExecute()
    except Exception:  # noqa: BLE001 - modeless dialogs: dispose the window
        try:
            window.dispose()
        except Exception:  # noqa: BLE001
            pass
    time.sleep(1)


def _escape(platform, window):
    try:
        window.setFocus()
        ui = platform.office.service("com.sun.star.ui.test.UITest")
        ui.getTopFocusWindow().getChild("").executeAction("TYPE", _props(KEYCODE="ESC"))
    except Exception:  # noqa: BLE001 - nothing to dismiss
        pass
    time.sleep(1)


def _props(**values):
    from com.sun.star.beans import PropertyValue
    result = []
    for key, value in values.items():
        prop = PropertyValue()
        prop.Name, prop.Value = key, value
        result.append(prop)
    return tuple(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--instdir", required=True)
    parser.add_argument("--work", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--label", default="shot")
    parser.add_argument("--theme", choices=["light", "dark"], default="light")
    parser.add_argument("--lang", default="vi_VN.UTF-8", help="Linux only: LANG of the office")
    parser.add_argument("--ui-lang", help="UI language of the profile, e.g. en-US (default: the office's own)")
    parser.add_argument("--coat-off", action="store_true", help="HST_UI_COAT=0: the platform's own look")
    parser.add_argument("--port", type=int, default=2337)
    parser.add_argument("--scale", type=int, default=100,
                        help="the display scale in percent this run is at (recorded in the shots, sets the narrow limit)")
    parser.add_argument("--pdf", help="PDF for the pdf case (default: one exported from Writer)")
    parser.add_argument("--wait", type=float, default=6, help="seconds for a dialog to appear and paint")
    parser.add_argument("--width", type=int, default=1366)
    parser.add_argument("--height", type=int, default=768)
    parser.add_argument("cases", nargs="*", help=", ".join(CASES))
    args = parser.parse_args()
    unknown = [c for c in args.cases if c not in CASES]
    if unknown:
        parser.error("unknown case: " + ", ".join(unknown))
    os.makedirs(args.out, exist_ok=True)
    failures = run(args)
    for line in failures:
        print("FAILED", line, flush=True)
    with open(os.path.join(args.out, "probe-log.txt"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(failures + PROBE_LOG) + "\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
