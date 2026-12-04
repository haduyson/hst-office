# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST PDF page changes and pictures to pages (hst-pdf-pages-images.patch): wiring that the C++ build cannot check."""
import os
import re
import unittest

from _paths import ROOT
from patch_sections import added, after, sections

PATCH = "hst-pdf-pages-images.patch"
PO = "translations/source/vi/xmlsecurity/messages.po"
HRC = "xmlsecurity/inc/strings.hrc"
WINDOW = "xmlsecurity/source/hstpdf/pdfviewerwindow.cxx"
DIALOG = "xmlsecurity/source/hstpdf/pdfimagesdialog.cxx"
UIS = ("xmlsecurity/uiconfig/ui/hstpdfimages.ui", "xmlsecurity/uiconfig/ui/hstpdfpagemenu.ui")
VIEWER_UI = "xmlsecurity/uiconfig/ui/hstpdfviewer.ui"


def po_pairs():
    """{(msgctxt, msgid): msgstr} added to the Vietnamese catalogue."""
    return {(m.group(1), m.group(2)): m.group(3) for m in
            re.finditer(r'msgctxt "([^"]*)"\nmsgid "((?:[^"\\]|\\.)*)"\nmsgstr "((?:[^"\\]|\\.)*)"', added(PATCH, PO))}


def ui_texts(text):
    """(context, text) of every translatable string of a .ui text."""
    return set(re.findall(r'translatable="yes" context="([^"]+)">([^<]+)<', text))


class Series(unittest.TestCase):
    def test_no_later_patch_changes_its_files(self):
        # The checks below read the files as this patch leaves them, so no later patch may change one of them;
        # patches of other files may follow it.
        with open(os.path.join(ROOT, "patches", "libreoffice", "series"), encoding="utf-8") as handle:
            series = [line.strip() for line in handle if line.strip() and not line.startswith("#")]
        self.assertEqual(series.count(PATCH), 1)
        files = set(sections(PATCH))
        later = [(name, path) for name in series[series.index(PATCH) + 1:] for path in sections(name)
                 if path in files]
        self.assertEqual(later, [])

    def test_builds_the_new_sources_and_dialogs(self):
        library = added(PATCH, "xmlsecurity/Library_xmlsecurity.mk")
        for name in ("pdfimagepages", "pdfimagesdialog", "pdfpageedit", "pdfsafesave"):
            self.assertIn("xmlsecurity/source/hstpdf/%s " % name, library)
            self.assertIn("xmlsecurity/source/hstpdf/%s.cxx" % name, sections(PATCH))
        self.assertIn("pdfium", library)
        # page import/extract (FPDF_ImportPagesByIndex) lives in fpdf_ppo, not built upstream
        self.assertIn("UnpackedTarball/pdfium/fpdfsdk/fpdf_ppo", added(PATCH, "external/pdfium/Library_pdfium.mk"))
        ui_mk = added(PATCH, "xmlsecurity/UIConfig_xmlsec.mk")
        for ui in UIS:
            self.assertIn(ui[:-3], ui_mk)
        self.assertIn("xmlsecurity/qa/unit/pdfsigning/hstpdfedit",
                      added(PATCH, "xmlsecurity/CppunitTest_xmlsecurity_pdfsigning.mk"))

    def test_the_pictures_service_is_registered(self):
        component = added(PATCH, "xmlsecurity/util/xmlsecurity.component")
        self.assertIn('name="org.hasontech.comp.PdfFromImages"', component)
        self.assertIn('constructor="org_hasontech_comp_PdfFromImages_get_implementation"', component)
        self.assertIn('<service name="org.hasontech.hstoffice.PdfFromImages"/>', component)
        self.assertIn("org.hasontech.comp.PdfFromImages", added(PATCH, "xmlsecurity/util/xmlsecurity.component.dds"))
        controller = added(PATCH, "xmlsecurity/source/hstpdf/pdfviewercontroller.cxx")
        self.assertIn("org_hasontech_comp_PdfFromImages_get_implementation", controller)
        self.assertIn("queryClose()", controller)  # closing with unsaved page changes asks


class Vietnamese(unittest.TestCase):
    def test_every_new_message_is_translated(self):
        pairs = po_pairs()
        contexts = {ctx: msgstr for (ctx, _id), msgstr in pairs.items()}
        new_ids = re.findall(r'#define (STR_HSTPDF_\w+)\s+NC_\("\1", "', added(PATCH, HRC))
        self.assertGreater(len(new_ids), 30)
        for string_id in new_ids:
            self.assertTrue(contexts.get(string_id), string_id)

    def test_every_new_ui_text_is_translated(self):
        pairs = po_pairs()
        texts = set()
        for ui in UIS:
            texts |= ui_texts(added(PATCH, ui))
        texts |= {t for t in ui_texts(added(PATCH, VIEWER_UI))}
        texts = {(ctx, text) for ctx, text in texts if ctx != "stock"}
        self.assertGreater(len(texts), 30)
        for key in texts:
            self.assertTrue(pairs.get(key), key)

    def test_vietnamese_mnemonics_are_unique(self):
        # one access key per item of the page menu, and per label and button of the pictures dialog
        pairs = po_pairs()
        for prefix, skip in (("hstpdfpagemenu|", ()), ("hstpdfimages|", ("pagesize", "quality", "tooltip_text"))):
            keys = {}
            for (ctx, _msgid), msgstr in pairs.items():
                if not ctx.startswith(prefix) or any(part in ctx for part in skip) or "_" not in msgstr:
                    continue
                key = msgstr[msgstr.index("_") + 1].casefold()
                self.assertNotIn(key, keys, "%s and %s share %r" % (keys.get(key), ctx, key))
                keys[key] = ctx

    def test_mnemonics_and_placeholders_survive_translation(self):
        for (ctx, msgid), msgstr in po_pairs().items():
            for mark in ("%1", "%2"):
                self.assertEqual(mark in msgid, mark in msgstr, ctx)
            if "|" in ctx and "_" in msgid:
                self.assertIn("_", msgstr, ctx)


class Wiring(unittest.TestCase):
    def test_page_menu_items_are_handled(self):
        menu = added(PATCH, UIS[1])
        window = after(PATCH, WINDOW)
        for item in re.findall(r'<object class="GtkMenuItem" id="(\w+)"', menu):
            self.assertIn('"%s"' % item, window, item)

    def test_dialog_widgets_exist(self):
        ui = added(PATCH, UIS[0])
        dialog = added(PATCH, DIALOG)
        for widget in re.findall(r'weld_\w+\(u"(\w+)"_ustr\)', dialog):
            self.assertIn('id="%s"' % widget, ui, widget)

    def test_viewer_has_save_and_page_tools(self):
        ui = after(PATCH, VIEWER_UI)
        window = after(PATCH, WINDOW)
        for widget in ("save", "rotatepagesleft", "rotatepagesright", "deletepages", "pagemore"):
            self.assertIn('id="%s"' % widget, ui)
            self.assertIn('u"%s"_ustr' % widget, window)

    def test_save_never_goes_through_odf(self):
        window = added(PATCH, WINDOW)
        self.assertIn("writeFileSafely", window)
        self.assertNotIn("draw_pdf_Export", window)
        self.assertNotIn(".odg", window)

    def test_short_pdf_passwords_are_accepted(self):
        # the office password dialog asks for 5 characters by default; a PDF password may be shorter
        window = after(PATCH, WINDOW)
        dialogs = window.count("SfxPasswordDialog aDialog(")
        self.assertGreaterEqual(dialogs, 3)
        self.assertEqual(window.count("aDialog.SetMinLen(1);"), dialogs)
        controller = added(PATCH, "xmlsecurity/source/hstpdf/pdfviewercontroller.cxx")
        self.assertIn("utl::MediaDescriptor::PROP_PASSWORD", controller)

    def test_extraction_guards_the_protection(self):
        # the extracted pages are an unprotected file: refused without the copy permission, asked first
        # from any protected file (the copy that keeps the protection is offered), before anything is written
        window = after(PATCH, WINDOW)
        body = window[window.index("bool PdfViewerWindow::extractPages("):]
        body = body[:body.index("\n}\n")]
        refuse, confirm = body.index("permitsExtraction()"), body.index("STR_HSTPDF_EXTRACT_UNPROTECTED")
        self.assertLess(refuse, confirm)
        self.assertLess(confirm, body.index("FileDialogHelper"))
        self.assertLess(confirm, body.index("writeFileSafely"))
        self.assertIn("isEncrypted() && !bUnprotectedConfirmed", body)
        self.assertIn("saveCopy(OUString())", body[confirm:])
        self.assertIn('u"Unprotected"_ustr', window)
        test = added(PATCH, "xmlsecurity/qa/unit/pdfsigning/hstpdfedit.cxx")
        self.assertIn("testExtractionNeedsCopyPermission", test)
        self.assertIn("xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-no-copy.pdf.b64", sections(PATCH))

    def test_test_commands(self):
        window = added(PATCH, WINDOW)
        for command in ("SelectPages", "DeletePages", "RotatePages", "MovePages", "InsertBlankPage", "InsertImages",
                        "CreateFromImages", "ExtractPages", "Undo", "Redo", "Save"):
            self.assertIn("HSTPdf%s" % command, window)


if __name__ == "__main__":
    unittest.main()
