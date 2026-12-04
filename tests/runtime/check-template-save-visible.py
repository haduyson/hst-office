#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""A template saved by the user is in "Mẫu của tôi" (My Templates) at once, driven through the real windows.

Usage (the build's own Python, an X display that already runs, e.g. Xvfb :151):
    <instdir>/program/python tests/runtime/check-template-save-visible.py --instdir <instdir> \
        [--workdir tests/output/template-save-visible] [--shots <dir>] [--display :151]

What a user does, through the UITest service on the "gen" plugin (real windows, screenshots of each step):
- a new profile: the New page of the File panel (Writer, Sheets, Slides) starts with the "Mẫu của tôi" group;
- File > Save As: click a template format (Writer .ott/.dotx, Sheets .ots/.xltx, Slides .potx), then "Duyệt"
  (or activate the format, as a double click): the save dialog offers that format, with its one canonical
  extension, in the user's template folder; Save; the file on disk has the canonical extension (.dotx, .xltx,
  .potx, never .dotm/.xltm/.potm, also when the name is typed with that extension); then, in the same
  window, the New page lists the template under "Mẫu của tôi" and opening it makes a new untitled document;
- File > Save as Template (.uno:SaveAsTemplate): "Mẫu của tôi" is chosen, typing a name enables Save;
- the Templates dialog (.uno:NewDoc) lists every saved template under "Mẫu của tôi".
Exit 1 when a check fails.
"""
import argparse
import os
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hst_gui  # noqa: E402
from hst_dialog_uitest import Checks, click, has_child, props, state  # noqa: E402

MY_TEMPLATES = "Mẫu của tôi"
COMMAND = ".uno:HSTBackstage"
# (application, extension shown in the Save As list, template name, how the dialog opens: "browse" (one click on
# the format, then Browse…) or "activate" (Enter on the format, as a double click), extension typed after the name)
SAVE_AS_CASES = (("swriter", "(.ott)", "Mau ODF van ban", "browse", ""),
                 ("swriter", "(.dotx)", "Mau DOTX van ban", "browse", ""),
                 ("swriter", "(.dotx)", "Mau DOTX go dotm", "activate", ".dotm"),
                 ("scalc", "(.ots)", "Mau ODF bang tinh", "browse", ""),
                 ("scalc", "(.xltx)", "Mau XLTX bang tinh", "browse", ""),
                 ("scalc", "(.xltx)", "Mau XLTX bam dup", "activate", ""),
                 ("simpress", "(.potx)", "Mau POTX trinh chieu", "browse", ""),
                 ("simpress", "(.potx)", "Mau POTX go potm", "activate", ".potm"))


class Run:
    def __init__(self, args):
        os.environ["HST_VCLPLUGIN"] = "gen"  # real X windows: screenshots show what a user sees
        hst_gui.setup_uno(args.instdir)
        self.office = hst_gui.Office(args.instdir, args.workdir, args.port, display=args.display, config=[
            ("/org.openoffice.Office.HSTUpdate", "AutoCheck", "false"),
            ("/org.hasontech.hstoffice.UpdateCheck", "AutoCheck", "false"),
            ("/org.openoffice.Office.Common/Misc", "UseSystemFileDialog", "false")])
        self.shots = args.shots
        self.checks = Checks()
        self.step = 0

    def shot(self, name):
        self.step += 1
        path = os.path.join(self.shots, "%02d-%s.png" % (self.step, name))
        hst_gui.screenshot(path, self.office.display)
        print("shot " + path, flush=True)

    def wait_top(self, want, timeout=30):
        """The focused top window once it has the widget `want`."""
        deadline = time.time() + timeout
        while time.time() < deadline:
            top = self.ui.getTopFocusWindow()
            if has_child(top, want):
                return top
            if has_child(top, "ok") and not has_child(top, "cancel"):  # a message box left by a failed step
                print("note: closed a message box: %r" % state(top).get("Text"), flush=True)
                click(top, "ok")
            time.sleep(0.3)
        raise AssertionError("no window with %s (focus: %r)" % (want, state(self.ui.getTopFocusWindow()).get("ID")))

    def template_folder(self):
        paths = self.office.service("com.sun.star.util.PathSettings")
        url = paths.getPropertyValue("Template_writable")
        return urllib.parse.unquote(url[len("file://"):]) if url.startswith("file://") else url

    def focus(self, doc):
        """Bring the document's window to the front with the keyboard focus (no window manager on Xvfb)."""
        frame = doc.getCurrentController().getFrame()
        frame.activate()
        window = frame.getContainerWindow()
        window.toFront()
        window.setFocus()
        time.sleep(0.5)
        return frame

    def open_panel(self, doc, page):
        frame = self.focus(doc)
        self.office.dispatch(frame, COMMAND)
        click(self.wait_top("navnew"), page)
        time.sleep(1)
        # looked up again: right after another window closed, the first lookup can be that window's
        return self.wait_top({"navnew": "newlist", "navsaveas": "formatlist"}[page])

    def close_panel(self, doc):
        self.office.dispatch(doc.getCurrentController().getFrame(), COMMAND)
        time.sleep(1)

    def new_page_rows(self, doc):
        top = self.open_panel(doc, "navnew")
        rows = top.getChild("newlist")
        texts = [state(rows.getChild(str(i)))["Text"] for i in range(int(state(rows)["Children"]))]
        return top, [tuple((t.split("\t") + [""])[:2]) for t in texts]

    def check_empty_group(self, app):
        doc = self.office.load("private:factory/" + app)
        time.sleep(2)
        _, rows = self.new_page_rows(doc)
        self.shot("new-page-empty-" + app)
        self.checks.equal(app + ": first group of the New page", rows[0][1] if rows else None, MY_TEMPLATES)
        self.close_panel(doc)
        doc.setModified(False)
        doc.close(True)

    def save_as_template(self, app, extension, name, how="browse", typed=""):
        doc = self.office.load("private:factory/" + app)
        time.sleep(2)
        self.focus(doc)
        if app == "swriter":
            doc.getText().setString(name)
        elif app == "scalc":
            doc.getSheets().getByIndex(0).getCellByPosition(0, 0).setString(name)
        else:
            doc.setModified(True)  # a new presentation is saved as it is
        top = self.open_panel(doc, "navsaveas")
        formats = top.getChild("formatlist")
        labels = [state(formats.getChild(str(i)))["Text"] for i in range(int(state(formats)["Children"]))]
        pos = next((i for i, label in enumerate(labels) if label.endswith(extension)), None)
        self.checks.equal("%s: Save As offers %s" % (app, extension), pos is not None, True)
        if pos is None:
            return doc, name
        formats.getChild(str(pos)).executeAction("SELECT", ())
        time.sleep(0.5)
        self.shot("save-as-%s-chosen" % extension.strip("(.)"))
        if how == "browse":
            top.getChild("saveasbrowse").executeAction("CLICK", ())  # one click on the format, then Browse…
        else:
            formats.executeAction("TYPE", props(KEYCODE="RETURN"))  # activates the format, as a double click
        dialog = self.wait_top("file_name")
        time.sleep(1)
        self.shot("save-as-%s-dialog" % extension.strip("(.)"))
        folder = state(dialog.getChild("current_path")).get("Text", "")
        file_type = state(dialog.getChild("file_type")).get("SelectEntryText", "")
        self.checks.equal("%s %s: the dialog starts in the user's template folder" % (app, extension),
                          folder.rstrip("/"), self.template_folder().rstrip("/"))
        self.checks.equal("%s %s: the dialog saves a template" % (app, extension), "mẫu" in file_type.lower(), True)
        # one pattern, the canonical extension: with two ("*.dotx;*.dotm") the Windows dialog appended the second
        self.checks.equal("%s %s: the dialog offers only %s" % (app, extension, extension),
                          ";" not in file_type and ".%sm" % extension.strip("(.)")[:-1] not in file_type, True)
        field = dialog.getChild("file_name")
        field.executeAction("TYPE", props(KEYCODE="CTRL+A"))  # the proposed name is replaced
        field.executeAction("TYPE", props(KEYCODE="BACKSPACE"))
        field.executeAction("TYPE", props(TEXT=name + typed))
        click(dialog, "open")
        time.sleep(3)
        if has_child(self.ui.getTopFocusWindow(), "yes"):  # "keep the current format?" for an OOXML template
            click(self.ui.getTopFocusWindow(), "yes")
            time.sleep(2)
        ext = extension.strip("(.)")
        other = ext[:-1] + "m" if ext in ("dotx", "xltx", "potx") else None  # the macro twin of the format
        # the real file name: the canonical extension only. A name typed with the twin's extension is saved
        # with the canonical one; this dialog appends it ("name.dotm.dotx"), the Windows one replaced it
        stems = (name, name + typed) if typed else (name,)
        on_disk = sorted(f for f in os.listdir(self.template_folder()) if f.startswith(name + "."))
        self.checks.equal("%s %s%s: one file on disk, %s" % (app, name, typed, " or ".join(s + "." + ext for s in stems)),
                          len(on_disk) == 1 and on_disk[0] in [s + "." + ext for s in stems], True)
        self.checks.equal("%s %s%s: no file ends in .%s" % (app, name, typed, other),
                          not other or not any(f.endswith("." + other) for f in on_disk), True)
        saved = on_disk[0] if len(on_disk) == 1 else name + "." + ext
        self.checks.equal("%s %s: the document is now %s" % (app, name, saved),
                          urllib.parse.unquote(doc.getURL()).endswith("/" + saved), True)
        return doc, saved[:-len(ext) - 1]

    @staticmethod
    def titled(title, name):
        """The templates service titles an OOXML template (no ODF title) by its file name, extension included."""
        return title == name or (title.startswith(name + ".") and "." not in title[len(name) + 1:])

    def check_listed(self, doc, app, name):
        """In the window the template was saved from: the New page lists it under "Mẫu của tôi"."""
        top, rows = self.new_page_rows(doc)
        rows = [(name if self.titled(title, name) else title, group) for title, group in rows]
        self.shot("new-page-after-" + name.replace(" ", "-"))
        self.checks.equal("%s: New page lists %r under %s" % (app, name, MY_TEMPLATES), (name, MY_TEMPLATES) in rows, True)
        mine = [i for i, row in enumerate(rows) if row[1] == MY_TEMPLATES]
        self.checks.equal("%s: %s leads the New page" % (app, MY_TEMPLATES), bool(mine) and mine == list(range(len(mine))), True)
        if (name, MY_TEMPLATES) in rows:  # open it: a new untitled document made from the template
            rows_widget = top.getChild("newlist")
            rows_widget.getChild(str(rows.index((name, MY_TEMPLATES)))).executeAction("SELECT", ())
            rows_widget.executeAction("TYPE", props(KEYCODE="RETURN"))  # activates the row, as a double click
            time.sleep(4)
            current = self.office.desktop().getCurrentComponent()
            self.checks.equal("%s: opening %r makes an untitled document" % (app, name),
                              bool(current) and current.getURL() == "", True)
            if current and current.getURL() == "":
                current.setModified(False)
                current.close(True)
        else:
            self.close_panel(doc)

    def check_save_as_template_dialog(self):
        doc = self.office.load("private:factory/swriter")
        time.sleep(2)
        doc.getText().setString("Mau luu thanh mau")
        self.focus(doc)
        self.ui.executeDialog(".uno:SaveAsTemplate")
        dialog = self.wait_top("categorylb")
        category = state(dialog.getChild("categorylb")).get("SelectEntryText")
        self.checks.equal("Save as Template: chosen category", category, MY_TEMPLATES)
        dialog.getChild("name_entry").executeAction("TYPE", props(TEXT="Mau luu thanh mau"))
        time.sleep(0.5)
        self.shot("save-as-template-dialog")
        self.checks.equal("Save as Template: Save enabled after typing a name",
                          state(dialog.getChild("ok")).get("Enabled"), "true")
        if state(dialog.getChild("ok")).get("Enabled") == "true":
            click(dialog, "ok")
        else:
            click(dialog, "cancel")
        time.sleep(2)
        self.checks.equal("Save as Template: saved in the user's template folder",
                          os.path.isfile(os.path.join(self.template_folder(), "Mau luu thanh mau.ott")), True)
        self.check_listed(doc, "swriter", "Mau luu thanh mau")
        doc.setModified(False)
        doc.close(True)

    def check_templates_dialog(self, names):
        self.ui.executeDialog(".uno:NewDoc")
        dialog = self.wait_top("filter_folder")
        click(dialog, "list_view_btn")
        dialog.getChild("filter_application").executeAction("SELECT", props(POS="0"))
        dialog.getChild("filter_folder").executeAction("SELECT", props(TEXT=MY_TEMPLATES))
        time.sleep(1.5)
        self.shot("templates-dialog-my-templates")
        rows = dialog.getChild("tree_list")
        titles = [state(rows.getChild(str(i)))["Text"].split("\t")[0] for i in range(int(state(rows)["Children"]))]
        for name in names:
            self.checks.equal("Templates dialog: %r under %s" % (name, MY_TEMPLATES),
                              any(self.titled(title, name) for title in titles), True)
        click(dialog, "close")

    def run(self):
        self.office.start()
        self.office.set_config("/org.hasontech.hstoffice.Welcome", "Shown", True)
        self.ui = self.office.service("com.sun.star.ui.test.UITest")
        holder = self.office.load("private:factory/swriter")  # keeps the office up between the documents
        try:
            for app in ("swriter", "scalc", "simpress"):
                try:
                    self.check_empty_group(app)
                except Exception as error:  # noqa: BLE001 - one case failing still runs the others
                    self.shot("error-empty-" + app)
                    self.checks.error("empty group " + app, error)
            saved = []
            for app, extension, name, how, typed in SAVE_AS_CASES:
                try:
                    doc, listed = self.save_as_template(app, extension, name, how, typed)
                    self.check_listed(doc, app, listed)
                    saved.append(listed)
                    doc.setModified(False)
                    doc.close(True)
                except Exception as error:  # noqa: BLE001 - one case failing still runs the others
                    self.shot("error-" + name.replace(" ", "-"))
                    self.checks.error("%s %s" % (app, extension), error)
            try:
                self.check_save_as_template_dialog()
                saved.append("Mau luu thanh mau")
            except Exception as error:  # noqa: BLE001
                self.checks.error("Save as Template", error)
            try:
                self.check_templates_dialog(saved)
            except Exception as error:  # noqa: BLE001
                self.checks.error("Templates dialog", error)
        finally:
            holder.setModified(False)
            self.office.stop()
        return self.checks.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--instdir", required=True, help="the installation (the folder with program/)")
    parser.add_argument("--workdir", default=os.path.join(hst_gui.ROOT, "tests", "output", "template-save-visible"))
    parser.add_argument("--shots", default=None, help="screenshots (default: <workdir>/shots)")
    parser.add_argument("--display", default=":151")
    parser.add_argument("--port", type=int, default=2163)
    args = parser.parse_args()
    args.shots = args.shots or os.path.join(args.workdir, "shots")
    return Run(args).run()


if __name__ == "__main__":
    sys.exit(main())
