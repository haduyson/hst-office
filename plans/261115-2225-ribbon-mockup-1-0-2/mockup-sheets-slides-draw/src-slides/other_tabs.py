"""Table of the Slides tabs not drawn in the window: groups in visual order, levels and collapse order from
data/ribbon/adaptive-ladders.json, commands with their KeyTip (keytips-office-parity.json) and shortcut."""
import html, json

D = '/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/d'

# tab label, KeyTip label id, box id, reference tab, [(group id, Vietnamese caption, [(command label, UNO, reference control)]), ...], note
# KeyTips: the letter of the reference control (office-keytips-reference.json, presentation app); '' = no matching control.
TABS = [
  ('Thiết kế', 'DesignLabel', 'pmhbDesign', 'Design', [
    ('gdDesignTheme', 'Chủ đề', [('Thư viện màu chủ đề (ô 96 px, 6/4/3 ô)', '', 'Themes')]),
    ('gdDesignCustomize', 'Tùy chỉnh', [('Kích cỡ trang chiếu', 'SlideSetup', 'Slide Size'), ('Định dạng nền', '', 'Format Background'),
                                         ('Đổi trang chiếu cái', '', ''), ('Nền trang cái', '', ''), ('Đối tượng trang cái', '', '')])],
   'Chủ đề là thư viện và là nhóm chính: co 6 → 4 → 3 ô trước mọi nhóm, nhưng thu thành nút sau cùng; Tùy chỉnh xuống M, S, C ở giữa.'),
  ('Chuyển tiếp', 'TransitionsLabel', 'pmhbTransitions', 'Transitions', [
    ('gdTransitionsSlide', 'Chuyển tiếp đến trang chiếu này', [('Xem trước', '', 'Preview'), ('Thư viện chuyển tiếp (ô 96 px)', '', 'Transition Effects'),
                                                             ('Tùy chọn chuyển tiếp', 'SlideChangeWindow', 'Effect Options')]),
    ('gdTransitionsHstTiming', 'Thời gian', [('Thời lượng', '', 'Duration'), ('Tự chuyển sau', '', 'After'), ('Áp dụng cho tất cả', '', 'Apply To All')])],
   'Thư viện co 6 → 4 → 3 ô trước, rồi Thời gian xuống M, S, C; nhóm thư viện thu sau cùng.'),
  ('Hiệu ứng', 'AnimationsLabel', 'pmhbAnimations', 'Animations', [
    ('gdAnimationsMain', 'Hiệu ứng', [('Xem trước', '', 'Preview'), ('Thư viện hiệu ứng (ô 96 px)', '', 'Animation Styles'),
                                     ('Ngăn hiệu ứng', 'CustomAnimation', 'Animation Pane')])],
   'Một nhóm; thư viện co 6 → 4 → 3 ô, rồi cả nhóm mới thu.'),
  ('Trình chiếu', 'SlideShowLabel', 'pmhbSlideShow', 'Slide Show', [
    ('gdShowSlide', 'Bắt đầu trình chiếu', [('Từ đầu', 'Presentation', 'From Beginning'), ('Từ trang hiện tại', 'PresentationCurrentSlide', 'From Current Slide'),
                                            ('Trình chiếu tùy chỉnh', 'CustomShowDialog', 'Custom Slide Show')]),
    ('gdShowSettings', 'Thiết lập', [('Thiết lập trình chiếu', 'PresentationDialog', 'Set Up Slide Show...'), ('Diễn tập thời gian', 'RehearseTimings', 'Rehearse Timings'),
                                     ('Ẩn trang chiếu', 'HideSlide', 'Hide Slide'), ('Hiện trang chiếu', '', '')])],
   'Bắt đầu trình chiếu là nhóm chính, thu sau cùng.'),
  ('Xem lại', 'ReviewLabel', 'pmhbReview', 'Review', [
    ('gdReviewSpelling', 'Soát lỗi', [('Chính tả', 'SpellDialog', 'Spelling...'), ('Từ đồng nghĩa', 'ThesaurusDialog', 'Thesaurus...')]),
    ('gdReviewHstAccessibility', 'Trợ năng', [('Kiểm tra trợ năng', 'SidebarDeck.A11yCheckDeck', 'Check Accessibility')]),
    ('gdReviewHstLanguage', 'Ngôn ngữ', [('Ngôn ngữ', '', 'Language')]),
    ('gdReviewComments', 'Chú thích', [('Chú thích mới', 'InsertAnnotation', 'New Comment'), ('Trước', 'PreviousAnnotation', 'Previous'),
                                        ('Tiếp', 'NextAnnotation', 'Next'), ('Xóa', 'DeleteAnnotation', 'Delete'), ('Hiện chú thích', 'ShowAnnotations', 'Show Comments')]),
    ('gdReviewRedact', 'Che thông tin', [('Che thông tin', '', '')])],
   'Soát lỗi là nhóm chính, thu sau cùng.'),
  ('Xem', 'ViewLabel', 'pmhbView', 'View', [
    ('gdViewMode', 'Dạng xem', [('Thường', 'NormalMultiPaneGUI', 'Normal'), ('Dàn bài', 'OutlineMode', 'Outline View'), ('Sắp xếp trang chiếu', 'DiaMode', 'Slide Sorter'),
                                ('Trang ghi chú', 'NotesMode', 'Notes Page')]),
    ('gdViewMaster', 'Dạng xem trang cái', [('Trang chiếu cái', 'SlideMasterPage', 'Slide Master'), ('Ghi chú cái', 'NotesMasterPage', 'Notes Master'),
                                           ('Bản phát tay cái', 'HandoutMode', 'Handout Master')]),
    ('gdViewOptions', 'Hiện', [('Thước', 'ShowRuler', 'Ruler')]),
    ('gdViewGrid', 'Lưới và bám dính', [('Lưới', 'GridVisible', 'Gridlines'), ('Đường gióng', 'HelplinesVisible', 'Guides')]),
    ('gdViewZoom', 'Phóng to/thu nhỏ', [('Phóng to/thu nhỏ', 'Zoom', 'Zoom...'), ('Vừa cửa sổ', 'ZoomPage', 'Fit to Window')]),
    ('gdViewColor', 'Màu/Thang xám', [('Màu', '', 'Color'), ('Thang xám', '', 'Grayscale')]),
    ('gdViewWindow', 'Cửa sổ', [('Cửa sổ mới', 'NewWindow', 'New Window')])],
   'Dạng xem là nhóm chính, thu sau cùng.'),
  ('Trợ giúp', 'HelpLabel', 'pmhbHelp', 'Help', [
    ('gdHelp', 'Trợ giúp', [('Trợ giúp', 'HelpIndex', 'Help'), ('Báo lỗi', 'org.hst.office.vi:ReportError', 'Contact Support...'), ('Kiểm tra cập nhật', '', '')])],
   'Một nhóm, đủ chỗ ở mọi bề ngang từ 1100 px.'),
  ('Phần mở rộng', 'ExtensionLabel', 'pmhbExtension', '', [
    ('gdExtensionHstText', 'Tiện ích Việt', [('Văn bản hành chính mới', '', ''), ('Chuyển mã Unicode', '', ''), ('Đọc số thành chữ', '', '')]),
    ('gdExtensionHstSolutions', 'Giải pháp', [('Giải pháp HASON TECH', '', '')]),
    ('gdExtensionHstAddins', 'Phần bổ trợ', [('Quản lý phần mở rộng', '', '')]),
    ('gdExtensionHstDeveloper', 'Nhà phát triển', [('Chạy macro', '', ''), ('Sửa macro', '', ''), ('Quản lý macro', '', ''), ('Bảo mật macro', '', '')]),
    ('pmhbExtensionAddons', 'Phần mở rộng đã cài', [('Nút của phần mở rộng', '', '')])],
   'Tiện ích Việt là nhóm chính, thu sau cùng. Thẻ này không có ở bộ tham chiếu nên lệnh không có KeyTip riêng.'),
]


def other_tabs_html(keytips, ref_kt, shortcuts):
    ladders = {l['box']: l for l in json.load(open(D + '/adaptive-ladders.json'))['ladders'] if l['app'] == 'impress'}
    e = html.escape
    out = ['<div class="tbl-wrap"><table class="gt"><thead><tr><th>Thẻ</th><th>Nhóm (thứ tự trên thanh)</th><th>Lệnh</th>'
           '<th>Nhãn ở 1366 · 1485 · 1920</th><th>Mức khi hẹp hơn 1366</th><th>Thu thứ</th></tr></thead><tbody>']
    for label, ktid, box, rtab, groups, note in TABS:
        tkt = keytips['tabs']['impress'].get(ktid, '')
        lad = ladders.get(box)
        order = []
        if lad:
            for gid, _st in lad['steps']:
                if gid not in order:
                    order.append(gid)
        letters = ref_kt.get(rtab, {})
        for i, (gid, cap, items) in enumerate(groups):
            levels = ['L']
            if lad:
                levels += [st for g, st in lad['steps'] if g == gid]
            else:
                levels += ['C']
            rank = (order.index(gid) + 1) if gid in order else '1'
            core = ' (nhóm chính)' if order and gid == order[-1] else ''
            parts = []
            for name, uno, rname in items:
                if rname:
                    assert rname in letters, (label, rname)
                k = letters.get(rname, '') if rname else ''
                sc = ' hoặc '.join(shortcuts.get(uno, [])) if uno else ''
                parts.append(e(name) + (f'<span class="ktk">{e(k)}</span>' if k else '') + (f' ({e(sc)})' if sc else ''))
            lv = ''.join('<span class="st st-%s">%s</span>' % (x, x) for x in levels)
            tabcell = f'<td class="tab" rowspan="{len(groups) + 1}">{e(label)}<span class="ktk">{e(tkt)}</span></td>' if i == 0 else ''
            out.append(f'<tr>{tabcell}<td>{e(cap)}{core}</td><td>{", ".join(parts)}</td>'
                       f'<td>có · có · có</td><td class="lad">{lv}</td><td>{rank}</td></tr>')
        out.append(f'<tr><td colspan="5" style="color:var(--muted);font-size:13px">{e(note)}</td></tr>')
    out.append('</tbody></table></div>')
    return '\n'.join(out)
