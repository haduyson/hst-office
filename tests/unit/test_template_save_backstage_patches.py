# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Templates on the File view, read from the patches: the Save as Template button, the hint of the empty "My
Templates" that is not cut, OOXML templates without their extension, the replace question for "X.dotm" saved as
"X.dotx", and the Save As dialog that shows the template folder for a template format. The behaviour itself is
tested by CppunitTest_sfx2_hst_backstage_templates and tests/runtime/check-template-save-visible.py."""
import os
import re
import unittest

from _paths import ROOT

PATCHES = os.path.join(ROOT, "patches", "libreoffice")
NEW = ("hst-template-test-hierarchy-provider.patch", "hst-backstage-save-as-template-button.patch",
       "hst-template-empty-hint-fits.patch", "hst-template-ooxml-title-no-extension.patch",
       "hst-template-save-replace-query.patch", "hst-save-as-template-folder.patch")


def added(name):
    """Added lines per target file of a patch."""
    result, current = {}, None
    with open(os.path.join(PATCHES, name), encoding="utf-8") as handle:
        for line in handle.read().splitlines():
            match = re.match(r"^\+\+\+ b/(\S+)", line)
            if match:
                current = result.setdefault(match.group(1), [])
            elif current is not None and line.startswith("+"):
                current.append(line[1:])
    return {path: "\n".join(lines) for path, lines in result.items()}


def msgstr(text, context, msgid):
    match = re.search(r'msgctxt "%s"\nmsgid "%s"\nmsgstr "([^"]*)"' % (re.escape(context), re.escape(msgid)), text)
    return match and match.group(1)


class TemplateSaveBackstagePatchesTest(unittest.TestCase):
    def test_patches_are_last_in_the_series_in_order(self):
        with open(os.path.join(PATCHES, "series"), encoding="utf-8") as handle:
            series = [line.strip() for line in handle if line.strip() and not line.startswith("#")]
        positions = [series.index(name) for name in NEW]
        self.assertEqual(positions, sorted(positions))
        # after the released patches they build on
        self.assertLess(series.index("hst-template-save-visible.patch"), positions[0])

    def test_test_registers_the_hierarchy_provider(self):
        test = added(NEW[0])["sfx2/qa/cppunit/hstbackstagetemplates.cxx"]
        self.assertIn('registerContentProvider(xHierarchy, u"vnd.sun.star.hier"_ustr, true)', test)
        self.assertIn("CPPUNIT_ASSERT_GREATER(sal_uInt16(0), SfxDocumentTemplates().GetRegionCount())", test)

    def test_save_as_page_has_the_save_as_template_button(self):
        patch = added(NEW[1])
        self.assertIn('<object class="GtkButton" id="saveastemplate">', patch["sfx2/uiconfig/ui/hstbackstage.ui"])
        window = patch["sfx2/source/backstage/hstbackstagewindow.cxx"]
        self.assertIn('weld_button(u"saveastemplate"_ustr)', window)
        self.assertIn('CloseAndDispatch(u".uno:SaveAsTemplate"_ustr)', window)
        po = patch["translations/source/vi/sfx2/messages.po"]
        self.assertEqual(msgstr(po, "hstbackstage|saveastemplate", "Save as Template…"), "Lưu thành mẫu")

    def test_empty_my_templates_hint_is_short_and_its_column_fits_it(self):
        patch = added(NEW[2])
        with open(os.path.join(PATCHES, NEW[2]), encoding="utf-8") as handle:
            # the entry as the patch leaves it: context and added lines, without the removed ones
            text = re.sub(r"(?m)^[ +]", "", re.sub(r"(?m)^-(?!--).*\n", "", handle.read()))
        hint = msgstr(text, "STR_HST_BS_MY_TEMPLATES_EMPTY", "No templates yet: Save As > Save as Template")
        # it names the Save As page and its new button, by their Vietnamese labels
        self.assertEqual(hint, "Chưa có mẫu: Lưu thành ▸ Lưu thành mẫu")
        self.assertLess(len(hint), 42)  # the column is 42 digits wide
        window = patch["sfx2/source/backstage/hstbackstagewindow.cxx"]
        self.assertIn("get_pixel_size(rTemplate.aTitle)", window)
        self.assertIn("set_column_fixed_widths({ nTemplateWidth })", window)

    def test_ooxml_templates_are_titled_without_their_extension(self):
        patch = added(NEW[3])
        service = patch["sfx2/source/doc/doctemplates.cxx"]
        self.assertIn("aTitle.clear();", service)
        self.assertIn("aChildTitle = aFileName;", service)  # a second template of one name keeps its file name
        self.assertIn("testOoxmlTemplateIsListedWithoutExtension", patch["sfx2/qa/cppunit/hstbackstagetemplates.cxx"])

    def test_replacing_the_canonical_name_is_asked(self):
        patch = added(NEW[4])
        window = patch["sfx2/source/backstage/hstbackstagewindow.cxx"]
        self.assertIn("GetUnconfirmedReplaceURL(aURL, aWildcard)", window)
        self.assertIn("SfxResId(STR_QMSG_TEMPLATE_OVERWRITE)", window)
        self.assertIn("set_default_response(RET_NO)", window)
        self.assertIn("testReplacingTheCanonicalTemplateIsAsked", patch["sfx2/qa/cppunit/hstbackstagetemplates.cxx"])
        # the question reuses a string the Vietnamese catalog already translates
        with open(os.path.join(PATCHES, "hst-template-save-replace-query.patch"), encoding="utf-8") as handle:
            self.assertNotIn("translations/", handle.read())

    def test_save_as_dialog_shows_the_template_folder_for_a_template_format(self):
        patch = added(NEW[5])
        helper = patch["sfx2/source/dialog/filedlghelper.cxx"]
        self.assertIn("updateTemplateFolder();", helper)
        self.assertIn("sfx2::hst::GetUserTemplateFolder()", helper)
        self.assertIn("if ( !mbIsSaveDlg || mbExport || !mxFileDlg.is() )", helper)
        self.assertIn("mxFileDlg->setDisplayDirectory( maFolderBeforeTemplate );", helper)
        # the office's own dialog reports a filter change and follows the folder while it runs
        dialog = patch["fpicker/source/office/iodlg.cxx"]
        self.assertIn("FilterSelect();", dialog)
        self.assertIn("void SvtFileDialog::ShowFolder", dialog)
        self.assertIn("m_xDlg->ShowFolder(aDirectory);", patch["fpicker/source/office/OfficeFilePicker.cxx"])


if __name__ == "__main__":
    unittest.main()
