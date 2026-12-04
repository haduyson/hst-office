#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""File > Save As in a DOTX, XLTX or POTX template format saves .dotx, .xltx or .potx on an INSTALLED HST Office
(Windows), and the template is in "Mẫu của tôi".

The Windows save dialog appends the extension after the last dot of its filter pattern to a name typed without one:
with "*.dotx;*.dotm" a DOTX template was saved as "name.dotm" and listed nowhere. For each case: a new document,
File panel ▸ Lưu thành ▸ the template format ▸ Duyệt (or Enter on the format, as a double click); in the Windows
save dialog the name is typed without an extension and Lưu is pressed; then the file on disk, the document's URL,
the New page of the File panel and the Templates dialog (.uno:NewDoc, which the Start Center's "Từ mẫu…" opens).

The panel is driven through the UITest service (its widget ids, as tests/runtime/check-template-save-visible.py on
Linux). The Windows save dialog (class #32770, refused by the input gate) gets its name and its Save button by
window messages sent to its own controls only, after its process was checked to be this office's soffice.bin.
Screenshots are PrintWindow images of the office's own windows only (<out>/NN-*.png).

Usage: "<install>\\program\\python.exe" tests/runtime/check-windows-template-save-ext.py --install DIR --out DIR
[--port 2173] [--cases writer-browse,...]. Exit 1 on any FAIL.
"""
import argparse
import ctypes
from ctypes import wintypes
import os
import struct
import sys
import threading
import time
import urllib.parse
import zlib

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import windows_gui as wg  # noqa: E402
from windows_ribbon_tab_click import _pixels  # noqa: E402

MY_TEMPLATES = "Mẫu của tôi"
PANEL = ".uno:HSTBackstage"
# case id -> (factory, window title part, Save As row suffix, how the dialog opens, template name)
CASES = {
    "writer-browse": ("swriter", "HST Writer", "(.dotx)", "browse", "Mau win dotx"),
    "writer-activate": ("swriter", "HST Writer", "(.dotx)", "activate", "Mau win dotx dup"),
    "calc-browse": ("scalc", "HST Sheets", "(.xltx)", "browse", "Mau win xltx"),
    "calc-activate": ("scalc", "HST Sheets", "(.xltx)", "activate", "Mau win xltx dup"),
    "impress-browse": ("simpress", "HST Slides", "(.potx)", "browse", "Mau win potx"),
    "writer-typed-dotm": ("swriter", "HST Writer", "(.dotx)", "browse", "Mau win go dotm"),
}
TYPED = {"writer-typed-dotm": ".dotm"}  # the name is typed with this extension

user32 = ctypes.windll.user32
_ENUM = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = (_ENUM, wintypes.LPARAM)
user32.EnumChildWindows.argtypes = (wintypes.HWND, _ENUM, wintypes.LPARAM)
user32.SendMessageW.argtypes = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, ctypes.c_void_p)
user32.SendMessageW.restype = ctypes.c_ssize_t
user32.PostMessageW.argtypes = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
user32.GetDlgCtrlID.argtypes = (wintypes.HWND,)
user32.GetParent.argtypes = (wintypes.HWND,)
user32.GetParent.restype = wintypes.HWND
user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
WM_GETTEXT, WM_GETTEXTLENGTH, WM_COMMAND, WM_CHAR, EM_SETSEL = 0x000D, 0x000E, 0x0111, 0x0102, 0x00B1
CB_GETCOUNT, CB_GETLBTEXT, CB_GETLBTEXTLEN = 0x0146, 0x0148, 0x0149
IDOK, ID_FILE_NAME, ID_FILE_TYPE, ID_NAME_EDIT = 1, 0x47C, 0x470, 1001


def props(**values):
    import uno
    out = []
    for name, value in values.items():
        prop = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
        prop.Name, prop.Value = name, value
        out.append(prop)
    return tuple(out)


def state(obj):
    return {p.Name: p.Value for p in obj.getState()}


def has_child(window, name):
    try:
        return name in window.getChildren()
    except Exception:  # noqa: BLE001
        return False


def write_png(path, width, height, bgra):
    """BGRA rows (top-down) as an RGB PNG."""
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        line = bgra[y * width * 4:(y + 1) * width * 4]
        rgb = bytearray(width * 3)
        rgb[0::3], rgb[1::3], rgb[2::3] = line[2::4], line[1::4], line[0::4]
        rows += rgb

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    with open(path, "wb") as handle:
        handle.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(bytes(rows), 6)) + chunk(b"IEND", b""))


def window_pid(hwnd):
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def class_name(hwnd):
    buf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buf, 256)
    return buf.value


def text_of(hwnd):
    size = user32.SendMessageW(hwnd, WM_GETTEXTLENGTH, 0, None)
    buf = ctypes.create_unicode_buffer(size + 1)
    user32.SendMessageW(hwnd, WM_GETTEXT, size + 1, ctypes.cast(buf, ctypes.c_void_p))
    return buf.value


def children(hwnd):
    found = []

    def visit(child, _param):
        found.append(child)
        return True
    user32.EnumChildWindows(hwnd, _ENUM(visit), 0)
    return found


class Run:
    def __init__(self, args):
        self.out = os.path.abspath(args.out)
        self.check = wg.Results(self.out, "template-save-ext")
        self.office = wg.WinOffice(os.path.abspath(args.install), os.path.join(self.out, "profile"), args.port,
                                   os.path.join(self.out, "logs"))
        self.cases = [c for c in args.cases.split(",") if c]
        self.step = 0
        self.ui = None

    # ----- evidence: PrintWindow of this office's windows only -----
    def shot(self, name, hwnd):
        self.step += 1
        path = os.path.join(self.out, "%02d-%s.png" % (self.step, name))
        try:
            if hwnd and window_pid(hwnd) in self.office.bin_pids_of_profile():
                write_png(path, *_pixels(hwnd))
                print("shot " + path, flush=True)
        except Exception as error:  # noqa: BLE001 - a missing shot must not hide a result
            print("shot failed %s: %s" % (name, error), flush=True)

    # ----- the File panel through UITest -----
    def wait_top(self, want, timeout=30):
        deadline = time.time() + timeout
        while time.time() < deadline:
            top = self.ui.getTopFocusWindow()
            if has_child(top, want):
                return top
            time.sleep(0.3)
        raise AssertionError("no window with %s" % want)

    def front(self, title_part):
        window = wg.find_window(lambda title: title_part in title, timeout=30)
        if window:
            wg.foreground(window[0])
            time.sleep(0.5)
        return window[0] if window else None

    def open_panel(self, doc, page):
        frame = doc.getCurrentController().getFrame()
        frame.activate()
        frame.getContainerWindow().setFocus()
        self.ui.executeCommand(PANEL)
        want = {"navnew": "newlist", "navsaveas": "formatlist"}[page]
        deadline = time.time() + 30
        while True:  # the focused window found first can be replaced while the panel opens: look it up again
            try:
                self.wait_top(page, timeout=5).getChild(page).executeAction("CLICK", ())
                time.sleep(1)
                return self.wait_top(want, timeout=5)
            except Exception:  # noqa: BLE001
                if time.time() > deadline:
                    raise
                time.sleep(1)

    @staticmethod
    def in_thread(action):
        """Run a UITest action from a thread: one that opens the modal save dialog returns only when it closes."""
        thread = threading.Thread(target=action, daemon=True)
        thread.start()
        thread.join(3)
        return thread

    # ----- the Windows save dialog -----
    def save_dialog(self, timeout=30):
        pids = set(self.office.bin_pids_of_profile())
        deadline = time.time() + timeout
        while time.time() < deadline:
            found = []

            def visit(hwnd, _param):
                if user32.IsWindowVisible(hwnd) and class_name(hwnd) == "#32770" and window_pid(hwnd) in pids:
                    found.append(hwnd)
                return True
            user32.EnumWindows(_ENUM(visit), 0)
            if found:
                return found[0]
            time.sleep(0.5)
        return None

    @staticmethod
    def control(dialog, ctrl_id, cls):
        return next((h for h in children(dialog) if user32.GetDlgCtrlID(h) == ctrl_id and class_name(h) == cls), None)

    def type_combo(self, dialog):
        """The "Save as type" list: the classic control id, else the combo box that is not the file name's."""
        combo = self.control(dialog, ID_FILE_TYPE, "ComboBox")
        if combo:
            return combo
        edit = self.name_field(dialog)
        name_box = user32.GetParent(edit) if edit else None
        return next((h for h in children(dialog) if class_name(h) == "ComboBox" and h != name_box), None)

    @staticmethod
    def combo_items(combo):
        out = []
        for i in range(max(0, user32.SendMessageW(combo, CB_GETCOUNT, 0, None))):
            buf = ctypes.create_unicode_buffer(max(0, user32.SendMessageW(combo, CB_GETLBTEXTLEN, i, None)) + 1)
            user32.SendMessageW(combo, CB_GETLBTEXT, i, ctypes.cast(buf, ctypes.c_void_p))
            out.append(buf.value)
        return out

    def file_types(self, dialog):
        combo = self.type_combo(dialog)
        return self.combo_items(combo) if combo else None

    def name_field(self, dialog):
        """The "File name" field: the classic control (cmb13), else the edit field with id 1001 of the Vista dialog."""
        box = self.control(dialog, ID_FILE_NAME, "ComboBoxEx32")
        edit = next((h for h in children(box) if class_name(h) == "Edit"), None) if box else None
        return edit or self.control(dialog, ID_NAME_EDIT, "Edit")

    def type_name_and_save(self, dialog, name, ext):
        edit = self.name_field(dialog)
        if not edit:
            raise AssertionError("no file name field in the save dialog")
        self.check.note("save dialog: proposed file name", text_of(edit))
        # typed into the field: the dialog takes the name from what is typed (WM_SETTEXT alone was ignored);
        # the characters go to this field's own window, not to whatever has the focus
        user32.SendMessageW(edit, EM_SETSEL, 0, ctypes.c_void_p(0xFFFFFFFF))  # all (-1 as an int)
        user32.SendMessageW(edit, WM_CHAR, 0x08, None)  # Backspace clears the selected proposal
        for char in name:
            user32.SendMessageW(edit, WM_CHAR, ord(char), None)
        time.sleep(0.5)
        self.check.note("save dialog: file name field", text_of(edit))
        user32.PostMessageW(dialog, WM_COMMAND, IDOK, 0)  # the Save button (IDOK), as Enter in the field

    # ----- one case -----
    def run_case(self, case):
        factory, title, suffix, how, name = CASES[case]
        ext = suffix.strip("(.)")
        doc = self.office.load("private:factory/" + factory)
        time.sleep(3)
        if factory == "swriter":
            doc.getText().setString(name)
        elif factory == "scalc":
            doc.getSheets().getByIndex(0).getCellByPosition(0, 0).setString(name)
        else:
            doc.setModified(True)
        hwnd = self.front(title)
        top = self.open_panel(doc, "navsaveas")
        formats = top.getChild("formatlist")
        labels = [state(formats.getChild(str(i)))["Text"] for i in range(int(state(formats)["Children"]))]
        pos = next((i for i, label in enumerate(labels) if label.endswith(suffix)), None)
        if not self.check("%s: Lưu thành offers %s" % (case, suffix), pos is not None, labels):
            return
        formats.getChild(str(pos)).executeAction("SELECT", ())
        time.sleep(0.5)
        self.shot("%s-format-chosen" % case, hwnd)
        if how == "browse":
            self.in_thread(lambda: top.getChild("saveasbrowse").executeAction("CLICK", ()))
        else:  # Enter activates the row, as a double click
            self.in_thread(lambda: formats.executeAction("TYPE", props(KEYCODE="RETURN")))
        dialog = self.save_dialog()
        if not self.check("%s: the Windows save dialog opens" % case, dialog is not None):
            return
        time.sleep(1.5)
        self.shot("%s-save-dialog" % case, dialog)
        types = self.file_types(dialog)
        if types is None or self.name_field(dialog) is None:  # evidence: the dialog's controls
            self.check.note("%s: save dialog controls (class, id, text)" % case,
                            [(class_name(h), user32.GetDlgCtrlID(h), text_of(h)[:60]) for h in children(dialog)][:80])
        self.check.note("%s: save dialog file types" % case, types)
        # the Windows list shows the type names only (no patterns): one type, the chosen format
        self.check("%s: the dialog offers one file type" % case, bool(types) and len(types) == 1, types)
        self.type_name_and_save(dialog, name + TYPED.get(case, ""), ext)
        time.sleep(4)
        keep = None
        try:
            keep = self.ui.getTopFocusWindow()
            if has_child(keep, "yes") and has_child(keep, "no"):  # "keep the current format?"
                self.check.note("%s: keep-format question" % case, state(keep).get("Text"))
                keep.getChild("yes").executeAction("CLICK", ())
                time.sleep(3)
        except Exception:  # noqa: BLE001
            pass
        folder = self.template_folder()
        on_disk = sorted(f for f in os.listdir(folder) if f.startswith(name + ".")) if folder else []
        typed = TYPED.get(case, "")
        # a name typed with the macro twin's extension is saved with the canonical one: either replaced
        # ("name.dotx") or appended to ("name.dotm.dotx"), never "name.dotm"
        accepted = ["%s.%s" % (stem, ext) for stem in ((name, name + typed) if typed else (name,))]
        self.check("%s: file on disk is %s" % (case, " or ".join(accepted)),
                   len(on_disk) == 1 and on_disk[0] in accepted, {"folder": folder, "files": on_disk})
        self.check("%s: no file ends in .%sm" % (case, ext[:-1]),
                   not any(f.endswith("." + ext[:-1] + "m") for f in on_disk), on_disk)
        saved = on_disk[0] if len(on_disk) == 1 else "%s.%s" % (name, ext)
        url = urllib.parse.unquote(doc.getURL())
        self.check("%s: the document is now %s" % (case, saved), url.endswith("/" + saved), url)
        self.shot("%s-after-save" % case, self.front(name))
        listed = saved[:-len(ext) - 1] if saved.endswith("." + ext) else saved
        self.check_new_page(doc, case, listed, hwnd)
        doc.setModified(False)
        doc.close(True)
        time.sleep(1)
        return listed

    def check_new_page(self, doc, case, name, hwnd):
        top = self.open_panel(doc, "navnew")
        rows = top.getChild("newlist")
        texts = [state(rows.getChild(str(i)))["Text"] for i in range(int(state(rows)["Children"]))]
        pairs = [tuple((t.split("\t") + [""])[:2]) for t in texts]
        self.shot("%s-new-page" % case, hwnd)
        self.check("%s: New page lists %r under %s" % (case, name, MY_TEMPLATES),
                   any(self.titled(t, name) and g == MY_TEMPLATES for t, g in pairs), pairs[:12])
        self.ui.executeCommand(PANEL)  # closes the panel
        time.sleep(1)

    @staticmethod
    def titled(title, name):
        """An OOXML template is titled by its file name, extension included (the canonical one only)."""
        return title == name or title.startswith(name + ".") and title[len(name) + 1:] in ("dotx", "xltx", "potx")

    def template_folder(self):
        url = self.office.service("com.sun.star.util.PathSettings").getPropertyValue("Template_writable")
        import uno
        return uno.fileUrlToSystemPath(self.office.expand(url)) if url else ""

    def check_templates_dialog(self, names):
        self.ui.executeDialog(".uno:NewDoc")
        dialog = self.wait_top("filter_folder")
        dialog.getChild("list_view_btn").executeAction("CLICK", ())
        dialog.getChild("filter_application").executeAction("SELECT", props(POS="0"))
        dialog.getChild("filter_folder").executeAction("SELECT", props(TEXT=MY_TEMPLATES))
        time.sleep(1.5)
        self.shot("templates-dialog", self.front("Mẫu"))
        rows = dialog.getChild("tree_list")
        titles = [state(rows.getChild(str(i)))["Text"].split("\t")[0] for i in range(int(state(rows)["Children"]))]
        self.check.note("Templates dialog ▸ %s" % MY_TEMPLATES, titles)
        for name in names:
            self.check("Templates dialog (Start Center ▸ Từ mẫu…): %r under %s" % (name, MY_TEMPLATES),
                       any(self.titled(t, name) for t in titles), titles)
        dialog.getChild("close").executeAction("CLICK", ())
        time.sleep(1)

    def seed_profile(self):
        """What a seeded test profile has: no welcome, no tip of the day, no update check, no recovery."""
        import uno
        for node, name, value in (("/org.hasontech.hstoffice.Welcome", "Shown", True),
                                  ("/org.openoffice.Office.Common/Misc", "ShowTipOfTheDay", False),
                                  ("/org.openoffice.Office.HSTUpdate", "AutoCheck", False),
                                  ("/org.hasontech.hstoffice.UpdateCheck", "AutoCheck", False)):
            try:
                arg = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
                arg.Name, arg.Value = "nodepath", node
                access = self.office.service("com.sun.star.configuration.ConfigurationProvider")\
                    .createInstanceWithArguments("com.sun.star.configuration.ConfigurationUpdateAccess", (arg,))
                access.setPropertyValue(name, value)
                access.commitChanges()
            except Exception as error:  # noqa: BLE001 - a node this build does not have
                self.check.note("profile %s/%s" % (node, name), error)

    def dismiss_dialogs(self, timeout, settle=3):
        """Close the office's start-up dialogs with WM_CLOSE (no keys, no screenshot of the screen)."""
        seen, deadline = [], time.time() + timeout
        while time.time() < deadline:
            for window, title in wg.dialogs(self.office):
                seen.append(title)
                wg.close_dialog(window)
                deadline = min(deadline, time.time() + settle)
            time.sleep(0.5)
        return seen

    def run(self):
        holder = None
        try:
            self.office.start(fresh=True)
            self.ui = self.office.service("com.sun.star.ui.test.UITest")
            self.seed_profile()
            self.check.note("start-up dialogs closed", self.dismiss_dialogs(40))
            holder = self.office.load("private:factory/swriter")
            time.sleep(2)
            self.check.note("dialogs closed after the first document", self.dismiss_dialogs(8))
            done = []
            for case in self.cases:
                try:
                    listed = self.run_case(case)
                    if listed:
                        done.append(listed)
                except Exception:  # noqa: BLE001 - one case failing still runs the others
                    import traceback
                    self.check("%s: harness" % case, False, traceback.format_exc())
                    dialog = self.save_dialog(timeout=1)
                    if dialog:  # Cancel (IDCANCEL) of the save dialog left open by the failed case
                        user32.PostMessageW(dialog, WM_COMMAND, 2, 0)
                        time.sleep(2)
            try:
                self.check_templates_dialog(done)
            except Exception:  # noqa: BLE001
                import traceback
                self.check("Templates dialog: harness", False, traceback.format_exc())
        finally:
            try:
                for component in list(self.office.desktop.getComponents()):
                    try:
                        component.setModified(False)
                    except Exception:  # noqa: BLE001
                        pass
            except Exception:  # noqa: BLE001
                pass
            self.office.stop()
        return self.check.exit_code()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--install", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--port", type=int, default=2173)
    parser.add_argument("--cases", default=",".join(CASES))
    args = parser.parse_args()
    return Run(args).run()


if __name__ == "__main__":
    sys.exit(main())
