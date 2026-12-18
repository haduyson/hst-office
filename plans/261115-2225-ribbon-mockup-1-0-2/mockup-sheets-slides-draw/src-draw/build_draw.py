# Build hinh-mau-draw.html from the approved Writer mock-up: same engine/CSS, Draw data.
import json, re, base64, sys
sys.path.insert(0, '/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad')
from icons import uri
S = '/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/'
SRC = '/home/office/plans/261115-2225-ribbon-mockup-1-0-2/spec-mockup.html'
OUT = '/home/office/plans/261115-2225-ribbon-mockup-1-0-2/mockup-sheets-slides-draw/hinh-mau-draw.html'
html = open(SRC, encoding='utf8').read()

TD = json.load(open(S + 'tooltip-descriptions.json'))
KT = json.load(open(S + 'keytips-office-parity.json'))
KTC = KT['commands']['sdraw']; KTT = KT['tabs']['draw']
# Shortcuts: the reference suite's keys. Draw has no reference app of its own, so the rows of the presentation app
# (same rule as HST Slides) and the drawing rows are used, every status (match, changed, deviation).
SC = [x for x in json.load(open(S + 'shortcuts-office-parity.json'))['rows'] if x['app'] in ('impress', 'draw')]
SC_ALIAS = {'StartPara': 'LeftPara', 'EndPara': 'RightPara'}   # Draw's own UNO name for the same alignment
CM = json.load(open(S + 'cmds.json'))  # widget id / menu -> {cmd, vi, d, k} from Draw notebookbar.ui + vi po

def desc(u):
    for v in CM.values():
        if v['cmd'] == u and v['d']: return v['d']
    b = u.split('?')[0]
    d = (TD['app_descriptions'].get('draw') or {}).get(b) or TD['descriptions'].get(b)
    return d['vi'] if d else ''
def short(u):
    b = u.split('?')[0].replace('.uno:', '')
    b = SC_ALIAS.get(b, b)
    # a row belongs to its first UNO command; the other UNO names count only when that command is not on the toolbar
    own = {v[1].split('?')[0].replace('.uno:', '') for v in C.values() if v[1]}
    keys = [x['office'] for x in SC if x['uno'][0] == b] or [x['office'] for x in SC if b in x['uno'] and x['uno'][0] not in own]
    keys = list(dict.fromkeys(keys))
    if keys == ['Ctrl+Shift+C', 'Ctrl+Shift+V']:
        return 'Ctrl+Shift+C chép định dạng, Ctrl+Shift+V dán định dạng'
    return ' hoặc '.join(keys)

# id: (label, uno command, icon, menu, extra)  -- labels: product strings (Draw .ui hst-ribbon-label / sd.po /
# UI.po / screenshots), shortened like the approved Writer mock-up where the po string is a dialog title ("…").
C = {
 'newdoc': ('Mới', '.uno:AddDirect', 'newdoc', 0), 'open': ('Mở', '.uno:Open', 'open', 1), 'save': ('Lưu', '.uno:Save', 'save', 1),
 'undo': ('Hoàn tác', '.uno:Undo', 'undo', 1), 'redo': ('Làm lại', '.uno:Redo', 'redo', 1), 'print': ('In', '.uno:Print', 'print', 0),
 'search': ('Tìm tính năng', '', '', 0),
 # Trang đầu
 'paste': ('Dán', '.uno:Paste', 'paste', 1), 'cut': ('Cắt', '.uno:Cut', 'cut', 0), 'copy': ('Sao chép', '.uno:Copy', 'copy', 0),
 'pastespecial': ('Dán đặc biệt', '.uno:PasteSpecial', 'pastespecial', 0),
 'paintbrush': ('Sao chép định dạng', '.uno:FormatPaintbrush', 'formatpaintbrush', 0),
 'fontname': ('Phông chữ', '.uno:CharFontName', '', 0), 'fontsize': ('Cỡ chữ', '.uno:FontHeight', '', 0),
 'grow': ('Tăng cỡ chữ', '.uno:Grow', 'grow', 0), 'shrink': ('Giảm cỡ chữ', '.uno:Shrink', 'shrink', 0),
 'changecase': ('Đổi chữ hoa, thường', '.uno:ChangeCaseRotateCase', 'changecaserotatecase', 0),
 'clearfmt': ('Xóa định dạng', '.uno:SetDefault', 'setdefault', 0),
 'bold': ('Đậm', '.uno:Bold', 'bold', 0), 'italic': ('Nghiêng', '.uno:Italic', 'italic', 0), 'underline': ('Gạch dưới', '.uno:Underline', 'underline', 1),
 'strike': ('Gạch ngang', '.uno:Strikeout', 'strikeout', 0), 'shadowtxt': ('Bóng chữ', '.uno:Shadowed', 'shadowed', 0),
 'sub': ('Chỉ số dưới', '.uno:SubScript', 'subscript', 0), 'sup': ('Chỉ số trên', '.uno:SuperScript', 'superscript', 0),
 'spacing': ('Giãn cách ký tự', '.uno:Spacing', 'spacing', 1), 'highlight': ('Màu tô sáng', '.uno:CharBackColor', 'charbackcolor', 1),
 'color': ('Màu chữ', '.uno:Color', 'color', 1),
 'bullet': ('Gạch đầu dòng', '.uno:DefaultBullet', 'defaultbullet', 1), 'numbering': ('Đánh số', '.uno:DefaultNumbering', 'defaultnumbering', 1),
 'indentinc': ('Tăng thụt lề', '.uno:IncrementIndent', 'incrementindent', 0), 'indentdec': ('Giảm thụt lề', '.uno:DecrementIndent', 'decrementindent', 0),
 'linespacing': ('Giãn dòng', '.uno:LineSpacing', 'linespacing', 1),
 'paraup': ('Tăng khoảng cách đoạn', '.uno:ParaspaceIncrease', 'paraspaceincrease', 0),
 'paradown': ('Giảm khoảng cách đoạn', '.uno:ParaspaceDecrease', 'paraspacedecrease', 0),
 'left': ('Căn trái', '.uno:StartPara', 'startpara', 0), 'center': ('Căn giữa', '.uno:CenterPara', 'centerpara', 0),
 'right': ('Căn phải', '.uno:EndPara', 'endpara', 0), 'justify': ('Căn đều', '.uno:JustifyPara', 'justifypara', 0),
 'vtop': ('Căn chữ lên trên', '.uno:CellVertTop', 'cellverttop', 0), 'vcenter': ('Căn chữ giữa theo chiều dọc', '.uno:CellVertCenter', 'cellvertcenter', 0),
 'vbottom': ('Căn chữ xuống dưới', '.uno:CellVertBottom', 'cellvertbottom', 0),
 'textdir': ('Hướng văn bản', '.uno:TextdirectionTopToBottom', 'textdirectiontoptobottom', 1),
 'aligntext': ('Căn chữ', '.uno:CellVertCenter', 'cellvertcenter', 1),
 'shapes': ('Hình dạng', '.uno:BasicShapes', 'basicshapes', 1), 'textbox': ('Hộp văn bản', '.uno:Text', 'text', 0),
 'line': ('Đường', '.uno:Line', 'line', 0), 'connector': ('Đường nối', '.uno:ConnectorToolbox', 'connectortoolbox', 1),
 'caption': ('Khung thoại', '.uno:DrawCaption', 'drawcaption', 0),
 'qstyles': ('Kiểu hình', '.uno:DesignerDialog', 'designerdialog', 0),
 'fill': ('Tô màu', '.uno:FillColor', 'fillcolor', 1), 'outline': ('Viền', '.uno:XLineColor', 'xlinecolor', 1),
 'fillshadow': ('Bóng', '.uno:FillShadow', 'fillshadow', 0),
 'position': ('Sắp xếp', '.uno:ObjectPosition', 'objectposition', 1), 'align': ('Căn chỉnh', '.uno:ObjectAlign', 'objectalign', 1),
 'group': ('Gộp nhóm', '.uno:FormatGroup', 'formatgroup', 0), 'ungroup': ('Hủy nhóm', '.uno:FormatUngroup', 'formatungroup', 0),
 'rotate': ('Xoay', '.uno:ToggleObjectRotateMode', 'toggleobjectrotatemode', 1),
 'find': ('Tìm', 'vnd.sun.star.findbar:FocusToFindbar', 'recsearch', 0), 'replace': ('Thay thế', '.uno:SearchDialog', 'searchdialog', 0),
 'select': ('Chọn', '.uno:SelectAll', 'selectall', 1),
 'pdftext': ('Hộp văn bản', '.uno:Text', 'text', 0), 'pdfimage': ('Ảnh', '.uno:InsertGraphic', 'insertgraphic', 0),
 'redact': ('Che thông tin', '.uno:RedactDoc', 'redactdoc', 0), 'exportpdf': ('Xuất PDF', '.uno:ExportDirectToPDF', 'exportdirecttopdf', 0),
 # Chèn
 'table': ('Bảng', '.uno:InsertTable', 'inserttable', 1), 'image': ('Ảnh', '.uno:InsertGraphic', 'insertgraphic', 0),
 'gallery': ('Bộ sưu tập', '.uno:Gallery', 'gallery', 0), 'chart': ('Biểu đồ', '.uno:InsertObjectChart', 'insertobjectchart', 0),
 'media': ('Âm thanh và video', '.uno:InsertAVMedia', 'insertavmedia', 0), 'link': ('Liên kết', '.uno:HyperlinkDialog', 'hyperlinkdialog', 0),
 'comment': ('Chú thích', '.uno:InsertAnnotation', 'insertannotation', 0),
 'vtext': ('Văn bản dọc', '.uno:VerticalText', 'verticaltext', 0), 'fontwork': ('Chữ nghệ thuật', '.uno:FontworkGalleryFloater', 'fontworkgalleryfloater', 0),
 'object': ('Đối tượng khác', '.uno:InsertObject', 'insertobject', 0),
 'pagefield': ('Số trang', '.uno:InsertPageField', 'insertpagefield', 0), 'pagesfield': ('Đếm trang', '.uno:InsertPagesField', 'insertpagesfield', 0),
 'datefield': ('Ngày', '.uno:InsertDateFieldVar', 'insertdatefieldvar', 0), 'timefield': ('Giờ', '.uno:InsertTimeFieldVar', 'inserttimefieldvar', 0),
 'author': ('Tác giả', '.uno:InsertAuthorField', 'insertauthorfield', 0),
 'math': ('Công thức', '.uno:InsertMath', 'insertobjectstarmath', 0), 'symbol': ('Ký hiệu', '.uno:CharmapControl', 'charmapcontrol', 1),
 # Sắp xếp
 'forward': ('Tiến lên', '.uno:ObjectForwardOne', 'bringtofront', 1), 'backward': ('Lùi xuống', '.uno:ObjectBackOne', 'sendtoback', 1),
 'distribute': ('Phân phối', '.uno:DistributeSelection', 'distributeselection', 1),
 'entergroup': ('Vào nhóm', '.uno:EnterGroup', 'entergroup', 0), 'leavegroup': ('Thoát nhóm', '.uno:LeaveGroup', 'leavegroup', 0),
 'transform': ('Vị trí và kích cỡ', '.uno:TransformDialog', 'transformdialog', 0),
 'flipv': ('Lật dọc', '.uno:FlipVertical', 'flipvertical', 0), 'fliph': ('Lật ngang', '.uno:FlipHorizontal', 'fliphorizontal', 0),
 'transmode': ('Biến đổi', '.uno:AdvancedMode', 'advancedmode', 1),
 'combine': ('Kết hợp hình', '.uno:Combine', 'combine', 0), 'merge': ('Hợp nhất hình', '.uno:Merge', 'merge', 0),
 'subtract': ('Trừ', '.uno:Substract', 'substract', 0), 'intersect': ('Giao nhau', '.uno:Intersect', 'intersect', 0),
 'dismantle': ('Xẻ', '.uno:Dismantle', 'dismantle', 0),
 # Trang
 'newpage': ('Trang mới', '.uno:InsertPage', 'insertpage', 0), 'duppage': ('Nhân đôi trang', '.uno:DuplicatePage', 'duplicatepage', 0),
 'delpage': ('Xóa trang', '.uno:DeletePage', 'deletepage', 0), 'importfile': ('Chèn trang từ tệp', '.uno:ImportFromFile', 'importfromfile', 0),
 'pagesetup': ('Thuộc tính trang', '.uno:PageSetup', 'pagesetup', 0), 'setbg': ('Đặt ảnh nền', '.uno:SelectBackground', 'selectbackground', 0),
 'savebg': ('Lưu ảnh nền', '.uno:SaveBackground', 'savebackground', 0),
 'rotl': ('Xoay trang trái 90°', '.uno:HstRotatePageLeft', 'rotateleft', 0), 'rotr': ('Xoay trang phải 90°', '.uno:HstRotatePageRight', 'rotateright', 0),
 'pageup': ('Lên trang', '.uno:MovePageUp', 'movepageup', 0), 'pagedown': ('Xuống trang', '.uno:MovePageDown', 'movepagedown', 0),
 'rename': ('Đổi tên trang', '.uno:RenamePage', 'renamepage', 0),
 # PDF
 'pdfopts': ('Tùy chọn xuất PDF', '.uno:ExportToPDF', 'exportdirecttopdf', 0), 'exportimg': ('Xuất ảnh', '.uno:ExportTo', 'exportto', 0),
 'signpdf': ('Ký tệp PDF', '.uno:SignPDF', 'signpdf', 0), 'signature': ('Chữ ký số', '.uno:Signature', 'signature', 0),
 'openhstpdf': ('Mở trong HST PDF', 'org.hst.office.vi:OpenInHstPdf', 'openinhstpdf', 0),
 # Xem lại
 'spell': ('Chính tả', '.uno:SpellDialog', 'spelldialog', 0), 'thesaurus': ('Từ đồng nghĩa', '.uno:ThesaurusDialog', 'thesaurusdialog', 0),
 'autospell': ('Kiểm tra chính tả tự động', '.uno:SpellOnline', 'spellonline', 0),
 'a11y': ('Kiểm tra trợ năng', '.uno:SidebarDeck.A11yCheckDeck', 'accessibilitycheck', 0),
 'uilang': ('Ngôn ngữ giao diện', 'org.hst.office.vi:UILanguageVi', 'language', 1),
 'prooflang': ('Ngôn ngữ văn bản', '.uno:SetLanguageAllTextMenu', 'setlanguageselectionmenu', 1),
 'newcomment': ('Chú thích mới', '.uno:InsertAnnotation', 'insertannotation', 0), 'nextc': ('Chú thích kế', '.uno:NextAnnotation', 'nextannotation', 0),
 'prevc': ('Chú thích trước', '.uno:PreviousAnnotation', 'previousannotation', 0), 'delc': ('Xóa chú thích', '.uno:DeleteAnnotation', 'deleteannotation', 0),
 'delallc': ('Xóa mọi chú thích', '.uno:DeleteAllAnnotation', 'deleteallannotation', 0), 'showc': ('Hiện chú thích', '.uno:ShowAnnotations', 'showannotations', 0),
 'redact2': ('Che thông tin', '.uno:RedactDoc', 'redactdoc', 0), 'editdoc': ('Chế độ sửa', '.uno:EditDoc', 'editdoc', 0),
 # Xem
 'normal': ('Thường', '.uno:PageMode', 'pagemode', 0), 'master': ('Trang cái', '.uno:MasterPage', 'masterpage', 0),
 'sidebar': ('Thanh bên', '.uno:Sidebar', 'sidebar', 0), 'ruler': ('Thước', '.uno:ShowRuler', 'showruler', 0),
 'pagepane': ('Ngăn trang', '.uno:LeftPaneDraw', 'pagepane', 0), 'menubar': ('Thanh trình đơn', '.uno:Menubar', 'menubar', 0),
 'tabbar': ('Thanh thẻ dạng xem', '.uno:ToggleTabBarVisibility', 'toggletabbarvisibility', 0), 'dark': ('Giao diện tối', '.uno:ChangeTheme', 'changetheme', 0),
 'snap': ('Bám dính', '.uno:GridUse', 'griduse', 1),
 'zoom': ('Thu phóng và dời', '.uno:ZoomMode', 'zoommode', 0), 'zoomwidth': ('Bề rộng trang', '.uno:ZoomPageWidth', 'zoompagewidth', 0),
 'zoompage': ('Toàn trang', '.uno:ZoomPage', 'zoompage', 0), 'zoomprev': ('Mức thu phóng trước', '.uno:ZoomPrevious', 'zoomprevious', 0),
 'zoomnext': ('Mức thu phóng kế', '.uno:ZoomNext', 'zoomnext', 0),
 'qcolor': ('Màu', '.uno:OutputQualityColor', 'outputqualitycolor', 0), 'qgray': ('Thang xám', '.uno:OutputQualityGrayscale', 'outputqualitygrayscale', 0),
 'newwin': ('Cửa sổ mới', '.uno:NewWindow', 'newwindow', 0),
 # Trợ giúp
 'help': ('Trợ giúp', '.uno:HelpIndex', 'helpindex', 0), 'report': ('Báo lỗi', 'org.hst.office.vi:ReportError', 'reporterror', 0),
 'about': ('Giới thiệu HST Office', '.uno:About', 'helpindex', 0), 'tip': ('Mẹo hằng ngày', '.uno:TipOfTheDay', 'tipoftheday', 0),
 'update': ('Kiểm tra cập nhật', 'org.hst.office.update:Check', 'checkforupdates', 0),
 # Phần mở rộng
 'nd30': ('Văn bản hành chính mới', 'org.hst.office.vi:Nd30Wizard', 'nd30wizard', 0),
 'solutions': ('Giải pháp HASON TECH', 'org.hst.office.vi:ShowSolutions', 'showsolutions', 0),
 'extmgr': ('Phần mở rộng', '.uno:ExtensionManager', 'extensionmanager', 0), 'options': ('Tùy chọn', '.uno:OptionsTreeDialog', 'optionstreedialog', 0),
 'runmacro': ('Chạy macro', '.uno:RunMacro', 'runmacro', 0), 'editmacro': ('Sửa macro', '.uno:MacroDialog', 'macrodialog', 0),
 'managemacro': ('Quản lý macro', '.uno:BasicIDEAppear', 'basicideappear', 0), 'macrosec': ('Bảo mật macro', '.uno:OptionsSecurityDialog', 'optionssecuritydialog', 0),
 'checkbox': ('Hộp chọn', '.uno:CheckBox', 'checkbox', 0), 'pushbutton': ('Nút bấm', '.uno:Pushbutton', 'pushbutton', 0),
 'designmode': ('Chế độ thiết kế', '.uno:SwitchControlDesignMode', 'switchcontroldesignmode', 0),
 'ctlprops': ('Thuộc tính điều khiển', '.uno:ControlProperties', 'controlproperties', 0),
}
EXTRA_D = {'linespacing': 'Đổi khoảng cách giữa các dòng chữ; bấm ▾ để tăng hoặc giảm khoảng cách giữa các đoạn.',
           'position': 'Đưa đối tượng lên trước hoặc ra sau, gộp nhóm, hủy nhóm hoặc xoay; bấm ▾ để chọn.',
           'aligntext': 'Đặt chữ lên trên, vào giữa hoặc xuống dưới trong khung; bấm ▾ để chọn.',
           'search': 'Gõ tên lệnh để chạy ngay; gõ có dấu hay không dấu đều được.', 'newdoc': 'Tạo một bản vẽ trống mới.',
           'qstyles': 'Chọn kiểu có sẵn cho hình đang chọn; mở bảng Kiểu để xem hết.',
           'uilang': 'Chọn ngôn ngữ của giao diện: tiếng Việt, tiếng Anh hoặc theo máy.',
           'prooflang': 'Chọn ngôn ngữ soát chính tả cho chữ đang chọn, đoạn văn hoặc toàn bộ văn bản.',
           'snap': 'Bật lưới, đường gióng và các kiểu bám dính khi kéo hình.',
           'forward': 'Đưa đối tượng lên trên một lớp; bấm ▾ để đưa lên trên cùng.',
           'backward': 'Đưa đối tượng lùi xuống một lớp; bấm ▾ để đưa xuống dưới cùng.',
           'rotate': 'Xoay đối tượng đang chọn bằng chuột; bấm ▾ để lật dọc hoặc lật ngang.',
           'shapes': 'Vẽ đường, mũi tên, hình cơ bản, lưu đồ, khung thoại, ngôi sao, hình 3D…'}
SHORT_K = {'search': 'Alt+Q'}

CMD = {}
for k, (n, u, i, m) in C.items():
    o = {'n': n}
    d = EXTRA_D.get(k) or (desc(u) if u else '')
    o['d'] = d or (n + '.')
    kk = SHORT_K.get(k) or (short(u) if u else '')
    if kk: o['k'] = kk
    if i: o['i'] = i
    if m: o['m'] = 1
    if k in ('undo', 'redo'): o['dis'] = 1
    if k == 'left': o['on'] = 1
    o['u'] = u
    CMD[k] = o

# Tabs. Group ids map to the Draw .ui grids (gd...); 'src' lists the real .ui group for the notes table.
TABS = {
 'home': {'label': 'Trang đầu', 'kt': 'HomeLabel',
  'quick': ['paste', 'cut', 'copy', '|', 'bold', 'italic', 'underline', '|', 'center', '|', 'textbox', 'image', '|', 'replace'],
  'groups': [
   {'id': 'clip', 'name': 'Bảng tạm', 'icon': 'paste', 'gk': 'ZL', 'ladder': ['L', 'S', 'C'],
    'L': [['big', 'paste'], ['grid', ['cut', 'copy', 'paintbrush'], 1]], 'S': [['big', 'paste'], ['grid', ['cut', 'copy', 'paintbrush'], 0]]},
   {'id': 'font', 'name': 'Phông chữ', 'icon': 'color', 'gk': 'ZF', 'launch': 1, 'lk': 'FN', 'ladder': ['L', 'C'],
    'L': [['rows2', [['font', 'size', 'grow', 'shrink', 'changecase', 'clearfmt'], ['bold', 'italic', 'underline', 'strike', 'shadowtxt', '|', 'sub', 'sup', '|', 'spacing', 'highlight', 'color']]]]},
   {'id': 'para', 'name': 'Đoạn văn', 'icon': 'left', 'gk': 'ZP', 'launch': 1, 'lk': 'PG', 'ladder': ['L', 'S', 'C'],
    'L': [['rows2', [['bullet', 'numbering', 'indentdec', 'indentinc', 'linespacing'], ['left', 'center', 'right', 'justify']]], ['col2', ['textdir', 'aligntext'], 1]],
    'S': [['rows2', [['bullet', 'numbering', 'indentdec', 'indentinc', 'linespacing'], ['left', 'center', 'right', 'justify']]], ['col2', ['textdir', 'aligntext'], 0]]},
   {'id': 'shapes', 'name': 'Hình', 'icon': 'shapes', 'ladder': ['L', 'S', 'C'],
    'L': [['big', 'shapes'], ['big', 'textbox'], ['grid', ['line', 'connector', 'caption'], 0]],
    'S': [['big', 'shapes'], ['grid', ['textbox', 'line', 'connector', 'caption'], 0]]},
   {'id': 'qstyles', 'name': 'Kiểu hình', 'icon': 'qstyles', 'gk': 'ZD', 'launch': 1, 'lk': 'O', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['gal', 6], ['grid', ['fill', 'outline', 'fillshadow'], 1]], 'M': [['gal', 4], ['grid', ['fill', 'outline', 'fillshadow'], 1]],
    'S': [['gal', 3], ['grid', ['fill', 'outline', 'fillshadow'], 1]]},
   {'id': 'arrange', 'name': 'Sắp xếp', 'icon': 'position', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'position'], ['big', 'align']],
    'M': [['grid', ['position', 'align'], 1]], 'S': [['grid', ['position', 'align'], 0]]},
   {'id': 'edit', 'name': 'Chỉnh sửa', 'icon': 'find', 'gk': 'ZN', 'ladder': ['L', 'S', 'C'],
    'L': [['grid', ['find', 'replace', 'select'], 1]], 'S': [['grid', ['find', 'replace', 'select'], 0]]},
],
  # Level of every group at 1366 / 1485 / 1920 px: the label rule of the reference presentation app applied to the
  # matching groups (Clipboard, Font, Paragraph, Drawing, Editing). The style gallery is the only group that sizes to the
  # room left. Below 1366 px the steps go on in order.
  'tiers': {1366: {'clip': 'S', 'para': 'S'}, 1485: {'clip': 'S', 'para': 'S'}, 1920: {}},
  'steps': [['qstyles', 'M'], ['qstyles', 'S'], ['qstyles', 'C'], ['clip', 'S'], ['para', 'S'], ['arrange', 'M'], ['arrange', 'S'], ['shapes', 'S'], ['edit', 'S'],
            ['edit', 'C'], ['shapes', 'C'], ['arrange', 'C'], ['clip', 'C'], ['para', 'C'], ['font', 'C']]},
 'insert': {'label': 'Chèn', 'kt': 'InsertLabel',
  'quick': ['table', 'image', 'chart', '|', 'shapes', 'textbox', '|', 'link', 'comment', '|', 'pagefield', 'fontwork', 'symbol', 'media'],
  'groups': [
   {'id': 'tables', 'name': 'Bảng', 'icon': 'table', 'gk': 'ZB', 'ladder': ['L', 'C'], 'L': [['big', 'table']]},
   {'id': 'illus', 'name': 'Minh họa', 'icon': 'image', 'gk': 'ZI', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'image'], ['big', 'shapes'], ['big', 'chart'], ['grid', ['gallery', 'media'], 1]],
    'M': [['big', 'image'], ['big', 'shapes'], ['grid', ['chart', 'gallery', 'media'], 1]], 'S': [['big', 'image'], ['grid', ['shapes', 'chart', 'gallery', 'media'], 0]]},
   {'id': 'links', 'name': 'Liên kết', 'icon': 'link', 'gk': 'ZL', 'ladder': ['L', 'C'], 'L': [['big', 'link']]},
   {'id': 'comments', 'name': 'Chú thích', 'icon': 'comment', 'gk': 'Z2', 'ladder': ['L', 'C'], 'L': [['big', 'comment']]},
   {'id': 'text', 'name': 'Văn bản', 'icon': 'textbox', 'gk': 'ZT', 'ladder': ['L', 'S', 'C'],
    'L': [['big', 'textbox'], ['big', 'fontwork'], ['grid', ['vtext', 'object'], 1]],
    'S': [['big', 'textbox'], ['big', 'fontwork'], ['grid', ['vtext', 'object'], 0]]},
   {'id': 'fields', 'name': 'Trường', 'icon': 'pagefield', 'ladder': ['L', 'S', 'C'],
    'L': [['big', 'pagefield'], ['grid', ['pagesfield', 'datefield', 'timefield', 'author'], 1]],
    'S': [['grid', ['pagefield', 'pagesfield', 'author', 'datefield', 'timefield'], 0]]},
   {'id': 'symbols', 'name': 'Ký hiệu', 'icon': 'math', 'gk': 'ZS', 'ladder': ['L', 'C'],
    'L': [['big', 'math'], ['big', 'symbol']]}],
  # Reference Insert rule: Chart becomes a small labelled button at 1485/1366; Date & Time, Slide Number, Object keep
  # their label only at 1920; Symbols folds into one labelled button at 1366.
  'tiers': {1366: {'illus': 'M', 'text': 'S', 'fields': 'S', 'symbols': 'C'}, 1485: {'illus': 'M', 'text': 'S', 'fields': 'S'}, 1920: {}},
  'steps': [['illus', 'M'], ['text', 'S'], ['fields', 'S'], ['symbols', 'C'], ['illus', 'S'],
            ['fields', 'C'], ['text', 'C'], ['links', 'C'], ['comments', 'C'], ['illus', 'C'], ['tables', 'C']]},
 'arrange': {'label': 'Sắp xếp', 'kt': 'ArrangeLabel',
  'quick': ['forward', 'backward', 'align', 'distribute', '|', 'group', 'ungroup', '|', 'rotate', 'flipv', 'fliph', 'transform', '|', 'combine', 'merge'],
  'groups': [
   {'id': 'order', 'name': 'Sắp xếp', 'icon': 'forward', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'forward'], ['big', 'backward'], ['grid', ['align', 'distribute'], 1]], 'M': [['grid', ['forward', 'backward', 'align', 'distribute'], 1]],
    'S': [['grid', ['forward', 'backward', 'align', 'distribute'], 0]]},
   {'id': 'grouping', 'name': 'Nhóm', 'icon': 'group', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'group'], ['big', 'ungroup'], ['grid', ['entergroup', 'leavegroup'], 1]], 'M': [['grid', ['group', 'ungroup', 'entergroup', 'leavegroup'], 1]],
    'S': [['grid', ['group', 'ungroup', 'entergroup', 'leavegroup'], 0]]},
   {'id': 'rotflip', 'name': 'Xoay và lật', 'icon': 'rotate', 'launch': 1, 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'rotate'], ['grid', ['flipv', 'fliph', 'transmode'], 1], ['big', 'transform']], 'M': [['big', 'rotate'], ['grid', ['flipv', 'fliph', 'transmode', 'transform'], 1]],
    'S': [['big', 'rotate'], ['grid', ['flipv', 'fliph', 'transmode', 'transform'], 0]]},
   {'id': 'combine', 'name': 'Gộp hình', 'icon': 'combine', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'combine'], ['big', 'merge'], ['grid', ['subtract', 'intersect', 'dismantle'], 1]], 'M': [['big', 'combine'], ['grid', ['merge', 'subtract', 'intersect', 'dismantle'], 1]],
    'S': [['big', 'combine'], ['grid', ['merge', 'subtract', 'intersect', 'dismantle'], 0]]}],
  'steps': [['combine', 'M'], ['grouping', 'M'], ['rotflip', 'M'], ['order', 'M'], ['combine', 'S'], ['grouping', 'S'], ['rotflip', 'S'], ['order', 'S'],
            ['combine', 'C'], ['grouping', 'C'], ['rotflip', 'C'], ['order', 'C']]},
 'page': {'label': 'Trang', 'kt': 'LayoutLabel',
  'quick': ['newpage', 'duppage', 'delpage', 'importfile', '|', 'pagesetup', 'setbg', '|', 'rotl', 'rotr', '|', 'pageup', 'pagedown', 'rename'],
  'groups': [
   {'id': 'pages', 'name': 'Trang', 'icon': 'newpage', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'newpage'], ['big', 'duppage'], ['grid', ['delpage', 'importfile'], 1]], 'M': [['big', 'newpage'], ['grid', ['duppage', 'delpage', 'importfile'], 1]],
    'S': [['big', 'newpage'], ['grid', ['duppage', 'delpage', 'importfile'], 0]]},
   {'id': 'setup', 'name': 'Thiết lập trang', 'icon': 'pagesetup', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'pagesetup'], ['grid', ['setbg', 'savebg'], 1]], 'M': [['grid', ['pagesetup', 'setbg', 'savebg'], 1]], 'S': [['grid', ['pagesetup', 'setbg', 'savebg'], 0]]},
   {'id': 'protate', 'name': 'Xoay trang', 'icon': 'rotl', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'rotl'], ['big', 'rotr']], 'M': [['grid', ['rotl', 'rotr'], 1]], 'S': [['grid', ['rotl', 'rotr'], 0]]},
   {'id': 'porder', 'name': 'Thứ tự', 'icon': 'pageup', 'ladder': ['L', 'S', 'C'],
    'L': [['grid', ['pageup', 'pagedown', 'rename'], 1]], 'S': [['grid', ['pageup', 'pagedown', 'rename'], 0]]}],
  'steps': [['setup', 'M'], ['pages', 'M'], ['protate', 'M'], ['setup', 'S'], ['pages', 'S'], ['protate', 'S'], ['porder', 'S'], ['porder', 'C'], ['protate', 'C'], ['setup', 'C'], ['pages', 'C']]},
 'pdf': {'label': 'PDF', 'kt': 'ExportLabel',
  'quick': ['pdftext', 'pdfimage', 'redact', '|', 'exportpdf', 'pdfopts', 'exportimg', '|', 'signpdf', 'signature', '|', 'openhstpdf'],
  'groups': [
   {'id': 'pdfedit', 'name': 'Sửa PDF', 'icon': 'redact', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'pdftext'], ['big', 'pdfimage'], ['big', 'redact']], 'M': [['grid', ['pdftext', 'pdfimage', 'redact'], 1]], 'S': [['grid', ['pdftext', 'pdfimage', 'redact'], 0]]},
   {'id': 'xpdf', 'name': 'PDF', 'icon': 'exportpdf', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'exportpdf'], ['grid', ['pdfopts', 'exportimg'], 1]], 'M': [['grid', ['exportpdf', 'pdfopts', 'exportimg'], 1]], 'S': [['grid', ['exportpdf', 'pdfopts', 'exportimg'], 0]]},
   {'id': 'sign', 'name': 'Ký số', 'icon': 'signature', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'signpdf'], ['big', 'signature']], 'M': [['grid', ['signpdf', 'signature'], 1]], 'S': [['grid', ['signpdf', 'signature'], 0]]},
   {'id': 'hstpdf', 'name': 'HST PDF', 'icon': 'openhstpdf', 'ladder': ['L', 'C'], 'L': [['big', 'openhstpdf']]}],
  'steps': [['xpdf', 'M'], ['sign', 'M'], ['pdfedit', 'M'], ['xpdf', 'S'], ['sign', 'S'], ['pdfedit', 'S'], ['sign', 'C'], ['xpdf', 'C'], ['pdfedit', 'C'], ['hstpdf', 'C']]},
 'review': {'label': 'Xem lại', 'kt': 'ReviewLabel',
  'quick': ['spell', 'thesaurus', '|', 'a11y', '|', 'uilang', 'prooflang', '|', 'newcomment', 'nextc', 'showc', '|', 'redact2'],
  'groups': [
   {'id': 'proof', 'name': 'Soát lỗi', 'icon': 'spell', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'spell'], ['grid', ['thesaurus', 'autospell'], 1]], 'M': [['grid', ['spell', 'thesaurus', 'autospell'], 1]], 'S': [['grid', ['spell', 'thesaurus', 'autospell'], 0]]},
   {'id': 'access', 'name': 'Trợ năng', 'icon': 'a11y', 'ladder': ['L', 'C'], 'L': [['big', 'a11y']]},
   {'id': 'lang', 'name': 'Ngôn ngữ', 'icon': 'uilang', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'uilang'], ['big', 'prooflang']], 'M': [['grid', ['uilang', 'prooflang'], 1]], 'S': [['grid', ['uilang', 'prooflang'], 0]]},
   {'id': 'rcomments', 'name': 'Chú thích', 'icon': 'newcomment', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'newcomment'], ['grid', ['prevc', 'nextc', 'showc', 'delc', 'delallc'], 1]], 'M': [['grid', ['newcomment', 'prevc', 'nextc', 'showc', 'delc', 'delallc'], 1]],
    'S': [['grid', ['newcomment', 'prevc', 'nextc', 'showc', 'delc', 'delallc'], 0]]},
   {'id': 'rredact', 'name': 'Che thông tin', 'icon': 'redact2', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'redact2'], ['big', 'editdoc']], 'M': [['grid', ['redact2', 'editdoc'], 1]], 'S': [['grid', ['redact2', 'editdoc'], 0]]}],
  'steps': [['rcomments', 'M'], ['proof', 'M'], ['lang', 'M'], ['rredact', 'M'], ['rcomments', 'S'], ['proof', 'S'], ['lang', 'S'], ['rredact', 'S'],
            ['rredact', 'C'], ['lang', 'C'], ['access', 'C'], ['rcomments', 'C'], ['proof', 'C']]},
 'view': {'label': 'Xem', 'kt': 'ViewLabel',
  'quick': ['normal', 'master', '|', 'sidebar', 'ruler', 'pagepane', '|', 'snap', '|', 'zoompage', 'zoomwidth', '|', 'qgray', 'newwin'],
  'groups': [
   {'id': 'views', 'name': 'Dạng xem', 'icon': 'normal', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'normal'], ['big', 'master']], 'M': [['grid', ['normal', 'master'], 1]], 'S': [['grid', ['normal', 'master'], 0]]},
   {'id': 'show', 'name': 'Hiện', 'icon': 'ruler', 'ladder': ['L', 'S', 'C'],
    'L': [['grid', ['sidebar', 'ruler', 'pagepane', 'menubar', 'tabbar', 'dark'], 1]], 'S': [['grid', ['sidebar', 'ruler', 'pagepane', 'menubar', 'tabbar', 'dark'], 0]]},
   {'id': 'grid', 'name': 'Lưới và bám dính', 'icon': 'snap', 'ladder': ['L', 'C'], 'L': [['big', 'snap']]},
   {'id': 'zoomg', 'name': 'Phóng to/thu nhỏ', 'icon': 'zoom', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'zoom'], ['big', 'zoompage'], ['grid', ['zoomwidth', 'zoomprev', 'zoomnext'], 1]], 'M': [['big', 'zoom'], ['grid', ['zoompage', 'zoomwidth', 'zoomprev', 'zoomnext'], 1]],
    'S': [['big', 'zoom'], ['grid', ['zoompage', 'zoomwidth', 'zoomprev', 'zoomnext'], 0]]},
   {'id': 'colorg', 'name': 'Màu/Thang xám', 'icon': 'qcolor', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'qcolor'], ['big', 'qgray']], 'M': [['grid', ['qcolor', 'qgray'], 1]], 'S': [['grid', ['qcolor', 'qgray'], 0]]},
   {'id': 'window', 'name': 'Cửa sổ', 'icon': 'newwin', 'ladder': ['L', 'C'], 'L': [['big', 'newwin']]}],
  'steps': [['zoomg', 'M'], ['colorg', 'M'], ['views', 'M'], ['zoomg', 'S'], ['show', 'S'], ['colorg', 'S'], ['views', 'S'],
            ['colorg', 'C'], ['window', 'C'], ['grid', 'C'], ['zoomg', 'C'], ['views', 'C'], ['show', 'C']]},
 'help': {'label': 'Trợ giúp', 'kt': 'HelpLabel',
  'quick': ['help', 'report', 'about', 'tip', 'update'],
  'groups': [
   {'id': 'helpg', 'name': 'Trợ giúp', 'icon': 'help', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'help'], ['big', 'report'], ['grid', ['about', 'tip', 'update'], 1]], 'M': [['grid', ['help', 'report', 'about', 'tip', 'update'], 1]],
    'S': [['grid', ['help', 'report', 'about', 'tip', 'update'], 0]]}],
  'steps': [['helpg', 'M'], ['helpg', 'S'], ['helpg', 'C']]},
 'ext': {'label': 'Phần mở rộng', 'kt': 'ExtensionLabel',
  'quick': ['nd30', 'solutions', '|', 'extmgr', 'options', '|', 'runmacro', 'editmacro', 'macrosec'],
  'groups': [
   {'id': 'xtext', 'name': 'Văn bản', 'icon': 'nd30', 'ladder': ['L', 'C'], 'L': [['big', 'nd30']]},
   {'id': 'xhst', 'name': 'HASON TECH', 'icon': 'solutions', 'ladder': ['L', 'C'], 'L': [['big', 'solutions']]},
   {'id': 'xadd', 'name': 'Phần mở rộng', 'icon': 'extmgr', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'extmgr'], ['big', 'options']], 'M': [['grid', ['extmgr', 'options'], 1]], 'S': [['grid', ['extmgr', 'options'], 0]]},
   {'id': 'xdev', 'name': 'Nhà phát triển', 'icon': 'runmacro', 'ladder': ['L', 'M', 'S', 'C'],
    'L': [['big', 'runmacro'], ['grid', ['editmacro', 'managemacro', 'macrosec'], 1], ['grid', ['checkbox', 'pushbutton', 'designmode', 'ctlprops'], 1]],
    'M': [['grid', ['runmacro', 'editmacro', 'managemacro', 'macrosec', 'checkbox', 'pushbutton', 'designmode', 'ctlprops'], 1]],
    'S': [['grid', ['runmacro', 'editmacro', 'managemacro', 'macrosec', 'checkbox', 'pushbutton', 'designmode', 'ctlprops'], 0]]}],
  'steps': [['xdev', 'M'], ['xadd', 'M'], ['xdev', 'S'], ['xadd', 'S'], ['xdev', 'C'], ['xadd', 'C'], ['xhst', 'C'], ['xtext', 'C']]},
}

# KeyTips: the letter of the matching control of the reference presentation app (office-keytips-reference.json,
# apps.powerpoint.controls[tab]); Draw has no reference app, so the same rule as HST Slides is used for matching groups.
# Commands with no matching control have no KeyTip. Tab letters: keytips-office-parity.json (draw), equal to the reference.
REFK = json.load(open('/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/d/office-keytips-reference.json'))['apps']['powerpoint']
REF_LETTER = {}
for rtab, ctl in REFK['controls'].items():
    for name, letter, _tip in ctl:
        REF_LETTER.setdefault(rtab, {}).setdefault(name, letter)
REF_GROUPS = {t: {g[1] for g in v} for t, v in REFK['groups'].items()}
REF = {
 'home': ('Home', {'paste': 'Paste', 'cut': 'Cut', 'copy': 'Copy', 'paintbrush': 'Format Painter', 'fontname': 'Font', 'fontsize': 'Font Size',
                   'grow': 'Increase Font Size', 'shrink': 'Decrease Font Size', 'changecase': 'Change Case', 'clearfmt': 'Clear Formatting',
                   'bold': 'Bold', 'italic': 'Italic', 'underline': 'Underline', 'strike': 'Strikethrough', 'shadowtxt': 'Shadow',
                   'spacing': 'Character Spacing', 'highlight': 'Text Highlight Color', 'color': 'Font Color', 'bullet': 'Bullets',
                   'numbering': 'Numbering', 'indentdec': 'Decrease Indent', 'indentinc': 'Increase Indent', 'linespacing': 'Line Spacing',
                   'left': 'Align Left', 'center': 'Center', 'right': 'Align Right', 'justify': 'Justify', 'textdir': 'Text Direction',
                   'aligntext': 'Align Text', 'shapes': 'Shapes', 'position': 'Arrange', 'qstyles': 'Quick Styles', 'fill': 'Shape Fill',
                   'outline': 'Shape Outline', 'fillshadow': 'Shape Effects', 'find': 'Find...', 'replace': 'Replace...', 'select': 'Select'}),
 'insert': ('Insert', {'table': 'Table', 'image': 'Pictures', 'shapes': 'Shapes', 'chart': 'Chart...', 'media': 'Video', 'link': 'Link',
                       'comment': 'Comment', 'textbox': 'Text Box', 'fontwork': 'WordArt', 'object': 'Object...', 'pagefield': 'Slide Number',
                       'datefield': 'Date & Time...', 'math': 'Equation', 'symbol': 'Symbol...'}),
 # the Arrange group of the reference picture/shape format tab
 'arrange': ('Picture Format', {'forward': 'Bring Forward', 'backward': 'Send Backward', 'align': 'Align', 'group': 'Group', 'rotate': 'Rotate'}),
 'review': ('Review', {'spell': 'Spelling...', 'thesaurus': 'Thesaurus...', 'a11y': 'Check Accessibility', 'prooflang': 'Language',
                       'newcomment': 'New Comment', 'prevc': 'Previous', 'nextc': 'Next', 'delc': 'Delete', 'showc': 'Show Comments'}),
 'view': ('View', {'normal': 'Normal', 'master': 'Slide Master', 'ruler': 'Ruler', 'zoompage': 'Fit to Window', 'qcolor': 'Color',
                   'qgray': 'Grayscale', 'newwin': 'New Window'}),
 'help': ('Help', {'help': 'Help', 'report': 'Contact Support...'}),
}
LAUNCH_NAME = {'FN': 'Font...', 'PG': 'Paragraph...', 'O': 'Format Object...'}
KTIPS = {}; KT_USED = {}
for tid, t in TABS.items():
    rtab, names = REF.get(tid, ('', {}))
    m = {}
    for cid, name in names.items():
        assert cid in CMD and name in REF_LETTER[rtab], (tid, cid, name)
        m[cid] = REF_LETTER[rtab][name]
    KTIPS[tid] = m
    for g in t['groups']:
        if g.get('gk'): assert g['gk'] in REF_GROUPS[rtab], (tid, g['id'], g['gk'])
        if g.get('lk'): assert REF_LETTER['Home'][LAUNCH_NAME[g['lk']]] == g['lk'], g['lk']
    KT_USED[tid] = {'tab': KTT.get(t['kt'], ''), 'n': len(m)}
TAB_KEYS = {tid: KTT.get(t['kt'], '') for tid, t in TABS.items()}
TAB_KEYS['file'] = KTT.get('FileLabel', '')

# Shape-style gallery: Draw graphic styles (sd STR_POOLSHEET_*), short tile names, full name in aria/tooltip.
TILES = [['Lấp đầy', 'Lấp đầy', '#729fcf', '#3465a4'], ['Xanh dương', 'Lấp đầy Xanh dương', '#2a6099', '#1e4a75'],
         ['Xanh lục', 'Lấp đầy Xanh lục', '#77bc65', '#3f8a2e'], ['Đỏ', 'Lấp đầy Đỏ', '#ff6d6d', '#c9211e'],
         ['Vàng', 'Lấp đầy Vàng', '#ffde59', '#b47804'], ['Viền', 'Viền', '#ffffff', '#3465a4']]

# Icons (Colibre + HST classic, same as the Writer mock-up). Fallbacks for names Colibre cannot resolve.
FALLBACK = {'pagepane': 'leftpaneimpress', 'accessibilitycheck': 'sidebardeck.a11ycheckdeck', 'setlanguageselectionmenu': 'managelanguage', 'checkforupdates': 'updateall', 'language': 'languagemenu',
            'griduse': 'gridvisible', 'redactdoc': 'redactdoc'}
names = set(v['i'] for v in CMD.values() if v.get('i')) | {'recsearch', 'saveas', 'exportdirecttopdf', 'signature', 'closedoc', 'optionstreedialog', 'newdoc', 'open', 'save', 'print'}
ICONS = {'L': {}, 'S': {}, 'LZ': {}}
missing = []
for n in sorted(names):
    for sz in ('L', 'S'):
        u = uri(n, sz) or (uri(FALLBACK[n], sz) if n in FALLBACK else None)
        if u: ICONS[sz][n] = u
        else: missing.append((n, sz))
    ICONS['LZ'][n] = 24
print('missing icons:', missing)

def js(o): return json.dumps(o, ensure_ascii=False, separators=(',', ':'))

# ---------- replace data in the Writer engine ----------
a = html.index('const CMD = {'); b = html.index('/* ---------- Geometry (px)')
data_js = ('const CMD = ' + js({k: {kk: vv for kk, vv in v.items() if kk != 'u'} | ({'u': v['u']} if v['u'] else {}) for k, v in CMD.items()}) + ';\n'
           '/* ---------- Tabs of HST Draw. Column specs as in the Writer mock-up: big / grid / rows2 / rows3 / gal. ---------- */\n'
           'const TABS = ' + js(TABS) + ';\n'
           "const TAB_ROW = [['home','Trang đầu'],['insert','Chèn'],['arrange','Sắp xếp'],['page','Trang'],['pdf','PDF'],['review','Xem lại'],['view','Xem'],['help','Trợ giúp'],['ext','Phần mở rộng']];\n"
           '/* KeyTips: letters of the matching reference controls (office-keytips-reference.json); tab letters from keytips-office-parity.json; empty = no reference control. */\n'
           'const KTIPS = ' + js(KTIPS) + ';\nconst TAB_KEYS = ' + js(TAB_KEYS) + ';\n'
           'const STYLE_TILES = ' + js(TILES) + ';\n\n')
html = html[:a] + data_js + html[b:]
html = re.sub(r'const ICONS = \{.*?\};\n', lambda m: 'const ICONS = ' + js(ICONS) + ';\n', html, count=1, flags=re.S)
open(S + 'stage1.html', 'w', encoding='utf8').write(html)
print('KT', KT_USED)
