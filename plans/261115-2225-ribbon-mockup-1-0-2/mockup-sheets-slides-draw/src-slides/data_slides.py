# Data of the HST Slides ribbon mockup. Labels and descriptions: scripts/patches/ribbon_ux_impress_draw_data.py
# (LABELS, DESCRIPTIONS) and l10n/vi-overrides.jsonl on origin/rc/1.0.2-batch5; 'u' = UNO command used to look up
# KeyTips (keytips-office-parity.json) and shortcuts (shortcuts-office-parity.json). No key is typed by hand.

CMD = {
  'search': dict(n='Tìm tính năng', k='Alt+Q', d='Gõ tên lệnh để chạy ngay; gõ có dấu hay không dấu đều được.'),
  'newdoc': dict(n='Mới', u='NewDoc', d='Tạo một bản trình chiếu trống mới.', i='newdoc'),
  'open': dict(n='Mở', u='Open', d='Mở một tệp có sẵn trên máy hoặc mạng.', i='open', m=1),
  'save': dict(n='Lưu', u='Save', d='Lưu bản trình chiếu đang mở.', i='save', m=1),
  'undo': dict(n='Hoàn tác', u='Undo', d='Bỏ thao tác vừa làm.', i='undo', m=1, dis=1),
  'redo': dict(n='Làm lại', u='Redo', d='Làm lại thao tác vừa hoàn tác.', i='redo', m=1, dis=1),
  'print': dict(n='In', u='Print', d='In các trang chiếu, ghi chú hoặc bản phát tay.', i='print'),
  # Trang đầu
  'paste': dict(n='Dán', u='Paste', d='Chèn nội dung đã sao chép hoặc cắt. Bấm ▾ để chọn Dán đặc biệt.', i='paste', m=1),
  'cut': dict(n='Cắt', u='Cut', d='Xóa vùng chọn và giữ nó để dán ở chỗ khác.', i='cut'),
  'copy': dict(n='Sao chép', u='Copy', d='Giữ một bản sao của vùng chọn để dán ở chỗ khác.', i='copy'),
  'formatpaintbrush': dict(n='Sao chép định dạng', u='FormatPaintbrush', d='Chép định dạng của vùng chọn rồi bấm vào chữ hoặc đối tượng khác để áp dụng.', i='formatpaintbrush'),
  'insertpage': dict(n='Trang chiếu mới', u='InsertPage', d='Thêm trang chiếu sau trang hiện tại; mũi tên mở các bố cục và Nhân đôi trang chiếu.', i='insertpage', m=1),
  'duplicatepage': dict(n='Nhân đôi trang chiếu', sl='Nhân đôi', u='DuplicatePage', d='Thêm một bản sao của trang chiếu đang chọn ngay sau nó.', i='duplicatepage'),
  'deletepage': dict(n='Xóa trang chiếu', sl='Xóa', u='DeletePage', d='Xóa các trang chiếu đang chọn.', i='deletepage'),
  'assignlayout': dict(n='Bố cục', u='AssignLayout', d='Chọn cách đặt tiêu đề và nội dung trên các trang chiếu đang chọn.', i='assignlayout', m=1),
  'fontname': dict(n='Phông chữ', u='CharFontName', d='Chọn phông chữ cho chữ đang chọn.'),
  'fontsize': dict(n='Cỡ chữ', u='FontHeight', d='Đổi cỡ chữ của chữ đang chọn.'),
  'grow': dict(n='Tăng cỡ chữ', u='Grow', d='Làm chữ đã chọn to hơn một bậc.', i='grow'),
  'shrink': dict(n='Giảm cỡ chữ', u='Shrink', d='Làm chữ đã chọn nhỏ hơn một bậc.', i='shrink'),
  'changecase': dict(n='Đổi chữ hoa, thường', u='ChangeCaseRotateCase', d='Xoay vòng giữa chữ thường, chữ hoa và hoa đầu từ.', i='changecaserotatecase', m=1),
  'clearfmt': dict(n='Xóa định dạng', u='SetDefault', d='Bỏ định dạng trực tiếp, đưa chữ về kiểu của khung.', i='resetattributes'),
  'bold': dict(n='Đậm', u='Bold', d='Làm đậm chữ đang chọn.', i='bold'),
  'italic': dict(n='Nghiêng', u='Italic', d='Làm nghiêng chữ đang chọn.', i='italic'),
  'underline': dict(n='Gạch chân', u='Underline', d='Gạch dưới chữ đang chọn; bấm ▾ để chọn kiểu gạch.', i='underline', m=1),
  'strike': dict(n='Gạch ngang', u='Strikeout', d='Kẻ một đường ngang qua chữ.', i='strikeout'),
  'shadow': dict(n='Bóng chữ', u='Shadowed', d='Thêm bóng đổ cho chữ đang chọn.', i='shadowed'),
  'sub': dict(n='Chỉ số dưới', u='SubScript', d='Viết chữ nhỏ ở dưới dòng, như H₂O.', i='subscript'),
  'sup': dict(n='Chỉ số trên', u='SuperScript', d='Viết chữ nhỏ ở trên dòng, như m².', i='superscript'),
  'spacing': dict(n='Giãn cách ký tự', u='Spacing', d='Nới hoặc khép khoảng cách giữa các chữ.', i='spacing', m=1),
  'highlight': dict(n='Màu tô sáng', u='CharBackColor', d='Tô nền màu cho chữ như bút dạ quang.', i='charbackcolor', m=1),
  'color': dict(n='Màu chữ', u='Color', d='Đổi màu chữ đang chọn.', i='color', m=1),
  'bullet': dict(n='Gạch đầu dòng', u='DefaultBullet', d='Bắt đầu danh sách có dấu đầu dòng.', i='defaultbullet', m=1),
  'numbering': dict(n='Đánh số', u='DefaultNumbering', d='Bắt đầu danh sách đánh số.', i='defaultnumbering', m=1),
  'indentdec': dict(n='Giảm cấp danh sách', u='DecrementIndent', d='Đưa dòng đang chọn lên một cấp trong danh sách.', i='decrementindent'),
  'indentinc': dict(n='Tăng cấp danh sách', u='IncrementIndent', d='Đưa dòng đang chọn xuống một cấp trong danh sách.', i='incrementindent'),
  'textdir': dict(n='Hướng chữ', u='TextdirectionTopToBottom', d='Xoay chữ trong khung thành chiều dọc, từ trên xuống.', i='textdirectiontoptobottom', m=1),
  'aligntext': dict(n='Căn chữ', u='CellVertCenter', d='Đặt chữ lên trên, vào giữa hoặc xuống dưới trong khung; bấm ▾ để chọn.', i='cellvertcenter', m=1, kd=1),
  'left': dict(n='Căn trái', u='LeftPara', d='Căn đoạn văn theo lề trái.', i='startpara', on=1),
  'center': dict(n='Căn giữa', u='CenterPara', d='Căn giữa đoạn văn.', i='centerpara'),
  'right': dict(n='Căn phải', u='RightPara', d='Căn đoạn văn theo lề phải.', i='endpara'),
  'justify': dict(n='Căn đều', u='JustifyPara', d='Căn đều cả hai lề.', i='justifypara'),
  'linespacing': dict(n='Giãn dòng', u='LineSpacing', d='Đổi khoảng cách giữa các dòng chữ.', i='linespacing', m=1),
  'vtop': dict(n='Căn chữ lên trên', u='CellVertTop', d='Đặt chữ sát mép trên của khung.', i='cellverttop', on=1),
  'vcenter': dict(n='Căn chữ vào giữa', u='CellVertCenter', d='Đặt chữ ở giữa khung theo chiều dọc.', i='cellvertcenter'),
  'vbottom': dict(n='Căn chữ xuống dưới', u='CellVertBottom', d='Đặt chữ sát mép dưới của khung.', i='cellvertbottom'),
  'shapes': dict(n='Hình dạng', u='BasicShapes', d='Vẽ đường, mũi tên, hình cơ bản, lưu đồ, chú thích…', i='basicshapes.diamond', m=1),
  'arrange': dict(n='Sắp xếp', u='ObjectPosition', d='Đưa đối tượng lên trước hoặc ra sau, căn chỉnh, gộp nhóm hoặc xoay các đối tượng đang chọn; bấm ▾ để chọn.', i='objectposition', m=1, kd=1),
  'align': dict(n='Căn chỉnh', u='ObjectAlign', d='Căn các đối tượng đang chọn theo cạnh hoặc theo giữa.', i='objectalign', m=1),
  'fill': dict(n='Tô màu', u='FillColor', d='Tô màu bên trong hình đang chọn.', i='fillcolor', m=1),
  'outline': dict(n='Viền', u='XLineColor', d='Đổi màu viền của hình đang chọn.', i='xlinecolor', m=1),
  'find': dict(n='Tìm', u='vnd.sun.star.findbar:FocusToFindbar', d='Tìm chữ trong tài liệu.', i='recsearch'),
  'replace': dict(n='Thay thế', u='SearchDialog', d='Tìm chữ và thay bằng chữ khác.', i='searchdialog'),
  'select': dict(n='Chọn', u='SelectAll', d='Chọn tất cả hoặc chọn một đối tượng trên trang chiếu.', i='selectall', m=1),
  # Chèn
  'importslide': dict(n='Chèn từ tệp', u='ImportSlideFromFile', d='Chèn trang chiếu từ một bản trình chiếu khác.', i='insertdoc'),
  'table': dict(n='Bảng', u='InsertTable', d='Chèn một bảng.', i='inserttable', m=1),
  'image': dict(n='Ảnh', u='InsertGraphic', d='Chèn ảnh từ tệp.', i='insertgraphic'),
  'gallery': dict(n='Bộ sưu tập', u='Gallery', d='Mở kho hình và chủ đề có sẵn.', i='gallery'),
  'photoalbum': dict(n='Album ảnh', u='PhotoAlbumDialog', d='Tạo các trang chiếu từ một loạt ảnh, mỗi trang một hoặc nhiều ảnh.', i='photoalbumdialog'),
  'chart': dict(n='Biểu đồ', u='InsertObjectChart', d='Chèn biểu đồ.', i='insertobjectchart'),
  'link': dict(n='Liên kết', u='HyperlinkDialog', d='Liên kết tới trang web, tệp hoặc trang chiếu khác.', i='hyperlinkdialog'),
  'interaction': dict(n='Tương tác', u='AnimationEffects', d='Đặt việc xảy ra khi bấm vào đối tượng: sang trang chiếu khác, mở tệp, phát âm thanh…', i='animationeffects'),
  'comment': dict(n='Chú thích', u='InsertAnnotation', d='Thêm chú thích cho nội dung đang chọn.', i='insertannotation'),
  'textbox': dict(n='Hộp văn bản', u='Text', d='Vẽ một hộp văn bản ở chỗ bất kỳ trên trang; bấm ▾ để chọn hộp chữ dọc.', i='text', m=1),
  'fontwork': dict(n='Chữ nghệ thuật', u='FontworkGalleryFloater', d='Chèn chữ trang trí.', i='fontworkgalleryfloater'),
  'slidenum': dict(n='Số trang chiếu', u='InsertSlideField', d='Chèn số thứ tự của trang chiếu vào chỗ con trỏ.', i='insertslidefield'),
  'datetime': dict(n='Ngày giờ', u='InsertDateAndTime', d='Chèn ngày và giờ vào chỗ con trỏ.', i='insertdatefield'),
  'headerfooter': dict(n='Đầu trang và chân trang', u='HeaderAndFooter', d='Đặt ngày, chân trang và số trang chiếu cho mọi trang chiếu.', i='headerandfooter'),
  'object': dict(n='Đối tượng khác', u='InsertObject', d='Chèn bảng tính, bản vẽ hoặc tệp khác vào trang chiếu.', i='insertobject'),
  'symbol': dict(n='Ký hiệu', u='CharmapControl', d='Chèn ký hiệu đặc biệt như ©, €, ±.', i='charmapcontrol', m=1),
  'math': dict(n='Đối tượng công thức', u='InsertMath', d='Viết công thức toán học.', i='insertmath'),
  'media': dict(n='Âm thanh và video', u='InsertAVMedia', d='Chèn tệp âm thanh hoặc video.', i='insertavmedia'),
}

# Layout gallery tiles: [short name on the tile, full name in the tooltip, placeholder boxes x,y,w,h in a 60x34 slide]
LAYOUT_TILES = [
  ['Tiêu đề', 'Trang chiếu tiêu đề', [[6, 8, 48, 9, 't'], [12, 20, 36, 6, 'b']]],
  ['Nội dung', 'Tiêu đề, Nội dung', [[6, 3, 48, 6, 't'], [6, 11, 48, 20, 'b']]],
  ['Hai nội dung', 'Tiêu đề và 2 nội dung', [[6, 3, 48, 6, 't'], [6, 11, 23, 20, 'b'], [31, 11, 23, 20, 'b']]],
  ['Chỉ tiêu đề', 'Chỉ tiêu đề', [[6, 3, 48, 6, 't']]],
  ['Chữ ở giữa', 'Văn bản ở giữa', [[10, 12, 40, 10, 'b']]],
  ['Trống', 'Trang chiếu trống', []],
]

QAT = ['newdoc', 'open', 'save', 'undo', 'redo', 'print']

# KeyTip of each command = the letter of the matching control in the reference suite's presentation app
# (office-keytips-reference.json, apps.powerpoint.controls[tab]); commands with no matching control have no KeyTip.
REF = {
  'home': {'paste': 'Paste', 'cut': 'Cut', 'copy': 'Copy', 'formatpaintbrush': 'Format Painter', 'insertpage': 'New Slide',
           'assignlayout': 'Layout', 'fontname': 'Font', 'fontsize': 'Font Size', 'grow': 'Increase Font Size',
           'shrink': 'Decrease Font Size', 'clearfmt': 'Clear Formatting', 'bold': 'Bold', 'italic': 'Italic', 'underline': 'Underline',
           'shadow': 'Shadow', 'strike': 'Strikethrough', 'spacing': 'Character Spacing', 'changecase': 'Change Case',
           'highlight': 'Text Highlight Color', 'color': 'Font Color', 'bullet': 'Bullets', 'numbering': 'Numbering',
           'indentdec': 'Decrease Indent', 'indentinc': 'Increase Indent', 'linespacing': 'Line Spacing', 'left': 'Align Left',
           'center': 'Center', 'right': 'Align Right', 'justify': 'Justify', 'textdir': 'Text Direction', 'aligntext': 'Align Text',
           'shapes': 'Shapes', 'arrange': 'Arrange', 'fill': 'Shape Fill', 'outline': 'Shape Outline', 'find': 'Find...',
           'replace': 'Replace...', 'select': 'Select'},
  'insert': {'insertpage': 'New Slide', 'table': 'Table', 'image': 'Pictures', 'photoalbum': 'Photo Album...', 'shapes': 'Shapes',
             'chart': 'Chart...', 'link': 'Link', 'interaction': 'Action', 'comment': 'Comment', 'textbox': 'Text Box',
             'headerfooter': 'Header & Footer...', 'fontwork': 'WordArt', 'datetime': 'Date & Time...', 'slidenum': 'Slide Number',
             'object': 'Object...', 'math': 'Equation', 'symbol': 'Symbol...', 'media': 'Video'},
}
# Group launchers: reference controls Font..., Paragraph..., Format Object...
LAUNCH_REF = {'FontDialog': 'Font...', 'ParagraphDialog': 'Paragraph...', 'FormatArea': 'Format Object...'}

# Groups. Column specs as the Writer mockup: ['big',id], ['grid',[ids],labels], ['rows2'|'rows3',[[...]]], ['gal',n,kind]
# 'gk' = the reference group KeyTip (shown on the button of a folded group).
# 'tiers' = the level of every group at 1366 / 1485 / 1920 px. Which buttons show a label at each width follows the
# measured reference (reports/word-ribbon-audit-powerpoint.md); the layout gallery is the only group that sizes
# to the room left (M/S/C), like the reference theme gallery. Below 1366 px the steps go on in the listed order.
PARA_ROWS = [['bullet', 'numbering', 'indentdec', 'indentinc', 'linespacing'], ['left', 'center', 'right', 'justify']]
TABS = {
  'home': dict(label='Trang đầu', kt='HomeLabel', ref='Home',
    quick=['paste', 'cut', 'copy', '|', 'insertpage', 'assignlayout', '|', 'bold', 'italic', 'underline', '|', 'center', '|', 'replace'],
    groups=[
      dict(id='clip', name='Bảng tạm', icon='paste', gk='ZL', ladder=['L', 'S', 'C'],
           L=[['big', 'paste'], ['grid', ['cut', 'copy', 'formatpaintbrush'], 1]],
           S=[['big', 'paste'], ['grid', ['cut', 'copy', 'formatpaintbrush'], 0]]),
      dict(id='slide', name='Trang chiếu', icon='insertpage', gk='ZS', ladder=['L', 'S', 'C'],
           L=[['big', 'insertpage'], ['grid', ['duplicatepage', 'deletepage'], 1]],
           S=[['big', 'insertpage'], ['grid', ['duplicatepage', 'deletepage'], 0]]),
      dict(id='font', name='Phông chữ', icon='color', gk='ZF', launch='FontDialog', ladder=['L', 'C'], core=1,
           L=[['rows2', [['font', 'size', 'grow', 'shrink', '|', 'changecase', 'clearfmt'],
                         ['bold', 'italic', 'underline', 'strike', 'shadow', '|', 'sub', 'sup', '|', 'spacing', 'highlight', 'color']]]]),
      dict(id='para', name='Đoạn văn', icon='left', gk='ZP', launch='ParagraphDialog', ladder=['L', 'S', 'C'], core=1,
           L=[['rows2', PARA_ROWS], ['col2', ['textdir', 'aligntext'], 1]],
           S=[['rows2', PARA_ROWS], ['col2', ['textdir', 'aligntext'], 0]]),
      dict(id='layouts', name='Bố cục', icon='assignlayout', gk='L', gal='layout', ladder=['L', 'M', 'S', 'C'],
           L=[['gal', 6, 'layout']], M=[['gal', 4, 'layout']], S=[['gal', 3, 'layout']]),
      dict(id='draw', name='Bản vẽ', icon='shapes', gk='ZD', launch='FormatArea', ladder=['L', 'S', 'C'],
           L=[['big', 'shapes'], ['grid', ['arrange', 'fill', 'outline'], 1]],
           S=[['big', 'shapes'], ['grid', ['arrange', 'fill', 'outline'], 0]]),
      dict(id='edit', name='Chỉnh sửa', icon='find', gk='ZN', ladder=['L', 'S', 'C'],
           L=[['grid', ['find', 'replace', 'select'], 1]],
           S=[['grid', ['find', 'replace', 'select'], 0]]),
    ],
    tiers={1366: dict(clip='S', para='S'), 1485: dict(clip='S', para='S'), 1920: {}},
    steps=[['layouts', 'M'], ['layouts', 'S'], ['layouts', 'C'], ['clip', 'S'], ['para', 'S'], ['draw', 'S'], ['slide', 'S'], ['edit', 'S'],
           ['edit', 'C'], ['draw', 'C'], ['slide', 'C'], ['clip', 'C'], ['para', 'C'], ['font', 'C']]),
  'insert': dict(label='Chèn', kt='InsertLabel', ref='Insert',
    quick=['insertpage', 'table', 'photoalbum', 'chart', 'link', 'comment', 'textbox', 'symbol', 'media', 'importslide'],
    groups=[
      dict(id='slides', name='Trang chiếu', icon='insertpage', gk='ZA', ladder=['L', 'M', 'C'], core=1,
           L=[['big', 'insertpage'], ['big', 'importslide']], M=[['big', 'insertpage'], ['grid', ['importslide'], 1]]),
      dict(id='tables', name='Bảng', icon='table', gk='ZB', ladder=['L', 'C'], L=[['big', 'table']]),
      dict(id='images', name='Hình ảnh', icon='image', gk='ZG', ladder=['L', 'M', 'S', 'C'],
           L=[['big', 'image'], ['big', 'gallery'], ['big', 'photoalbum']],
           M=[['big', 'image'], ['grid', ['gallery', 'photoalbum'], 1]], S=[['big', 'image'], ['grid', ['gallery', 'photoalbum'], 0]]),
      dict(id='illus', name='Minh họa', icon='shapes', gk='ZI', ladder=['L', 'M', 'S', 'C'],
           L=[['big', 'shapes'], ['big', 'chart']], M=[['big', 'shapes'], ['grid', ['chart'], 1]], S=[['big', 'shapes'], ['grid', ['chart'], 0]]),
      dict(id='links', name='Liên kết', icon='link', gk='ZL', ladder=['L', 'M', 'S', 'C'],
           L=[['big', 'link'], ['big', 'interaction']], M=[['grid', ['link', 'interaction'], 1]], S=[['grid', ['link', 'interaction'], 0]]),
      dict(id='comments', name='Chú thích', icon='comment', gk='Z2', ladder=['L', 'C'], L=[['big', 'comment']]),
      dict(id='text', name='Văn bản', icon='textbox', gk='ZT', ladder=['L', 'S', 'C'],
           L=[['big', 'textbox'], ['big', 'headerfooter'], ['big', 'fontwork'], ['big', 'datetime'], ['big', 'slidenum'], ['big', 'object']],
           S=[['big', 'textbox'], ['big', 'headerfooter'], ['big', 'fontwork'], ['grid', ['datetime', 'slidenum', 'object'], 0]]),
      dict(id='symbols', name='Ký hiệu', icon='symbol', gk='ZS', ladder=['L', 'C'],
           L=[['big', 'math'], ['big', 'symbol']]),
      dict(id='media', name='Đa phương tiện', icon='media', gk='ZM', ladder=['L', 'C'], L=[['big', 'media']]),
    ],
    tiers={1366: dict(images='M', illus='M', text='S', symbols='C'), 1485: dict(illus='M', text='S'), 1920: {}},
    steps=[['images', 'M'], ['illus', 'M'], ['text', 'S'], ['symbols', 'C'], ['links', 'M'], ['links', 'S'], ['images', 'S'],
           ['illus', 'S'], ['slides', 'M'],
           ['media', 'C'], ['links', 'C'], ['comments', 'C'], ['illus', 'C'], ['images', 'C'],
           ['text', 'C'], ['tables', 'C'], ['slides', 'C']]),
}

# Tab row: [id, label, keytip label id]; tabs with '' id are listed below the window with their groups and levels
TAB_ROW = [['home', 'Trang đầu', 'HomeLabel'], ['insert', 'Chèn', 'InsertLabel'], ['', 'Thiết kế', 'DesignLabel'],
           ['', 'Chuyển tiếp', 'TransitionsLabel'], ['', 'Hiệu ứng', 'AnimationsLabel'], ['', 'Trình chiếu', 'SlideShowLabel'],
           ['', 'Xem lại', 'ReviewLabel'], ['', 'Xem', 'ViewLabel'], ['', 'Trợ giúp', 'HelpLabel'], ['', 'Phần mở rộng', 'ExtensionLabel']]
