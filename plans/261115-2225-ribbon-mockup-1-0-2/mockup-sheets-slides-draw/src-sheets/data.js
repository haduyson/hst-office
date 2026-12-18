/* ---------- Commands. n: Vietnamese label, u: command (UNO or HST add-on), i: icon (default = command name in lower case), m: has a menu (▾).
   Shortcut and description are filled from the product data (shortcuts-office-parity.json, tooltip-descriptions.json) by command. ---------- */
const C = (n, u, o) => Object.assign({n, u}, o || {});
const iconOf = c => c.i || c.u.replace(/\?.*$/, '').replace(/^.*[:.]/, '').toLowerCase();
const CMD_BASE = {
  search: C('Tìm tính năng', '.uno:CommandPopup', {i: 'recsearch', k: 'Alt+Q', d: 'Gõ tên lệnh để chạy ngay; gõ có dấu hay không dấu đều được.'}),
  newdoc: C('Mới', '.uno:NewDoc'), open: C('Mở', '.uno:Open', {m: 1}), save: C('Lưu', '.uno:Save', {m: 1}),
  undo: C('Hoàn tác', '.uno:Undo', {m: 1, dis: 1}), redo: C('Làm lại', '.uno:Redo', {m: 1, dis: 1}), print: C('In', '.uno:Print'),
  paste: C('Dán', '.uno:Paste', {m: 1}), cut: C('Cắt', '.uno:Cut'), copy: C('Sao chép', '.uno:Copy'),
  pastespecial: C('Dán đặc biệt', '.uno:PasteSpecial'),
  formatpaintbrush: C('Sao chép định dạng', '.uno:FormatPaintbrush'),
  fontname: C('Phông chữ', '.uno:CharFontName'), fontsize: C('Cỡ chữ', '.uno:FontHeight'),
  grow: C('Tăng cỡ chữ', '.uno:Grow'), shrink: C('Giảm cỡ chữ', '.uno:Shrink'),
  bold: C('Đậm', '.uno:Bold'), italic: C('Nghiêng', '.uno:Italic'), underline: C('Gạch chân', '.uno:Underline', {m: 1}),
  strike: C('Gạch ngang', '.uno:Strikeout'), sub: C('Chỉ số dưới', '.uno:SubScript'), sup: C('Chỉ số trên', '.uno:SuperScript'),
  shadow: C('Bóng chữ', '.uno:Shadowed'), spacing: C('Giãn cách ký tự', '.uno:Spacing', {m: 1}),
  highlight: C('Màu tô sáng', '.uno:CharBackColor', {m: 1}), color: C('Màu chữ', '.uno:Color', {m: 1}),
  changecase: C('Đổi chữ hoa, thường', '.uno:ChangeCaseRotateCase', {m: 1}),
  setdefault: C('Xóa định dạng', '.uno:SetDefault'),
  bullet: C('Gạch đầu dòng', '.uno:DefaultBullet', {m: 1}), numbering: C('Đánh số', '.uno:DefaultNumbering', {m: 1}),
  indentinc: C('Tăng thụt lề', '.uno:IncrementIndent'), indentdec: C('Giảm thụt lề', '.uno:DecrementIndent'),
  left: C('Căn trái', '.uno:LeftPara', {i: 'startpara', on: 1}), center: C('Căn giữa', '.uno:CenterPara'),
  right: C('Căn phải', '.uno:RightPara', {i: 'endpara'}), justify: C('Căn đều', '.uno:JustifyPara'),
  linespacing: C('Giãn dòng', '.uno:LineSpacing', {m: 1}),
  paraspinc: C('Tăng khoảng cách đoạn', '.uno:ParaspaceIncrease'), paraspdec: C('Giảm khoảng cách đoạn', '.uno:ParaspaceDecrease'),
  vtop: C('Căn lên trên', '.uno:CellVertTop'), vcenter: C('Căn giữa theo chiều dọc', '.uno:CellVertCenter'), vbottom: C('Căn xuống dưới', '.uno:CellVertBottom'),
  textdir: C('Chữ từ trên xuống', '.uno:TextdirectionTopToBottom'),
  find: C('Tìm', 'vnd.sun.star.findbar:FocusToFindbar', {i: 'recsearch'}), replace: C('Thay thế', '.uno:SearchDialog'),
  select: C('Chọn', '.uno:SelectAll', {m: 1}),
  table: C('Bảng', '.uno:InsertTable', {m: 1}), image: C('Ảnh', '.uno:InsertGraphic'), gallery: C('Bộ sưu tập', '.uno:Gallery'),
  shapes: C('Hình dạng', '.uno:BasicShapes', {m: 1}), chart: C('Biểu đồ', '.uno:InsertObjectChart'),
  link: C('Liên kết', '.uno:HyperlinkDialog'), comment: C('Chú thích', '.uno:InsertAnnotation'),
  fontwork: C('Chữ nghệ thuật', '.uno:FontworkGalleryFloater'), sigline: C('Dòng chữ ký', '.uno:InsertSignatureLine'),
  object: C('Đối tượng', '.uno:InsertObject', {m: 1}), vertical: C('Chữ dọc', '.uno:VerticalText'),
  math: C('Công thức toán', '.uno:InsertMath', {i: 'insertobjectstarmath'}), symbol: C('Ký hiệu', '.uno:CharmapControl', {m: 1}),
  media: C('Âm thanh và video', '.uno:InsertAVMedia'),
  fillcolor: C('Tô màu', '.uno:FillColor', {m: 1}), linecolor: C('Viền', '.uno:XLineColor', {m: 1}),
  arrange: C('Sắp xếp', '.uno:ObjectPosition', {m: 1, i: 'bringtofront'}), objalign: C('Căn chỉnh', '.uno:ObjectAlign', {m: 1}),
  forward: C('Tiến lên', '.uno:ObjectForwardOne', {m: 1}), backward: C('Lùi xuống', '.uno:ObjectBackOne', {m: 1}),
  group: C('Gộp nhóm', '.uno:FormatGroup'), ungroup: C('Hủy nhóm', '.uno:FormatUngroup'),
  entergroup: C('Vào nhóm', '.uno:EnterGroup'), leavegroup: C('Thoát nhóm', '.uno:LeaveGroup'),
  rotate: C('Xoay', '.uno:ToggleObjectRotateMode', {m: 1}), transform: C('Vị trí và kích cỡ', '.uno:TransformDialog'),
  /* Review, View, Help, Extensions (shared) */
  spell: C('Chính tả', '.uno:SpellDialog'), thesaurus: C('Từ đồng nghĩa', '.uno:ThesaurusDialog'),
  spellonline: C('Tự kiểm tra chính tả', '.uno:SpellOnline'), language: C('Ngôn ngữ', '.uno:SetLanguageAllTextMenu', {m: 1, i: 'languagemenu'}),
  a11y: C('Kiểm tra trợ năng', '.uno:SidebarDeck.A11yCheckDeck', {i: 'accessibilitycheck'}),
  redact: C('Che thông tin', '.uno:RedactDoc'), editdoc: C('Sửa tài liệu', '.uno:EditDoc'),
  sidebar: C('Thanh bên', '.uno:Sidebar'), ruler: C('Thước', '.uno:ShowRuler', {i: 'ruler'}),
  zoom: C('Thu phóng', '.uno:Zoom', {i: 'zoom'}), zoompage: C('Vừa cửa sổ', '.uno:ZoomPage'), zoomwidth: C('Vừa bề rộng', '.uno:ZoomPageWidth'),
  zoommode: C('Công cụ thu phóng', '.uno:ZoomMode', {i: 'zoommode'}),
  zoomnext: C('Thu phóng tiếp', '.uno:ZoomNext'), zoomprev: C('Thu phóng trước', '.uno:ZoomPrevious'),
  newwindow: C('Cửa sổ mới', '.uno:NewWindow'), changetheme: C('Giao diện', '.uno:ChangeTheme', {m: 1}),
  qcolor: C('Màu', '.uno:OutputQualityColor'), qgray: C('Thang màu xám', '.uno:OutputQualityGrayscale'),
  gridvisible: C('Hiện lưới', '.uno:GridVisible'), griduse: C('Bám lưới', '.uno:GridUse'),
  helplines: C('Hiện đường căn', '.uno:HelplinesVisible'), helplinesuse: C('Bám đường căn', '.uno:HelplinesUse'),
  help: C('Trợ giúp', '.uno:HelpIndex'), report: C('Báo lỗi cho HASON TECH', 'org.hst.office.vi:ReportError', {i: 'reporterror'}),
  update: C('Kiểm tra cập nhật HST Office', 'org.hst.office.update:Check', {i: 'checkforupdates'}),
  tip: C('Mẹo trong ngày', '.uno:TipOfTheDay'), about: C('Giới thiệu HST Office', '.uno:About'),
  nd30: C('Văn bản hành chính', 'org.hst.office.vi:Nd30Wizard', {i: 'nd30wizard'}),
  convert: C('Chuyển TCVN3/VNI sang Unicode', 'org.hst.office.vi:ConvertEncoding', {i: 'convertencoding'}),
  solutions: C('Giải pháp HASON TECH', 'org.hst.office.vi:ShowSolutions', {i: 'showsolutions'}),
  usbtoken: C('Thiết lập USB Token', 'org.hst.office.vi:SetupUsbToken', {i: 'setupusbtoken'}),
  extmgr: C('Quản lý phần mở rộng', '.uno:ExtensionManager'), options: C('Tùy chọn', '.uno:OptionsTreeDialog'),
  runmacro: C('Chạy macro', '.uno:RunMacro'), macrodlg: C('Macro', '.uno:MacroDialog'), basicide: C('Sửa macro Basic', '.uno:BasicIDEAppear'),
  macrosec: C('Bảo mật macro', '.uno:OptionsSecurityDialog'), checkbox: C('Ô đánh dấu', '.uno:CheckBox'), pushbutton: C('Nút bấm', '.uno:Pushbutton'),
  designmode: C('Chế độ thiết kế', '.uno:SwitchControlDesignMode'), ctlprops: C('Thuộc tính điều khiển', '.uno:ControlProperties'),
  newcomment: C('Chú thích mới', '.uno:InsertAnnotation', {i: 'insertannotation'})
};

/* ---------- Group builders. A group lists the layout of each state of its ladder (same column specs as the Writer mock-up):
   ['big',id] large button; ['grid',[ids],label?] small buttons in an even 3-row grid; ['rows2'|'rows3',[[items]]] format rows
   ('font' 128 px, 'size' 46 px, 'numfmt' number-format box, '+id' small button with its label, '|' gap); ['gal',kind,n] gallery. ---------- */
function auto(id, name, icon, bigs, smalls, o){ o = o || {};
  const all = bigs.concat(smalls), g = {id, name, icon, launch: o.launch};
  g.L = bigs.map(b => ['big', b]).concat(smalls.length ? [['grid', smalls, o.bare ? 0 : 1]] : []);
  if (all.length === 1) { g.ladder = ['L', 'C']; return g; }
  const keep = o.keep && bigs.length ? [['big', bigs[0]]] : [], rest = keep.length ? all.slice(1) : all;
  g.M = keep.concat([['grid', rest, 1]]); g.S = keep.concat([['grid', rest, 0]]);
  const sameM = !bigs.length || (keep.length && bigs.length === 1);
  g.ladder = sameM ? (o.bare ? ['L', 'C'] : ['L', 'S', 'C']) : ['L', 'M', 'S', 'C'];
  if (sameM) delete g.M;
  return g; }
/* Default order when a tab has no hand-made order: every group to M right to left, then S, then C (the product's default). */
function defaultSteps(groups){ const s = []; ['M', 'S', 'C'].forEach(st => groups.slice().reverse().forEach(g => { if (g.ladder.includes(st)) s.push([g.id, st]); })); return s; }

/* Galleries: one-line tiles of 96 px (6 / 4 / 3 tiles, then the group folds). */
const GALLERIES = {
  cellstyles: {cmd: 'cellstyles', type: 'cell', tiles: [
    ['Mặc định', 'background:#fff;color:#000'], ['Tốt', 'background:#ccffcc;color:#006600'], ['Trung lập', 'background:#ffffcc;color:#996600'],
    ['Tệ', 'background:#ffcccc;color:#cc0000'], ['Cảnh báo', 'background:#fff;color:#cc0000'], ['Tiêu đề 1', 'background:#fff;color:#000;font-weight:700;font-size:15px']]},
  layouts: {cmd: 'assignlayout', type: 'icon', tiles: [
    ['Trống', 'lay-empty', 'Trang chiếu trống'], ['Tiêu đề', 'lay-head01', 'Tiêu đề và phụ đề'], ['Nội dung', 'lay-head02', 'Tiêu đề, nội dung'],
    ['Hai nội dung', 'lay-head03', 'Tiêu đề và 2 nội dung'], ['Chỉ có tựa', 'lay-textonly', 'Chỉ có tựa'], ['Chữ ở giữa', 'lay-head02a', 'Chữ ở giữa']]},
  themes: {cmd: 'themesel', type: 'theme', tiles: [
    ['LibreOffice', ['#18a303', '#0369a3', '#a33e03', '#8e03a3']], ['Cầu vồng', ['#e81416', '#ffa500', '#70369d', '#487de7']],
    ['Bãi biển', ['#ffbf00', '#0083c9', '#9ec4e4', '#c8a2c8']], ['Hoàng hôn', ['#ff7b00', '#ff4800', '#c42e00', '#690e00']],
    ['Đại dương', ['#05467b', '#0e78b2', '#59abd6', '#91d4e8']], ['Rừng', ['#2e5426', '#4b8c3b', '#8fbe5a', '#c4e27b']]]},
  transitions: {cmd: 'applytransition', type: 'icon', tiles: [
    ['Không', 'tr-none'], ['Mờ dần', 'tr-fade'], ['Đẩy', 'tr-push'], ['Xẻ', 'tr-split'], ['Bánh xe', 'tr-wheel'], ['Hộp', 'tr-box']]},
  animations: {cmd: 'applyanimation', type: 'icon', tiles: [
    ['Xuất hiện', 'res-effect_16'], ['Mờ dần', 'res-effectfade_16'], ['Bay vào', 'res-effectpath_16'], ['Thu phóng', 'res-effectshape_16'], ['Bánh xe', 'res-effect_16'], ['Xẻ', 'res-effectshape_16']]}
};

/* =====================================================================  HST SHEETS  ===================================================================== */
const SHEETS_CMD = {
  newdoc: C('Mới', '.uno:NewDoc', {d: 'Tạo một bảng tính trống mới.'}),
  clearfmt: C('Xóa định dạng', '.uno:ResetAttributes', {i: 'resetattributes'}),
  borders: C('Viền', '.uno:SetBorderStyle', {m: 1}), fillbg: C('Màu tô', '.uno:BackgroundColor', {m: 1}),
  atop: C('Căn trên', '.uno:AlignTop'), amid: C('Căn giữa theo chiều dọc', '.uno:AlignVCenter'), abottom: C('Căn dưới', '.uno:AlignBottom'),
  aleft: C('Căn trái', '.uno:AlignLeft'), acenter: C('Căn giữa', '.uno:AlignHorizontalCenter'), aright: C('Căn phải', '.uno:AlignRight'),
  ablock: C('Căn đều', '.uno:AlignBlock'),
  wrap: C('Ngắt dòng', '.uno:WrapText'), merge: C('Gộp và căn giữa', '.uno:ToggleMergeCells', {m: 1}),
  numfmt: C('Định dạng số', '.uno:NumberFormatType'),
  vnd: C('Định dạng tiền VND', 'org.hst.office.vi:FormatVnd', {i: 'formatvnd'}),
  currency: C('Định dạng tiền tệ', '.uno:NumberFormatCurrency', {m: 1}), percent: C('Phần trăm', '.uno:NumberFormatPercent'),
  thousands: C('Dấu phân cách hàng nghìn', '.uno:NumberFormatThousands'),
  incdec: C('Thêm chữ số thập phân', '.uno:NumberFormatIncDecimals'), decdec: C('Bớt chữ số thập phân', '.uno:NumberFormatDecDecimals'),
  datefmt: C('Định dạng ngày', '.uno:NumberFormatDate', {m: 1}),
  condfmt: C('Định dạng có điều kiện', '.uno:ConditionalFormatMenu', {m: 1}), fmttable: C('Định dạng bảng', '.uno:AutoFormat'),
  cellstyles: C('Kiểu ô', '.uno:StyleApply', {i: 'designerdialog'}),
  cellins: C('Chèn', '.uno:InsertCell', {m: 1}), celldel: C('Xóa', '.uno:DeleteCell', {m: 1}), cellfmt: C('Định dạng', '.uno:FormatCellDialog', {m: 1}),
  autosum: C('Tự tính tổng', '.uno:AutoSum', {m: 1}), fill: C('Điền', '.uno:FillDown', {m: 1}), clear: C('Xóa nội dung', '.uno:ClearContents', {m: 1, i: 'delete'}),
  sortfilter: C('Sắp xếp và lọc', '.uno:DataSort', {m: 1, i: 'datasort'}), findsel: C('Tìm và chọn', '.uno:SearchDialog', {m: 1, i: 'searchdialog'}),
  pivot: C('Bảng tổng hợp', '.uno:DataDataPilotRun'), calctable: C('Bảng', '.uno:InsertCalcTable', {i: 'definedbname'}),
  chartcol: C('Cột', '.uno:InsertObjectChart?ChartType:string=Column', {i: 'insertobjectchart'}),
  chartline: C('Đường', '.uno:InsertObjectChart?ChartType:string=Line', {i: 'insertobjectchart'}),
  chartpie: C('Tròn', '.uno:InsertObjectChart?ChartType:string=Pie', {i: 'insertobjectchart'}),
  sparkline: C('Biểu đồ thu nhỏ', '.uno:InsertSparkline'),
  textbox: C('Hộp văn bản', '.uno:DrawText'), hf: C('Đầu trang và chân trang', '.uno:EditHeaderAndFooter'),
  curdate: C('Ngày', '.uno:InsertCurrentDate'), curtime: C('Giờ', '.uno:InsertCurrentTime'),
  math: C('Công thức toán', '.uno:InsertObjectStarMath'),
  /* Page Layout */
  choosedesign: C('Chủ đề bảng tính', '.uno:ChooseDesign', {i: 'choosedesign'}),
  margins: C('Lề', '.uno:PageFormatDialog', {m: 1, i: 'pagemargin'}), orient: C('Hướng giấy', '.uno:Orientation', {m: 1, i: 'orientation'}),
  pgsize: C('Khổ giấy', '.uno:AttributePageSize', {m: 1}), printarea: C('Vùng in', '.uno:DefinePrintArea', {m: 1}),
  breaks: C('Ngắt trang', '.uno:InsertRowBreak', {m: 1, i: 'insertpagebreak'}), scale: C('Thu phóng khi in', '.uno:PrintScaleMenu', {m: 1, i: 'zoom'}),
  gridlines: C('Đường lưới', '.uno:ToggleSheetGrid'), headings: C('Tiêu đề hàng, cột', '.uno:ViewRowColumnHeaders'),
  selobj: C('Chọn', '.uno:SelectObject'), navigator: C('Ngăn dẫn hướng', '.uno:Navigator'),
  /* Formulas */
  fx: C('Chèn hàm', '.uno:FunctionDialog'), doctien: C('Đọc số thành chữ', '.uno:InsertFunction?FunctionName:string=DOCTIEN', {i: 'numbertowords'}),
  definename: C('Quản lý tên', '.uno:DefineName'), addname: C('Đặt tên', '.uno:AddName'), insertname: C('Dùng trong công thức', '.uno:InsertName'),
  createnames: C('Tạo từ vùng chọn', '.uno:CreateNames'),
  precedents: C('Truy vết ô tiền lệ', '.uno:ShowPrecedents'), dependents: C('Truy vết ô phụ thuộc', '.uno:ShowDependents'),
  cleararrows: C('Bỏ mũi tên', '.uno:ClearArrows'), invalid: C('Đánh dấu dữ liệu sai', '.uno:ShowInvalid'),
  errors: C('Truy vết lỗi', '.uno:ShowErrors'), showformula: C('Hiện công thức', '.uno:ToggleFormula'),
  calculate: C('Tính lại', '.uno:Calculate'), autocalc: C('Tự động tính', '.uno:AutomaticCalculation'),
  /* Data */
  importcsv: C('Nhập CSV (UTF-8)', 'org.hst.office.vi:ImportCsv', {i: 'importcsv'}), datasrc: C('Nguồn khác', '.uno:InsertExternalDataSource', {m: 1}),
  editlinks: C('Liên kết tới tệp ngoài', '.uno:EditLinks'),
  sortasc: C('Sắp xếp tăng dần', '.uno:SortAscending'), sortdesc: C('Sắp xếp giảm dần', '.uno:SortDescending'),
  sort: C('Sắp xếp', '.uno:DataSort'), autofilter: C('Lọc', '.uno:DataFilterAutoFilter'),
  removefilter: C('Xóa lọc', '.uno:DataFilterRemoveFilter'), stdfilter: C('Lọc tùy chỉnh', '.uno:DataFilterStandardFilter'),
  advfilter: C('Lọc nâng cao', '.uno:DataFilterSpecialFilter'), hidefilter: C('Ẩn nút lọc', '.uno:DataFilterHideAutoFilter'),
  text2col: C('Tách văn bản thành cột', '.uno:TextToColumns'), text2num: C('Chuyển thành số', '.uno:HstConvertTextToNumber', {i: 'hstconverttexttonumber'}),
  dupes: C('Xóa trùng lặp', '.uno:HandleDuplicateRecords'), validation: C('Xác thực dữ liệu', '.uno:Validation'),
  consolidate: C('Hợp nhất dữ liệu', '.uno:DataConsolidate'),
  goalseek: C('Tìm mục tiêu', '.uno:GoalSeekDialog'), solver: C('Bộ giải (Solver)', '.uno:SolverDialog'),
  subtotals: C('Tổng phụ', '.uno:DataSubTotals'), dgroup: C('Nhóm', '.uno:Group'), dungroup: C('Bỏ nhóm', '.uno:Ungroup'),
  hidedetail: C('Ẩn chi tiết', '.uno:HideDetail'), showdetail: C('Hiện chi tiết', '.uno:ShowDetail'),
  analysis: C('Phân tích dữ liệu', '.uno:DescriptiveStatisticsDialog', {m: 1}),
  /* Review */
  editnote: C('Sửa chú thích', '.uno:EditAnnotation'), delnote: C('Xóa chú thích', '.uno:DeleteNote'),
  delallnotes: C('Xóa mọi chú thích', '.uno:DeleteAllNotes'), shownotes: C('Hiện mọi chú thích', '.uno:ShowAllNotes'), hidenotes: C('Ẩn mọi chú thích', '.uno:HideAllNotes'),
  track: C('Theo dõi thay đổi', '.uno:TraceChangeMode', {m: 1}), accept: C('Quản lý thay đổi', '.uno:AcceptChanges'),
  compare: C('So sánh', '.uno:CompareDocuments'), mergedocs: C('Hợp nhất', '.uno:MergeDocuments'),
  protect: C('Bảo vệ trang tính', '.uno:Protect'), protectdoc: C('Bảo vệ sổ làm việc', '.uno:ToolProtectionDocument'), share: C('Chia sẻ', '.uno:ShareDocument'),
  /* View */
  normalview: C('Thường', '.uno:NormalViewMode'), pagebreakview: C('Xem ngắt trang', '.uno:PagebreakMode'), preview: C('Xem trước khi in', '.uno:PrintPreview'),
  formulabar: C('Thanh công thức', '.uno:InputLineVisible'), valuehl: C('Tô sáng giá trị', '.uno:ViewValueHighlighting'),
  colrowhl: C('Tô sáng hàng và cột', '.uno:ViewColumnRowHighlighting'), hiddencolrow: C('Đánh dấu hàng, cột ẩn', '.uno:ViewHiddenColRow'),
  zoom100: C('100%', '.uno:Zoom100Percent'), zoomsel: C('Vừa vùng chọn', '.uno:ZoomOptimal'), fullscreen: C('Toàn màn hình', '.uno:FullScreen'),
  freeze: C('Cố định ngăn', '.uno:FreezePanes', {m: 1}), split: C('Tách', '.uno:SplitWindow'), hidesheet: C('Ẩn', '.uno:Hide'), showsheet: C('Hiện', '.uno:Show'),
  /* Extension */
  removediac: C('Bỏ dấu', 'org.hst.office.vi:RemoveDiacritics', {i: 'removediacritics'}), splitname: C('Tách họ tên', 'org.hst.office.vi:SplitName', {i: 'splitname'}),
  sortgiven: C('Sắp xếp theo tên', 'org.hst.office.vi:SortByGivenName', {i: 'sortbygivenname'}),
  fmtdate: C('dd/mm/yyyy', 'org.hst.office.vi:FormatDate', {m: 1, i: 'formatdate'}), fmtpct: C('Định dạng phần trăm', 'org.hst.office.vi:FormatPercent', {i: 'formatpercent'}),
  blankrows: C('Xóa dòng trống', 'org.hst.office.vi:DeleteBlankRows', {i: 'deleteblankrows'}),
  num2words: C('Đọc số thành chữ', 'org.hst.office.vi:NumberToWords', {i: 'numbertowords'}),
  vba: C('Macro VBA', 'org.hst.office.vi:EditVba', {i: 'editvba'}), recorder: C('Ghi macro', '.uno:MacroRecorder'), xmlsource: C('Nguồn XML', '.uno:ManageXMLSource')
};
const SHEETS_TABS = {
  home: {label: 'Trang đầu', quickU: 1,
    quick: ['paste', 'cut', 'copy', '|', 'bold', 'italic', 'underline', '|', 'acenter', '|', 'autosum', 'vnd', '|', 'findsel'],
    groups: [
      {id: 'clip', name: 'Bảng tạm', icon: 'paste', ladder: ['L', 'S', 'C'],
        L: [['big', 'paste'], ['grid', ['cut', 'copy', 'formatpaintbrush'], 1]], S: [['big', 'paste'], ['grid', ['cut', 'copy', 'formatpaintbrush'], 0]]},
      {id: 'font', name: 'Phông chữ', icon: 'color', launch: 1, ladder: ['L', 'C'],
        L: [['rows2', [['font', 'size', 'grow', 'shrink', 'clearfmt'], ['bold', 'italic', 'underline', 'strike', '|', 'sub', 'sup', '|', 'borders', 'fillbg', 'color']]]]},
      {id: 'align', name: 'Căn chỉnh', icon: 'acenter', launch: 1, ladder: ['L', 'S', 'C'],
        L: [['rows2', [['atop', 'amid', 'abottom', '|', 'indentdec', 'indentinc', '|', '+wrap'], ['aleft', 'acenter', 'aright', 'ablock', '|', '+merge']]]],
        S: [['rows3', [['atop', 'amid', 'abottom', 'wrap'], ['aleft', 'acenter', 'aright', 'ablock'], ['indentdec', 'indentinc', 'merge']]]]},
      {id: 'number', name: 'Số', icon: 'percent', launch: 1, ladder: ['L', 'S', 'C'],
        L: [['rows2', [['numfmt'], ['vnd', 'currency', 'percent', 'thousands', '|', 'incdec', 'decdec', '|', 'datefmt']]]],
        S: [['rows3', [['numfmt'], ['vnd', 'currency', 'percent', 'thousands'], ['incdec', 'decdec', 'datefmt']]]]},
      auto('styles', 'Kiểu', 'condfmt', ['condfmt', 'fmttable'], []),
      {id: 'cellstyles', name: 'Kiểu ô', icon: 'cellstyles', ladder: ['L', 'M', 'S', 'C'], gal: 1,
        L: [['gal', 'cellstyles', 6]], M: [['gal', 'cellstyles', 4]], S: [['gal', 'cellstyles', 3]]},
      auto('cells', 'Ô', 'cellins', ['cellins', 'celldel', 'cellfmt'], []),
      {id: 'edit', name: 'Chỉnh sửa', icon: 'findsel', ladder: ['L', 'M', 'S', 'C'],
        L: [['big', 'autosum'], ['grid', ['fill', 'clear'], 1], ['big', 'sortfilter'], ['big', 'findsel']],
        M: [['big', 'autosum'], ['grid', ['fill', 'clear', 'sortfilter', 'findsel'], 1]],
        S: [['big', 'autosum'], ['grid', ['fill', 'clear', 'sortfilter', 'findsel'], 0]]}
    ],
    steps: [['cellstyles', 'M'], ['cellstyles', 'S'], ['clip', 'S'], ['align', 'S'], ['cells', 'M'], ['number', 'S'], ['styles', 'S'], ['cells', 'S'], ['edit', 'S'],
      ['cellstyles', 'C'], ['edit', 'C'], ['cells', 'C'], ['styles', 'C'], ['clip', 'C'], ['number', 'C'], ['align', 'C'], ['font', 'C']]},
  insert: {label: 'Chèn',
    quick: ['pivot', 'calctable', '|', 'image', 'shapes', 'chart', '|', 'link', 'comment', '|', 'textbox', 'hf', '|', 'symbol'],
    groups: [
      auto('tables', 'Bảng', 'pivot', ['pivot', 'calctable'], []),
      auto('illus', 'Minh họa', 'image', ['image', 'shapes'], ['gallery'], {keep: 1}),
      {id: 'charts', name: 'Biểu đồ', icon: 'chart', ladder: ['L', 'M', 'S', 'C'],
        L: [['big', 'chart'], ['grid', ['chartcol', 'chartline', 'chartpie'], 1], ['big', 'sparkline']],
        M: [['big', 'chart'], ['grid', ['chartcol', 'chartline', 'chartpie', 'sparkline'], 1]],
        S: [['big', 'chart'], ['grid', ['chartcol', 'chartline', 'chartpie', 'sparkline'], 0]]},
      auto('links', 'Liên kết', 'link', ['link'], []),
      auto('comments', 'Chú thích', 'comment', ['comment'], []),
      auto('text', 'Văn bản', 'textbox', ['textbox', 'hf'], ['fontwork', 'sigline', 'object', 'vertical', 'curdate', 'curtime'], {keep: 1}),
      auto('symbols', 'Ký hiệu', 'math', ['math', 'symbol'], [])
    ],
    steps: [['illus', 'M'], ['charts', 'M'], ['symbols', 'M'], ['tables', 'M'], ['text', 'M'], ['text', 'S'], ['symbols', 'S'], ['tables', 'S'], ['charts', 'S'], ['illus', 'S'],
      ['symbols', 'C'], ['text', 'C'], ['tables', 'C'], ['illus', 'C'], ['charts', 'C'], ['links', 'C'], ['comments', 'C']]},
  layout: {label: 'Bố trí trang', groups: [
    auto('themes', 'Chủ đề', 'choosedesign', ['choosedesign'], []),
    auto('page', 'Thiết lập trang', 'margins', ['margins', 'orient', 'pgsize', 'printarea', 'breaks', 'hf', 'scale'], [], {launch: 1}),
    auto('sheetopt', 'Tùy chọn trang tính', 'gridlines', ['gridlines', 'headings'], [], {launch: 1}),
    auto('arrange', 'Sắp xếp', 'forward', ['navigator'], ['forward', 'backward', 'objalign', 'group', 'rotate', 'selobj'], {keep: 1})]},
  formulas: {label: 'Công thức', groups: [
    auto('lib', 'Thư viện hàm', 'fx', ['fx', 'autosum', 'doctien'], []),
    auto('names', 'Tên đã xác định', 'definename', ['definename'], ['addname', 'insertname', 'createnames'], {keep: 1}),
    auto('audit', 'Kiểm nghiệm công thức', 'precedents', [], ['precedents', 'dependents', 'cleararrows', 'invalid', 'errors', 'showformula']),
    auto('calc', 'Tính toán', 'calculate', ['calculate', 'autocalc'], [])]},
  data: {label: 'Dữ liệu', groups: [
    auto('getdata', 'Lấy dữ liệu', 'importcsv', ['importcsv', 'datasrc'], ['editlinks'], {keep: 1}),
    {id: 'sortf', name: 'Sắp xếp và lọc', icon: 'sort', launch: 0, ladder: ['L', 'M', 'S', 'C'],
      L: [['grid', ['sortasc', 'sortdesc'], 0], ['big', 'sort'], ['big', 'autofilter'], ['grid', ['removefilter', 'stdfilter'], 1], ['grid', ['advfilter', 'hidefilter'], 1]],
      M: [['grid', ['sortasc', 'sortdesc'], 0], ['big', 'sort'], ['big', 'autofilter'], ['grid', ['removefilter', 'stdfilter', 'advfilter', 'hidefilter'], 0]],
      S: [['grid', ['sortasc', 'sortdesc', 'sort', 'autofilter', 'removefilter', 'stdfilter', 'advfilter', 'hidefilter'], 0]]},
    auto('tools', 'Công cụ dữ liệu', 'text2col', ['consolidate'], ['text2col', 'text2num', 'dupes', 'validation']),
    auto('whatif', 'Phân tích giả định', 'goalseek', ['goalseek', 'solver'], []),
    auto('outline', 'Nhóm và tổng phụ', 'subtotals', ['subtotals'], ['dgroup', 'dungroup', 'hidedetail', 'showdetail'], {keep: 1}),
    auto('analysis', 'Phân tích', 'analysis', ['analysis'], [])]},
  review: {label: 'Xem lại', groups: [
    auto('proof', 'Soát lỗi', 'spell', ['spell', 'thesaurus'], ['spellonline'], {keep: 1}),
    auto('lang', 'Ngôn ngữ', 'language', ['language'], []),
    auto('notes', 'Chú thích', 'newcomment', ['newcomment'], ['editnote', 'delnote', 'delallnotes', 'shownotes', 'hidenotes'], {keep: 1}),
    auto('track', 'Theo dõi thay đổi', 'track', ['track', 'accept'], ['compare', 'mergedocs'], {keep: 1}),
    auto('protect', 'Bảo vệ', 'protect', ['protect', 'protectdoc'], ['share', 'redact'], {keep: 1})]},
  view: {label: 'Xem', groups: [
    auto('views', 'Dạng xem sổ làm việc', 'normalview', ['normalview', 'pagebreakview', 'preview'], []),
    auto('show', 'Hiện', 'gridlines', [], ['sidebar', 'formulabar', 'headings', 'gridlines', 'valuehl', 'colrowhl', 'hiddencolrow', 'changetheme']),
    auto('zoomg', 'Thu phóng', 'zoom', ['zoom', 'zoom100', 'zoomsel'], ['zoompage', 'fullscreen'], {keep: 1}),
    auto('window', 'Cửa sổ', 'freeze', ['freeze'], ['split', 'newwindow', 'hidesheet', 'showsheet'], {keep: 1})]},
  help: {label: 'Trợ giúp', groups: [auto('helpg', 'Trợ giúp', 'help', ['help', 'report', 'update'], ['tip', 'about'], {keep: 1})]},
  ext: {label: 'Phần mở rộng', groups: [
    auto('xtext', 'Văn bản', 'removediac', [], ['removediac', 'splitname', 'sortgiven']),
    auto('xfmt', 'Định dạng Việt Nam', 'vnd', ['vnd'], ['fmtdate', 'fmtpct'], {keep: 1}),
    auto('xdata', 'Dữ liệu', 'importcsv', ['importcsv'], ['blankrows'], {keep: 1}),
    auto('xutil', 'Tiện ích tiếng Việt', 'num2words', ['num2words', 'convert'], []),
    auto('xhst', 'HASON TECH', 'solutions', ['solutions'], ['usbtoken'], {keep: 1}),
    auto('xaddins', 'Phần mở rộng', 'extmgr', ['extmgr'], ['options'], {keep: 1}),
    auto('xdev', 'Nhà phát triển', 'vba', ['vba', 'runmacro'], ['recorder', 'basicide', 'macrosec', 'checkbox', 'pushbutton', 'designmode', 'ctlprops', 'xmlsource'], {keep: 1})]}
};

/* =====================================================================  HST SLIDES  ===================================================================== */
const SLIDES_CMD = {
  newdoc: C('Mới', '.uno:NewDoc', {d: 'Tạo một bản trình chiếu trống mới.'}),
  pastespecial: C('Dán đặc biệt', '.uno:PasteSpecial'),
  newslide: C('Trang chiếu mới', '.uno:InsertPage', {m: 1, i: 'insertpage'}),
  assignlayout: C('Bố trí trang chiếu', '.uno:AssignLayout', {m: 1}),
  reuse: C('Dùng lại trang chiếu', '.uno:ImportSlideFromFile', {i: 'importfromfile'}),
  album: C('Album ảnh', '.uno:PhotoAlbumDialog'), action: C('Hành động', '.uno:AnimationEffects'),
  textbox: C('Hộp văn bản', '.uno:Text', {i: 'text'}), hf: C('Đầu trang và chân trang', '.uno:HeaderAndFooter'),
  datetime: C('Ngày và giờ', '.uno:InsertDateAndTime', {i: 'insertdatefield'}), slidenum: C('Số trang chiếu', '.uno:InsertSlideField', {i: 'insertpagefield'}),
  themesel: C('Chủ đề', '.uno:ThemeSelectorPanel', {i: 'themedialog'}),
  slidesize: C('Kích thước trang chiếu', '.uno:SlideSetup', {m: 1, i: 'pagesetup'}), bgformat: C('Định dạng nền', '.uno:SidebarDeck.PropertyDeck', {i: 'sidebar'}),
  masterbg: C('Nền của trang cái', '.uno:DisplayMasterBackground'), masterobj: C('Đối tượng của trang cái', '.uno:DisplayMasterObjects'),
  prevtrans: C('Xem trước', '.uno:HstPreviewTransition', {i: 'presentationcurrentslide'}),
  applytransition: C('Chuyển tiếp đến trang chiếu này', '.uno:HstApplyTransition', {i: 'slidechangewindow'}),
  transopts: C('Tùy chọn chuyển tiếp', '.uno:SlideChangeWindow', {i: 'slidechangewindow'}),
  transdur: C('Thời lượng', '.uno:HstSetTransitionDuration', {m: 1, i: 'timefield'}), transadv: C('Chuyển trang', '.uno:HstSetTransitionAdvance', {m: 1, i: 'diaauto'}),
  transall: C('Áp dụng cho tất cả', '.uno:HstApplyTransitionToAll', {i: 'diatime'}),
  prevanim: C('Xem trước', '.uno:HstPreviewAnimation', {i: 'presentationcurrentslide'}),
  applyanimation: C('Thêm hiệu ứng', '.uno:HstApplyAnimation', {m: 1, i: 'customanimation'}),
  animpane: C('Ngăn hiệu ứng', '.uno:CustomAnimation'),
  fromstart: C('Từ đầu', '.uno:Presentation'), fromcur: C('Từ trang chiếu hiện tại', '.uno:PresentationCurrentSlide'),
  customshow: C('Trình chiếu tùy chỉnh', '.uno:CustomShowDialog'),
  showsetup: C('Thiết lập trình chiếu', '.uno:PresentationDialog'), rehearse: C('Diễn tập thời gian', '.uno:RehearseTimings'),
  hideslide: C('Ẩn trang chiếu', '.uno:HideSlide'), showslide: C('Hiện trang chiếu', '.uno:ShowSlide'),
  delcomment: C('Xóa chú thích', '.uno:DeleteAnnotation'), delallcomments: C('Xóa mọi chú thích', '.uno:DeleteAllAnnotation'),
  prevcomment: C('Chú thích trước', '.uno:PreviousAnnotation'), nextcomment: C('Chú thích sau', '.uno:NextAnnotation'),
  showcomments: C('Hiện chú thích', '.uno:ShowAnnotations'),
  normal: C('Thường', '.uno:NormalMultiPaneGUI'), outline: C('Dàn ý', '.uno:OutlineMode'), sorter: C('Sắp xếp trang chiếu', '.uno:DiaMode'),
  notes: C('Trang ghi chú', '.uno:NotesMode'),
  slidemaster: C('Trang chiếu cái', '.uno:SlideMasterPage'), notesmaster: C('Ghi chú cái', '.uno:NotesMasterPage'), handout: C('Bản phát tay cái', '.uno:HandoutMode'),
  slidepane: C('Ngăn trang chiếu', '.uno:LeftPaneImpress')
};
const DRAWLIKE_HOME_GROUPS = (lead) => [
  {id: 'clip', name: 'Bảng tạm', icon: 'paste', ladder: ['L', 'S', 'C'],
    L: [['big', 'paste'], ['grid', ['cut', 'copy', 'formatpaintbrush'], 1]], S: [['big', 'paste'], ['grid', ['cut', 'copy', 'formatpaintbrush'], 0]]}].concat(lead || [], [
  {id: 'font', name: 'Phông chữ', icon: 'color', launch: 1, ladder: ['L', 'C'],
    L: [['rows2', [['font', 'size', 'grow', 'shrink', 'changecase', 'setdefault'], ['bold', 'italic', 'underline', 'strike', 'shadow', '|', 'sub', 'sup', '|', 'spacing', 'highlight', 'color']]]]},
  {id: 'para', name: 'Đoạn văn', icon: 'left', launch: 1, ladder: ['L', 'S', 'C'],
    L: [['rows2', [['bullet', 'numbering', '|', 'indentdec', 'indentinc', '|', 'linespacing', 'paraspinc', 'paraspdec'], ['left', 'center', 'right', 'justify', '|', 'vtop', 'vcenter', 'vbottom', '|', 'textdir']]]],
    S: [['rows3', [['bullet', 'numbering', 'indentdec', 'indentinc'], ['left', 'center', 'right', 'justify'], ['linespacing', 'vtop', 'vcenter', 'vbottom']]]]}]);
const SLIDES_TABS = {
  home: {label: 'Trang đầu',
    quick: ['paste', 'cut', 'copy', '|', 'newslide', 'assignlayout', '|', 'bold', 'italic', 'underline', '|', 'center', '|', 'find'],
    groups: (() => { const g = DRAWLIKE_HOME_GROUPS([auto('slides', 'Trang chiếu', 'newslide', ['newslide'], [])]);
      g.push({id: 'layouts', name: 'Bố trí', icon: 'assignlayout', ladder: ['L', 'M', 'S', 'C'], gal: 1,
        L: [['gal', 'layouts', 6]], M: [['gal', 'layouts', 4]], S: [['gal', 'layouts', 3]]});
      g.push(auto('drawing', 'Bản vẽ', 'shapes', ['shapes'], ['arrange', 'objalign', 'fillcolor', 'linecolor'], {keep: 1, launch: 1}));
      g.push(auto('edit', 'Chỉnh sửa', 'find', [], ['find', 'replace', 'select']));
      return g; })(),
    steps: [['layouts', 'M'], ['layouts', 'S'], ['edit', 'S'], ['clip', 'S'], ['drawing', 'S'], ['para', 'S'], ['layouts', 'C'],
      ['edit', 'C'], ['drawing', 'C'], ['slides', 'C'], ['clip', 'C'], ['para', 'C'], ['font', 'C']]},
  insert: {label: 'Chèn',
    quick: ['newslide', '|', 'table', 'image', 'album', '|', 'shapes', 'chart', '|', 'link', 'comment', '|', 'textbox', 'symbol', 'media'],
    groups: [
      auto('slides', 'Trang chiếu', 'newslide', ['newslide', 'reuse'], []),
      auto('tables', 'Bảng', 'table', ['table'], []),
      auto('images', 'Hình ảnh', 'image', ['image', 'album'], ['gallery'], {keep: 1}),
      auto('illus', 'Minh họa', 'shapes', ['shapes', 'chart'], []),
      auto('links', 'Liên kết', 'link', ['link', 'action'], []),
      auto('comments', 'Chú thích', 'comment', ['comment'], []),
      auto('text', 'Văn bản', 'textbox', ['textbox', 'hf'], ['fontwork', 'datetime', 'slidenum', 'vertical', 'object'], {keep: 1}),
      auto('symbols', 'Ký hiệu', 'math', ['math', 'symbol'], []),
      auto('mediag', 'Đa phương tiện', 'media', ['media'], [])
    ],
    steps: [['images', 'M'], ['illus', 'M'], ['symbols', 'M'], ['links', 'M'], ['slides', 'M'], ['text', 'M'], ['text', 'S'], ['symbols', 'S'], ['links', 'S'], ['illus', 'S'],
      ['images', 'S'], ['slides', 'S'], ['symbols', 'C'], ['links', 'C'], ['text', 'C'], ['mediag', 'C'], ['illus', 'C'], ['images', 'C'], ['slides', 'C'], ['comments', 'C'], ['tables', 'C']]},
  design: {label: 'Thiết kế', groups: [
    {id: 'themes', name: 'Chủ đề', icon: 'themesel', ladder: ['L', 'M', 'S', 'C'], gal: 1, L: [['gal', 'themes', 6]], M: [['gal', 'themes', 4]], S: [['gal', 'themes', 3]]},
    auto('custom', 'Tùy chỉnh', 'slidesize', ['slidesize', 'bgformat'], ['masterbg', 'masterobj'], {keep: 1})],
    steps: [['themes', 'M'], ['themes', 'S'], ['custom', 'M'], ['custom', 'S'], ['themes', 'C'], ['custom', 'C']]},
  trans: {label: 'Chuyển tiếp', groups: [
    auto('tprev', 'Xem trước', 'prevtrans', ['prevtrans'], []),
    {id: 'tgal', name: 'Chuyển tiếp đến trang chiếu này', icon: 'applytransition', ladder: ['L', 'M', 'S', 'C'], gal: 1,
      L: [['gal', 'transitions', 6], ['big', 'transopts']], M: [['gal', 'transitions', 4], ['big', 'transopts']], S: [['gal', 'transitions', 3], ['big', 'transopts']]},
    auto('timing', 'Thời gian', 'transdur', [], ['transdur', 'transadv', 'transall'])],
    steps: [['tgal', 'M'], ['tgal', 'S'], ['timing', 'S'], ['tgal', 'C'], ['timing', 'C'], ['tprev', 'C']]},
  anim: {label: 'Hiệu ứng', groups: [
    auto('aprev', 'Xem trước', 'prevanim', ['prevanim'], []),
    {id: 'agal', name: 'Hiệu ứng', icon: 'applyanimation', ladder: ['L', 'M', 'S', 'C'], gal: 1,
      L: [['gal', 'animations', 6]], M: [['gal', 'animations', 4]], S: [['gal', 'animations', 3]]},
    auto('aadv', 'Hiệu ứng nâng cao', 'animpane', ['applyanimation', 'animpane'], [])],
    steps: [['agal', 'M'], ['agal', 'S'], ['aadv', 'M'], ['aadv', 'S'], ['agal', 'C'], ['aadv', 'C'], ['aprev', 'C']]},
  show: {label: 'Trình chiếu', groups: [
    auto('start', 'Bắt đầu trình chiếu', 'fromstart', ['fromstart', 'fromcur', 'customshow'], []),
    auto('setup', 'Thiết lập', 'showsetup', ['showsetup', 'rehearse'], ['hideslide', 'showslide'], {keep: 1})]},
  review: {label: 'Xem lại', groups: [
    auto('proof', 'Soát lỗi', 'spell', ['spell', 'thesaurus'], ['spellonline'], {keep: 1}),
    auto('a11yg', 'Trợ năng', 'a11y', ['a11y'], []),
    auto('lang', 'Ngôn ngữ', 'language', ['language'], []),
    auto('comments', 'Chú thích', 'newcomment', ['newcomment'], ['delcomment', 'delallcomments', 'prevcomment', 'nextcomment', 'showcomments'], {keep: 1}),
    auto('redactg', 'Che thông tin', 'redact', ['redact', 'editdoc'], [])]},
  view: {label: 'Xem', groups: [
    auto('views', 'Dạng xem bản trình bày', 'normal', ['normal', 'outline', 'sorter', 'notes'], []),
    auto('masters', 'Dạng xem trang cái', 'slidemaster', ['slidemaster', 'notesmaster', 'handout'], []),
    auto('show', 'Hiện', 'sidebar', [], ['sidebar', 'ruler', 'slidepane', 'changetheme']),
    auto('grid', 'Lưới', 'gridvisible', [], ['gridvisible', 'griduse', 'helplines', 'helplinesuse']),
    auto('zoomg', 'Thu phóng', 'zoom', ['zoom', 'zoompage'], ['zoomwidth', 'zoomnext', 'zoomprev'], {keep: 1}),
    auto('colorg', 'Màu/Thang màu xám', 'qcolor', [], ['qcolor', 'qgray']),
    auto('window', 'Cửa sổ', 'newwindow', ['newwindow'], [])]},
  help: {label: 'Trợ giúp', groups: [auto('helpg', 'Trợ giúp', 'help', ['help', 'report', 'update'], ['tip', 'about'], {keep: 1})]},
  ext: {label: 'Phần mở rộng', groups: [
    auto('xtext', 'Văn bản', 'nd30', ['nd30', 'convert'], []),
    auto('xhst', 'HASON TECH', 'solutions', ['solutions'], ['usbtoken'], {keep: 1}),
    auto('xaddins', 'Phần mở rộng', 'extmgr', ['extmgr'], ['options'], {keep: 1}),
    auto('xdev', 'Nhà phát triển', 'runmacro', ['runmacro'], ['macrodlg', 'basicide', 'macrosec', 'checkbox', 'pushbutton', 'designmode', 'ctlprops'], {keep: 1})]}
};

/* =====================================================================  HST DRAW  ===================================================================== */
const DRAW_CMD = {
  newdoc: C('Mới', '.uno:NewDoc', {d: 'Tạo một bản vẽ trống mới.'}),
  textbox: C('Hộp văn bản', '.uno:Text', {i: 'text'}), exportpdf: C('Xuất PDF', '.uno:ExportDirectToPDF'),
  pageno: C('Số trang', '.uno:InsertPageField'), pages: C('Tổng số trang', '.uno:InsertPagesField'),
  fdate: C('Ngày', '.uno:InsertDateFieldVar', {i: 'insertdatefield'}), ftime: C('Giờ', '.uno:InsertTimeFieldVar', {i: 'inserttimefield'}),
  fauthor: C('Tác giả', '.uno:InsertAuthorField'),
  fwshape: C('Hình chữ', '.uno:FontworkShapeType', {m: 1}), fwsame: C('Chữ cao bằng nhau', '.uno:FontworkSameLetterHeights'),
  fwalign: C('Căn chữ nghệ thuật', '.uno:FontworkAlignmentFloater', {m: 1}), fwspacing: C('Giãn chữ nghệ thuật', '.uno:FontworkCharacterSpacingFloater', {m: 1}),
  transformm: C('Biến đổi', '.uno:TransformDialog', {m: 1, i: 'transformdialog'}),
  combine: C('Kết hợp hình', '.uno:Combine'), mergeshape: C('Hợp hình', '.uno:Merge'), subtract: C('Trừ hình', '.uno:Substract'),
  intersect: C('Giao hình', '.uno:Intersect'), dismantle: C('Tách hình', '.uno:Dismantle'), distribute: C('Phân phối', '.uno:DistributeSelection', {m: 1}),
  newpage: C('Trang mới', '.uno:InsertPage'), duppage: C('Nhân bản trang', '.uno:DuplicatePage'), delpage: C('Xóa trang', '.uno:DeletePage'),
  pagefromfile: C('Chèn trang từ tệp', '.uno:ImportFromFile'),
  pagesetup: C('Thiết lập trang', '.uno:PageSetup'), setbg: C('Đặt ảnh nền', '.uno:SelectBackground'), savebg: C('Lưu ảnh nền', '.uno:SaveBackground'),
  rotl: C('Xoay trang sang trái', '.uno:HstRotatePageLeft', {i: 'rotateleft'}), rotr: C('Xoay trang sang phải', '.uno:HstRotatePageRight', {i: 'rotateright'}),
  pageup: C('Chuyển trang lên', '.uno:MovePageUp'), pagedown: C('Chuyển trang xuống', '.uno:MovePageDown'), renamepage: C('Đổi tên trang', '.uno:RenamePage'),
  exportpdfopt: C('Xuất PDF có tùy chọn', '.uno:ExportToPDF'), exportto: C('Xuất', '.uno:ExportTo'),
  signpdf: C('Ký PDF', '.uno:SignPDF'), signature: C('Chữ ký số', '.uno:Signature'),
  hstpdf: C('Mở bằng HST PDF', 'org.hst.office.vi:OpenInHstPdf', {i: 'openinhstpdf'}),
  delcomment: SLIDES_CMD.delcomment, delallcomments: SLIDES_CMD.delallcomments, prevcomment: SLIDES_CMD.prevcomment,
  nextcomment: SLIDES_CMD.nextcomment, showcomments: SLIDES_CMD.showcomments,
  pagemode: C('Thường', '.uno:PageMode'), masterpage: C('Trang cái', '.uno:MasterPage'),
  pagepane: C('Ngăn trang', '.uno:LeftPaneDraw'), tabbar: C('Thanh thẻ trang', '.uno:ToggleTabBarVisibility'),
  math: C('Công thức toán', '.uno:InsertMath', {i: 'insertobjectstarmath'})
};
const DRAW_TABS = {
  home: {label: 'Trang đầu',
    quick: ['paste', 'cut', 'copy', '|', 'bold', 'italic', 'underline', '|', 'center', '|', 'textbox', 'image', '|', 'find'],
    groups: (() => { const g = [auto('pdfedit', 'Sửa PDF', 'textbox', ['textbox', 'image'], ['redact', 'exportpdf'])].concat(DRAWLIKE_HOME_GROUPS());
      g.push(auto('drawing', 'Bản vẽ', 'shapes', ['shapes'], ['arrange', 'objalign', 'fillcolor', 'linecolor'], {keep: 1, launch: 1}));
      g.push(auto('edit', 'Chỉnh sửa', 'find', [], ['find', 'replace', 'select']));
      return g; })(),
    steps: [['edit', 'S'], ['drawing', 'M'], ['pdfedit', 'M'], ['clip', 'S'], ['drawing', 'S'], ['para', 'S'], ['pdfedit', 'S'],
      ['edit', 'C'], ['drawing', 'C'], ['pdfedit', 'C'], ['clip', 'C'], ['para', 'C'], ['font', 'C']]},
  insert: {label: 'Chèn',
    quick: ['table', 'image', '|', 'shapes', 'chart', '|', 'link', 'comment', '|', 'textbox', 'pageno', 'fontwork', '|', 'symbol', 'media'],
    groups: [
      auto('tables', 'Bảng', 'table', ['table'], []),
      auto('images', 'Hình ảnh', 'image', ['image', 'gallery'], []),
      auto('illus', 'Minh họa', 'shapes', ['shapes', 'chart'], []),
      auto('links', 'Liên kết', 'link', ['link'], []),
      auto('comments', 'Chú thích', 'comment', ['comment'], []),
      auto('text', 'Văn bản', 'textbox', ['textbox'], ['vertical', 'object'], {keep: 1}),
      auto('fields', 'Trường', 'pageno', [], ['pageno', 'pages', 'fdate', 'ftime', 'fauthor']),
      auto('fw', 'Chữ nghệ thuật', 'fontwork', ['fontwork'], ['fwshape', 'fwsame', 'fwalign', 'fwspacing'], {keep: 1}),
      auto('symbols', 'Ký hiệu', 'math', ['math', 'symbol'], []),
      auto('mediag', 'Đa phương tiện', 'media', ['media'], [])
    ],
    steps: [['images', 'M'], ['illus', 'M'], ['symbols', 'M'], ['fields', 'S'], ['fw', 'S'], ['text', 'S'], ['symbols', 'S'], ['illus', 'S'], ['images', 'S'],
      ['fields', 'C'], ['fw', 'C'], ['symbols', 'C'], ['mediag', 'C'], ['text', 'C'], ['images', 'C'], ['illus', 'C'], ['links', 'C'], ['comments', 'C'], ['tables', 'C']]},
  arrange: {label: 'Sắp xếp', groups: [
    auto('arr', 'Sắp xếp', 'objalign', ['objalign', 'forward', 'backward'], []),
    auto('grp', 'Nhóm', 'group', ['group', 'ungroup'], ['entergroup', 'leavegroup']),
    auto('rot', 'Xoay và lật', 'rotate', ['transform', 'rotate', 'transformm'], [], {launch: 1}),
    auto('comb', 'Gộp hình', 'combine', ['combine'], ['mergeshape', 'subtract', 'intersect', 'dismantle', 'distribute'], {keep: 1})]},
  page: {label: 'Trang', groups: [
    auto('pagesg', 'Trang', 'newpage', ['newpage'], ['duppage', 'delpage', 'pagefromfile'], {keep: 1}),
    auto('setup', 'Thiết lập trang', 'pagesetup', ['pagesetup'], ['setbg', 'savebg'], {keep: 1}),
    auto('rotp', 'Xoay', 'rotl', [], ['rotl', 'rotr']),
    auto('order', 'Thứ tự', 'pageup', [], ['pageup', 'pagedown', 'renamepage'])]},
  pdf: {label: 'PDF', groups: [
    auto('pdfg', 'PDF', 'exportpdf', ['exportpdf', 'exportpdfopt', 'exportto'], []),
    auto('sign', 'Chữ ký số', 'signpdf', ['signpdf', 'signature'], []),
    auto('hstpdfg', 'HST PDF', 'hstpdf', ['hstpdf'], [])]},
  review: SLIDES_TABS.review,
  view: {label: 'Xem', groups: [
    auto('views', 'Dạng xem', 'pagemode', ['pagemode', 'masterpage'], []),
    auto('show', 'Hiện', 'sidebar', [], ['sidebar', 'ruler', 'pagepane', 'tabbar', 'changetheme']),
    auto('grid', 'Lưới và bám', 'gridvisible', [], ['gridvisible', 'griduse', 'helplines', 'helplinesuse']),
    auto('zoomg', 'Thu phóng', 'zoommode', ['zoommode', 'zoompage'], ['zoomwidth', 'zoomnext', 'zoomprev'], {keep: 1}),
    auto('colorg', 'Màu/Thang màu xám', 'qcolor', [], ['qcolor', 'qgray']),
    auto('window', 'Cửa sổ', 'newwindow', ['newwindow'], [])]},
  help: SLIDES_TABS.help,
  ext: SLIDES_TABS.ext
};

const APPS = {
  sheets: {name: 'HST Sheets', short: 'Sheets', letter: 'Sh', color: '#1f8a4c', key: 'calc', doc: 'Không tên 1 - HST Sheets', cmd: SHEETS_CMD, tabs: SHEETS_TABS,
    row: [['home', 'Trang đầu'], ['insert', 'Chèn'], ['layout', 'Bố trí trang'], ['formulas', 'Công thức'], ['data', 'Dữ liệu'], ['review', 'Xem lại'], ['view', 'Xem'], ['help', 'Trợ giúp'], ['ext', 'Phần mở rộng']]},
  slides: {name: 'HST Slides', short: 'Slides', letter: 'Sl', color: '#c4501e', key: 'impress', doc: 'Không tên 1 - HST Slides', cmd: SLIDES_CMD, tabs: SLIDES_TABS,
    row: [['home', 'Trang đầu'], ['insert', 'Chèn'], ['design', 'Thiết kế'], ['trans', 'Chuyển tiếp'], ['anim', 'Hiệu ứng'], ['show', 'Trình chiếu'], ['review', 'Xem lại'], ['view', 'Xem'], ['help', 'Trợ giúp'], ['ext', 'Phần mở rộng']]},
  draw: {name: 'HST Draw', short: 'Draw', letter: 'D', color: '#b8860b', key: 'draw', doc: 'Không tên 1 - HST Draw', cmd: DRAW_CMD, tabs: DRAW_TABS,
    row: [['home', 'Trang đầu'], ['insert', 'Chèn'], ['arrange', 'Sắp xếp'], ['page', 'Trang'], ['pdf', 'PDF'], ['review', 'Xem lại'], ['view', 'Xem'], ['help', 'Trợ giúp'], ['ext', 'Phần mở rộng']]}
};
Object.values(APPS).forEach(a => Object.values(a.tabs).forEach(t => { if (!t.steps) t.steps = defaultSteps(t.groups); }));
if (typeof module !== 'undefined') module.exports = {APPS, CMD_BASE, GALLERIES, iconOf};
