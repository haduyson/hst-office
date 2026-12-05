# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Feature search (Alt+Q): common commands found by the names people type, and the bonus within one rank.

FeatureSearch.xcu gives the often used commands the names people use for them (Vietnamese, typed with or without
diacritics) and the names of the common office ribbons in English; each query must reach its command through the
keywords alone. hst-feature-search-rank-bonus.patch makes the bonus of HST commands (+8) and of commands with
keywords (+5) order results within one rank only: typing "Dán" lists Paste ("Dán") before "Chèn trích dẫn".
The ranking mirror is the one of test_feature_search_ux.py.
"""
import os
import re
import unicodedata
import unittest

import test_feature_search_ux as ux

PATCHES = os.path.join(ux.ROOT, "patches", "libreoffice")
RANK_PATCH = os.path.join(PATCHES, "hst-feature-search-rank-bonus.patch")
# Common commands as people name them: Vietnamese with and without diacritics, the usual spoken names, and the English
# names of the common office ribbons. The command is the one the HST ribbons and menus run: Writer and Slides align
# paragraphs with Start/End ("Căn trái"/"Căn phải"), Sheets align cells with Align*, the font colour button is
# .uno:Color, "New" is .uno:AddDirect (.uno:NewDoc is the template manager), the Sheets filter is .uno:DataFilterAutoFilter.
COMMON = (
    ("in đậm", ".uno:Bold"), ("in dam", ".uno:Bold"), ("chữ đậm", ".uno:Bold"), ("bold", ".uno:Bold"),
    ("in nghiêng", ".uno:Italic"), ("italic", ".uno:Italic"), ("gạch dưới", ".uno:Underline"), ("underline", ".uno:Underline"),
    ("gạch xuyên", ".uno:Strikeout"), ("lũy thừa", ".uno:SuperScript"), ("chu duoi", ".uno:SubScript"),
    ("bôi sáng", ".uno:CharBackColor"), ("highlight", ".uno:CharBackColor"), ("text highlight color", ".uno:CharBackColor"),
    ("màu chữ", ".uno:Color"), ("doi mau chu", ".uno:Color"), ("font color", ".uno:Color"),
    ("căn trái", ".uno:StartPara"), ("canh trai", ".uno:StartPara"), ("align left", ".uno:StartPara"),
    ("canh giữa", ".uno:CenterPara"), ("center", ".uno:CenterPara"), ("align center", ".uno:CenterPara"),
    ("căn phải", ".uno:EndPara"), ("align right", ".uno:EndPara"), ("căn đều hai bên", ".uno:JustifyPara"),
    ("justify", ".uno:JustifyPara"), ("canh trái", ".uno:AlignLeft"), ("align center", ".uno:AlignHorizontalCenter"),
    ("align right", ".uno:AlignRight"), ("justify", ".uno:AlignBlock"),
    ("thụt lề vào", ".uno:IncrementIndent"), ("increase indent", ".uno:IncrementIndent"),
    ("bỏ thụt lề", ".uno:DecrementIndent"), ("decrease indent", ".uno:DecrementIndent"),
    ("đánh số thứ tự", ".uno:DefaultNumbering"), ("numbered list", ".uno:DefaultNumbering"),
    ("bullet list", ".uno:DefaultBullet"), ("chèn ngắt trang", ".uno:InsertPagebreak"),
    ("insert page break", ".uno:InsertPagebreak"), ("ngắt phần", ".uno:InsertSection"), ("section break", ".uno:InsertSection"),
    ("chú thích cuối trang", ".uno:InsertFootnote"), ("ghi chu cuoi tai lieu", ".uno:InsertEndnote"),
    ("chèn số trang", ".uno:InsertPageNumberField"), ("page number", ".uno:InsertPageNumberField"),
    ("chèn ngày", ".uno:InsertDateField"), ("ngay gio", ".uno:InsertDateField"), ("date", ".uno:InsertDateField"),
    ("chèn ngày", ".uno:InsertDateFieldFix"), ("chèn ngày", ".uno:InsertCurrentDate"),
    ("insert footer", ".uno:InsertPageFooter"), ("chèn liên kết", ".uno:HyperlinkDialog"), ("insert link", ".uno:HyperlinkDialog"),
    ("chèn biểu đồ", ".uno:InsertObjectChart"), ("chèn ký tự", ".uno:InsertSymbol"), ("chèn công thức", ".uno:InsertObjectStarMath"),
    ("insert equation", ".uno:InsertObjectStarMath"), ("chèn dấu trang", ".uno:InsertBookmark"),
    ("cross-reference", ".uno:InsertReferenceField"), ("note", ".uno:InsertAnnotation"),
    ("chèn mục lục", ".uno:InsertMultiIndex"), ("insert table of contents", ".uno:InsertMultiIndex"),
    ("chú thích ảnh", ".uno:InsertCaptionDialog"), ("ngữ pháp", ".uno:SpellingAndGrammarDialog"),
    ("grammar", ".uno:SpellingAndGrammarDialog"), ("thống kê từ", ".uno:WordCountDialog"), ("synonyms", ".uno:ThesaurusDialog"),
    ("xuất ra pdf", ".uno:ExportDirectToPDF"), ("luu thanh pdf", ".uno:ExportDirectToPDF"), ("export pdf", ".uno:ExportDirectToPDF"),
    ("lưu mới", ".uno:SaveAs"), ("mở tệp", ".uno:Open"), ("open", ".uno:Open"), ("tạo mới", ".uno:AddDirect"),
    ("tep moi", ".uno:AddDirect"), ("new document", ".uno:AddDirect"), ("hiện ký tự không in", ".uno:ControlCodes"),
    ("show/hide", ".uno:ControlCodes"), ("hủy thao tác", ".uno:Undo"), ("làm lại thao tác", ".uno:Redo"),
    ("copy", ".uno:Copy"), ("cắt bỏ", ".uno:Cut"), ("cut", ".uno:Cut"), ("paste", ".uno:Paste"),
    ("find and replace", ".uno:SearchDialog"), ("bật theo dõi thay đổi", ".uno:TrackChanges"),
    ("chấp nhận tất cả thay đổi", ".uno:AcceptAllTrackedChanges"), ("accept all changes", ".uno:AcceptAllTrackedChanges"),
    ("hiển thị thay đổi", ".uno:ShowTrackedChanges"), ("show markup", ".uno:ShowTrackedChanges"),
    ("thư viện ảnh", ".uno:Gallery"), ("gallery", ".uno:Gallery"), ("lệnh tự động", ".uno:MacroManager"),
    ("view macros", ".uno:MacroManager"), ("danh mục điều hướng", ".uno:Navigator"), ("thước kẻ", ".uno:ShowRuler"),
    ("tự động tính tổng", ".uno:AutoSum"), ("loại bỏ trùng lặp", ".uno:HandleDuplicateRecords"),
    ("sắp xếp tùy chỉnh", ".uno:DataSort"), ("custom sort", ".uno:DataSort"), ("sort smallest to largest", ".uno:SortAscending"),
    ("sort z to a", ".uno:SortDescending"), ("bộ lọc tự động", ".uno:DataFilterAutoFilter"), ("filter", ".uno:DataFilterAutoFilter"),
    ("add slide", ".uno:InsertSlide"), ("tìm lệnh", ".uno:CommandPopup"), ("tell me", ".uno:CommandPopup"),
    ("cọ định dạng", ".uno:FormatPaintbrush"), ("hiển thị đánh dấu", ".uno:ShowTrackedChanges"),
    ("chèn phía trên", ".uno:InsertRowsBefore"), ("chen ben trai", ".uno:InsertColumnsBefore"),
    ("merge & center", ".uno:ToggleMergeCells"), ("insert rows", ".uno:InsertRowsBefore"),
    ("insert sheet columns", ".uno:InsertColumnsBefore"), ("delete rows", ".uno:DeleteRows"),
    ("insert pivot table", ".uno:DataDataPilotRun"), ("clear all formatting", ".uno:ResetAttributes"),
    ("change case", ".uno:ChangeCaseToUpper"), ("paper size", ".uno:PageDialog"), ("start mail merge", ".uno:MailMergeWizard"),
    # the labels before 2026-12-05 still find their command
    ("tự tính tổng", ".uno:AutoSum"), ("xóa trùng lặp", ".uno:HandleDuplicateRecords"),
    ("công thức mới", ".uno:InsertObjectStarMath"), ("công thức mới", ".uno:InsertMath"),
    ("phương trình", ".uno:InsertObjectStarMath"), ("phương trình", ".uno:InsertMath"),
    ("bản ghi", ".uno:TrackChanges"), ("ghi lại thay đổi", ".uno:TrackChanges"),
    ("hiện thay đổi được theo dõi", ".uno:ShowTrackedChanges"),
    ("hiện thay đổi được theo dõi", ".uno:ViewTrackChanges"), ("theo dõi thay đổi", ".uno:TraceChangeMode"),
    ("ghi lại thay đổi", ".uno:TraceChangeMode"))
# commands on no HST ribbon or menu: their keywords would add a second, different entry for the same name
NOT_ON_RIBBON = (".uno:LeftPara", ".uno:RightPara", ".uno:FontColor", ".uno:NewDoc", ".uno:AutoFilter")


def rank(entry, query):
    """The rank of scoreMatch without the bonus (100 the whole label ... 20 every word somewhere)."""
    return ux.score(entry, query) // 100


class FeatureSearchKeywordsTest(unittest.TestCase):
    def test_common_commands_by_usual_and_english_names(self):
        words = ux.keywords()
        for query, command in COMMON:
            with self.subTest(query=query, command=command):
                self.assertIn(command, words)
                entry = {"command": command, "keywords": words[command]}
                self.assertGreaterEqual(rank(entry, ux.fold(query)), 65)
                # decomposed input (macOS, some Vietnamese keyboards) finds the same
                self.assertEqual(ux.score(entry, ux.fold(unicodedata.normalize("NFD", query))),
                                 ux.score(entry, ux.fold(query)))

    def test_keywords_name_the_command_of_the_ribbon(self):
        words = ux.keywords()
        for command in NOT_ON_RIBBON:
            self.assertNotIn(command, words)

    def test_whole_label_before_hst_command_with_keywords(self):
        words = ux.keywords()
        citation = {"command": "org.hst.office.vi:CitationInsert", "label": ux.fold("Chèn trích dẫn"),
                    "keywords": words["org.hst.office.vi:CitationInsert"]}
        for keywords in (words[".uno:Paste"], ""):
            paste = {"command": ".uno:Paste", "label": ux.fold("Dán"), "keywords": keywords}
            for query in ("Dán", "dan", "DAN"):
                self.assertGreater(ux.score(paste, ux.fold(query)), ux.score(citation, ux.fold(query)))

    def test_bonus_never_lifts_an_entry_past_a_better_rank(self):
        # labels matching "dan" with every strength: whole label, start to a word end, whole word, start, word start, inside
        labels = ("dan", "dan xyz", "xyz dan", "danx", "xyz danx", "xdanx")
        for stronger, weaker in zip(labels, labels[1:]):
            plain = {"command": ".uno:Plain", "label": stronger}
            boosted = {"command": "org.hst.office.vi:Boosted", "label": weaker, "keywords": "zzz"}
            with self.subTest(stronger=stronger, weaker=weaker):
                self.assertGreater(ux.score(plain, "dan"), ux.score(boosted, "dan"))
        # a whole word of the keywords (75) before a word start of the keywords (65), whatever the bonus
        self.assertGreater(ux.score({"command": ".uno:A", "keywords": "xyz dan"}, "dan"),
                           ux.score({"command": "org.hst.office.vi:B", "keywords": "xyz danx"}, "dan"))
        # within one rank the bonus still orders: HST command with keywords first
        self.assertGreater(ux.score({"command": "org.hst.office.vi:B", "label": "xyz dan", "keywords": "zzz"}, "dan"),
                           ux.score({"command": ".uno:A", "label": "xyz dan"}, "dan"))

    def test_patch_turns_the_bonus_into_units(self):
        text = ux.read(RANK_PATCH)
        self.assertRegex(text, r'startsWith\("\.uno:"\)\)\n-\s+nScore \+= 8;\n\+\s+nBonus \+= 8;\n')
        self.assertRegex(text, r"m_aSearchableKeywords\.isEmpty\(\)\)\n-\s+nScore \+= 5;\n-\s+return nScore;\n"
                               r"\+\s+nBonus \+= 5;\n\+\s+return nScore \* 100 \+ nBonus;\n")
        self.assertIsNone(re.search(r"^\+.*nScore \+=", text, re.M))
        series = ux.read(os.path.join(PATCHES, "series")).split()
        self.assertGreater(series.index("hst-feature-search-rank-bonus.patch"), series.index("hst-feature-search-ux.patch"))


if __name__ == "__main__":
    unittest.main()
