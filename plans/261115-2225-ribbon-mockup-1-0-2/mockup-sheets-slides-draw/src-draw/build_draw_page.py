# Stage 2: page text, Draw window chrome, KeyTips, ladder table. Works on stage1.html from build_draw.py.
import base64, re
S = '/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/'
OUT = '/home/office/plans/261115-2225-ribbon-mockup-1-0-2/mockup-sheets-slides-draw/hinh-mau-draw.html'
h = open(S + 'stage1.html', encoding='utf8').read()

CHANGES_HTML = r'''
  <details class="changes" open>
    <summary>Thay đổi so với bản trước (16/11/2026)</summary>
    <ol>
      <li><b>Nhãn theo bề rộng lấy theo bảng đo bộ trình chiếu.</b> Mỗi nhóm có mức cố định ở 1366, 1485 và 1920 px; chỉ thư viện Kiểu hình co theo chỗ còn lại. <span class="why">Lý do: quyết định 1 (Draw dùng quy tắc của nhóm tương ứng ở bộ trình chiếu). Bản trước để engine tự thu.</span></li>
      <li><b>Bảng tạm:</b> Cắt, Sao chép, Sao chép định dạng có nhãn ở 1920; chỉ biểu tượng ở 1485 và 1366. <span class="why">Lý do: bảng đo nhóm Bảng tạm. Bản trước có nhãn cả ở 1485 và 1366.</span></li>
      <li><b>Phông chữ:</b> chỉ biểu tượng ở mọi bề rộng (giữ nguyên). <span class="why">Lý do: quyết định 1.</span></li>
      <li><b>Đoạn văn:</b> mọi nút chỉ biểu tượng; cột Hướng văn bản ▾ và Căn chữ ▾ có nhãn ở 1920, chỉ biểu tượng ở 1485 và 1366. Ba nút Căn chữ lên trên / giữa / xuống dưới gộp vào menu “Căn chữ ▾”; Tăng / Giảm khoảng cách đoạn vào menu Giãn dòng ▾. <span class="why">Lý do: quyết định 1 và bảng đo nhóm Đoạn văn (Hướng chữ, Căn chữ là nút có ▾; hàng 1 chỉ có danh sách, thụt lề, giãn dòng).</span></li>
      <li><b>Hình (Trang đầu):</b> Hình dạng ▾ và Hộp văn bản là nút lớn có nhãn ở cả ba bề rộng; Đường, Đường nối, Khung thoại là cột biểu tượng như các ô hình trong thư viện Hình dạng. <span class="why">Lý do: bảng đo nhóm Bản vẽ (Hình dạng có nhãn; các hình nhỏ chỉ là biểu tượng). Bản trước nhóm này chỉ biểu tượng ở 1366.</span></li>
      <li><b>Sắp xếp (Trang đầu):</b> còn hai nút lớn có nhãn Sắp xếp ▾ và Căn chỉnh ▾ ở cả ba bề rộng; Gộp nhóm, Hủy nhóm, Xoay vào menu Sắp xếp ▾ (vẫn đủ ở thẻ Sắp xếp, phím Ctrl+G, Ctrl+Shift+G). <span class="why">Lý do: bảng đo (nút Sắp xếp có nhãn ở mọi bề rộng, menu của nó có gộp nhóm và xoay); cần chỗ để 1366 px giữ đủ nhãn mà bảng đo yêu cầu. Bản trước nhóm này ở mức M ở 1366.</span></li>
      <li><b>Kiểu hình:</b> Tô màu, Viền, Bóng giữ nhãn ở mọi mức; chỉ số ô của thư viện thay đổi (6/4/3 ô, rồi nút “Kiểu hình ▾”). <span class="why">Lý do: bảng đo (Tô màu, Viền, Hiệu ứng hình có nhãn ở mọi bề rộng; thư viện kiểu nhanh co theo chỗ).</span></li>
      <li><b>Chỉnh sửa:</b> Tìm, Thay thế, Chọn có nhãn ở cả ba bề rộng. <span class="why">Lý do: bảng đo.</span></li>
      <li><b>Chèn ▸ Minh họa:</b> Biểu đồ thành nút nhỏ có nhãn ở 1485 và 1366; Ảnh, Hình dạng vẫn lớn. <span class="why">Lý do: quyết định 1 (ví dụ Biểu đồ).</span></li>
      <li><b>Chèn ▸ Văn bản và Trường:</b> Văn bản dọc, Đối tượng khác, Số trang, Đếm trang, Ngày, Giờ, Tác giả có nhãn ở 1920, chỉ biểu tượng ở 1485 và 1366; Hộp văn bản, Chữ nghệ thuật luôn có nhãn. <span class="why">Lý do: quyết định 1 (Ngày giờ, Số trang chiếu, Đối tượng chỉ còn biểu tượng ở 1485 và 1366).</span></li>
      <li><b>Chèn ▸ Ký hiệu:</b> Công thức, Ký hiệu lớn ở 1920 và 1485; ở 1366 thành nút “Ký hiệu ▾” có nhãn. <span class="why">Lý do: bảng đo nhóm Ký hiệu.</span></li>
      <li><b>Các thẻ còn lại</b> (Sắp xếp, Trang, PDF, Xem lại, Xem, Trợ giúp, Phần mở rộng) có nhãn ở cả ba bề rộng. <span class="why">Lý do: bảng đo (các thẻ khác của bộ tham chiếu có nhãn ở mọi bề rộng).</span></li>
      <li><b>“Sửa PDF” ở đầu thẻ PDF</b>, không còn ở Trang đầu. <span class="why">Lý do: quyết định 3 (đã duyệt đề xuất của bản trước).</span></li>
      <li><b>KeyTip theo bộ tham chiếu:</b> Trang đầu thêm FG, FK, 1, 2, 3, TC, AO, AI, AL, AC, AR, AJ, AT, SH, G, SS, SE, FD, SL; Chèn thêm SH, SN; thẻ Sắp xếp thêm AA, AG; Xem lại thêm U; Xem thêm L, M, C, O; chữ nhóm khi thu (ZL, ZF, ZP, ZD, ZN; ZB, ZI, ZL, Z2, ZT, ZS) và nút ↘ (FN, PG, O). Lệnh không có ở bộ tham chiếu (Đường, Đường nối, Khung thoại, Gộp hình, các lệnh của thẻ Trang và PDF…) không có KeyTip. <span class="why">Lý do: quyết định 6.</span></li>
      <li><b>Phím tắt theo bộ tham chiếu</b> (dùng phím của bộ trình chiếu): thêm Ctrl+L/E/R/J cho căn lề, Ctrl+Shift+&gt; / &lt; và Ctrl+] / [ cho cỡ chữ, Ctrl+M Trang mới, Ctrl+D Nhân đôi trang, Ctrl+G / Ctrl+Shift+G gộp và hủy nhóm, F1 Trợ giúp, Alt+F8 macro, Ctrl+Shift+C / Ctrl+Shift+V cho Sao chép định dạng. <span class="why">Lý do: quyết định 6. Bản trước chỉ dùng dòng của Draw và bỏ các phím sản phẩm đang gán khác.</span></li>
      <li><b>Không có nút Macro VBA</b> ở thanh công cụ Draw (đã kiểm). <span class="why">Lý do: quyết định 4.</span></li>
      <li><b>Chữ trên trang:</b> không ghi tên sản phẩm tham chiếu, chỉ dùng “thanh công cụ”; bỏ các đường dẫn tệp có chữ đó. <span class="why">Lý do: quyết định 5.</span></li>
      <li><b>Lưới biểu tượng:</b> cột Hướng chữ / Căn chữ của Đoạn văn đứng đúng hai hàng của nhóm (trước lệch 9,5 và 16,5 px); biểu tượng của nút nhỏ có nhãn và nút chỉ biểu tượng cùng vị trí trong nút (trước lệch 1 px). Có bộ kiểm tự động <code>check-icon-grid.py</code> cho mọi thẻ ở 1366/1485/1920: 0 lỗi. <span class="why">Lý do: phản hồi của chủ sở hữu về biểu tượng lệch hàng.</span></li>
    </ol>
  </details>
'''

def rep(old, new, count=1):
    global h
    n = h.count(old)
    if n < 1: raise SystemExit('NOT FOUND: ' + old[:90])
    if count == 1 and n != 1: raise SystemExit('NOT UNIQUE (%d): %s' % (n, old[:90]))
    h = h.replace(old, new) if count != 1 else h.replace(old, new, 1)

def cut(start, end, new):
    """Replace h[start:end) (end marker kept)."""
    global h
    a = h.index(start); b = h.index(end, a)
    h = h[:a] + new + h[b:]

# ---------- head ----------
rep('<title>Ribbon HST Office 1.0.2</title>', '<title>Thanh công cụ HST Draw</title>')

# ---------- CSS additions ----------
CSS = r'''
/* ===== HST Draw additions ===== */
.hw-tile.dr{flex-direction:column;gap:5px;font:11.5px/1.2 var(--hw-font);color:#262626}
.hw-tile.dr .sw{width:58px;height:36px;border-radius:5px;border:2px solid;box-shadow:1px 1px 0 rgba(0,0,0,.08)}
.hw [data-kt]{position:relative}
.hw.show-kt [data-kt]::before{content:attr(data-kt);position:absolute;left:50%;bottom:-3px;transform:translateX(-50%);z-index:30;background:#3b3b3b;color:#fff;font:700 10px/14px var(--hw-font);padding:0 4px;border-radius:2px;box-shadow:0 1px 2px rgba(0,0,0,.3);pointer-events:none;white-space:nowrap}
.hw.show-kt .hw-tab[data-kt]::before,.hw.show-kt .hw-file[data-kt]::before{bottom:-6px}
.hw.show-kt .hw-sb[data-kt]::before,.hw.show-kt .hw-combo[data-kt]::before{left:auto;right:-2px;bottom:-4px;transform:none}
.hw-tip .kt{display:block;color:#555;margin-top:3px;font-size:11.5px}
/* Draw document area: page pane + drawing page */
.dr-pane{width:112px;background:#f0f0f0;border-right:1px solid #d6d6d6;padding:6px 8px;display:flex;flex-direction:column;gap:8px;flex:none;overflow:hidden}
.dr-ph{font-weight:700;font-size:12px;color:#333}
.dr-th{display:flex;gap:6px;align-items:flex-start;font-size:11px;color:#555}
.dr-th span{width:72px;height:100px;background:#fff;border:1px solid #c8c8c8;display:block;overflow:hidden}
.dr-th.on span{outline:2px solid #6aa0d6;outline-offset:1px}
.dr-page{padding:22px 40px 0!important;font-family:var(--hw-font)!important}
.dr-page svg{display:block}
/* page sections */
.prop{padding-left:22px;margin:0}
.prop li{margin:0 0 12px;padding-left:4px}
.prop .why{display:block;color:var(--muted);font-size:14px;margin-top:2px}
.lad-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--surface);box-shadow:var(--shadow)}
table.lad{border-collapse:collapse;width:100%;font-size:13.5px;min-width:720px}
table.lad th,table.lad td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
table.lad thead th{background:var(--surface-2);font-weight:600;position:sticky;top:0}
table.lad td.t{font-weight:700;white-space:nowrap}
table.lad tr.tab-first td{border-top:2px solid var(--line)}
table.lad td.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.ok{color:var(--st-l);font-weight:700}.bad{color:#c62828;font-weight:700}
.hw .hw-launch[data-kt]{position:absolute}
/* Icon grid: a labelled small button puts its icon at the same x as an icon-only one (1 px border + 3 px), so icons
   in a column line up whatever the label or ▾; a col2 column shares the two rows of the rows2 block beside it. */
.hw-sb:not(.icon) .m{padding:0 4px 0 3px}
.hw-col2{flex:none}
.hw.show-kt .hw-launch[data-kt]::before{bottom:-12px}
/* "Thay đổi so với bản trước": small review box under the page header */
.changes{border:1px solid var(--line);border-left:4px solid var(--accent);background:var(--surface);border-radius:10px;padding:8px 14px 10px;margin:4px 0 16px;font-size:13.5px;line-height:1.5;box-shadow:var(--shadow)}
.changes summary{cursor:pointer;font-weight:700;font-size:15px;color:var(--accent-ink);padding:2px 0}
.changes summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:4px}
.changes ol{margin:6px 0 0;padding-left:22px;max-height:340px;overflow:auto}
.changes li{margin:0 0 5px}
.changes .why{color:var(--muted)}
'''
# put CSS before the last </style> of the document head
i = h.index('</style>', h.index('Simulated HST Writer window'))
h = h[:i] + CSS + h[i:]
i = h.index('</header>') + len('</header>')
h = h[:i] + CHANGES_HTML + h[i:]

# ---------- header + controls ----------
cut('<h1>Ribbon HST Office 1.0.2</h1>', '</div>\n    <button class="btn theme-btn"',
    '<h1>Thanh công cụ HST Draw</h1>\n      <p class="lead">Hình mẫu tương tác thanh công cụ của HST Draw, theo đúng lưới, banner, kích thước và chữ của hình mẫu HST Writer đã duyệt: thân 106 px, mức L/M/S/C, mỗi lần chỉ một nhóm đổi mức, banner luôn hiện (260 px tới 1440, 360 px ở 1920). Bản này áp quy tắc mới của chủ sở hữu: ở 1366, 1485 và 1920 px, nút nào có nhãn và nút nào chỉ có biểu tượng theo bảng đo bộ trình chiếu tham chiếu cho các nhóm tương ứng (Draw không có bộ tham chiếu riêng); KeyTip và phím tắt cũng theo bộ tham chiếu. Thẻ, nhóm và lệnh lấy từ thanh công cụ thật của HST Draw (bản 1.0.2); chỗ sắp xếp lại ghi rõ lý do ở phần “Đề xuất sắp xếp lại”.</p>\n    ')
rep('<label class="chk"><input type="checkbox" id="badgeChk" checked> Vạch màu bậc trên mỗi nhóm</label>',
    '<label class="chk"><input type="checkbox" id="badgeChk" checked> Vạch màu mức trên mỗi nhóm</label>\n      <label class="chk"><input type="checkbox" id="ktChk"> Hiện KeyTip (như khi bấm Alt)</label>')
cut('<p class="hint">Thử: kéo thanh bề ngang;', '</p>',
    '<p class="hint">Thử: kéo thanh bề ngang; bấm từng thẻ (Trang đầu, Chèn, Sắp xếp, Trang, PDF, Xem lại, Xem, Trợ giúp, Phần mở rộng); bấm <kbd>Ctrl+F1</kbd> (hoặc nút ˄ ở góc dưới thanh công cụ, hoặc bấm đúp vào thẻ) để thu gọn; khi đang thu gọn, bấm một thẻ để thanh công cụ nổi lên bên trái banner, <kbd>Esc</kbd> để đóng; bấm <b>Tệp tin</b>; rê chuột lên một nút để xem mô tả, phím tắt và KeyTip; bấm nút của nhóm đã thu để mở nhóm. Trên điện thoại, vuốt ngang trong khung để xem hết cửa sổ.')

# ---------- legend texts ----------
rep('<p>Biểu tượng lớn (24 px như phần mềm), nhãn tối đa 2 dòng, ngắt ở dấu cách gần giữa nhất, ▾ ở cuối dòng 2. Nút nhỏ của nhóm vẫn có chữ.</p>',
    '<p>Biểu tượng lớn (24 px như phần mềm), nhãn tối đa 2 dòng, ngắt ở dấu cách gần giữa nhất, ▾ ở cuối dòng 2. Nút nhỏ của nhóm vẫn có chữ. Thư viện Kiểu hình hiện 6 ô 96 px.</p>')
rep('<p>Biểu tượng 16 px và nhãn bên phải, xếp lưới đều 3 hàng × 24 px (cách nhau 2 px). Ô chọn phông và cỡ chữ vẫn 2 hàng.</p>',
    '<p>Biểu tượng 16 px và nhãn bên phải, xếp lưới đều 3 hàng × 24 px (cách nhau 2 px). Ô chọn phông 128 px và cỡ chữ 46 px vẫn 2 hàng. Thư viện còn 4 ô.</p>')
rep('<p>Chỉ còn biểu tượng, vẫn lưới đều 3 hàng. Đây là bậc gần cuối: chữ chỉ mất khi thật hết chỗ, không có cột so le.</p>',
    '<p>Chỉ còn biểu tượng, vẫn lưới đều 3 hàng, không có cột so le. Nhóm nào mất chữ ở bề rộng nào theo bảng đo. Thư viện Kiểu hình còn 3 ô và vẫn giữ chữ của Tô màu, Viền, Bóng.</p>')
cut('<p class="hint">Vạch màu ở mép trên mỗi nhóm', '</p>',
    '<p class="hint">Vạch màu ở mép trên mỗi nhóm cho biết mức hiện tại: xanh lá L, xanh dương M, cam S, tím C. Ở 1366, 1485 và 1920 px mức của từng nhóm cố định theo quy tắc nhãn của bảng đo (bảng “Mọi thẻ” bên dưới); thư viện Kiểu hình là nhóm duy nhất co theo chỗ còn lại. Cửa sổ nằm giữa hai mốc dùng mức của mốc hẹp hơn; dưới 1366 px các nhóm mới tiếp tục thu theo thứ tự cố định, Phông chữ thu sau cùng. Banner không bao giờ bị ẩn hay đổi kiểu: nó chỉ hẹp lại từ 360 px (1920) về 260 px (từ 1440 trở xuống).')

# ---------- replace "Điểm mới" with Draw proposals + ladder table + KeyTip notes ----------
PROPOSALS = r'''<h2>Đề xuất sắp xếp lại cho Draw</h2>
  <p class="hint" style="margin-top:0">So với thanh công cụ HST Draw hiện tại (ảnh chụp <code>home-fit-draw-*.png</code>, <code>draw-1920-Sắp_xếp.png</code>). Lệnh vẫn là lệnh có trong sản phẩm; chỉ đổi chỗ, tên nhóm và cách co giãn.</p>
  <ol class="prop">
    <li><b>Trang đầu: nhóm “Bản vẽ” tách thành ba nhóm Hình, Kiểu hình, Sắp xếp.</b> Hiện nay Bản vẽ chỉ có 4 nút nhỏ không chữ (Sắp xếp, Căn chỉnh, Tô màu, Viền) và muốn vẽ hình phải sang thẻ Chèn. Việc chính của Draw là vẽ, nên Trang đầu cần nút lớn <i>Hình dạng ▾</i> (menu Hình dạng sẵn có: đường, mũi tên, hình cơ bản, lưu đồ, khung thoại, sao, 3D) và <i>Hộp văn bản</i>, cạnh đó là cột biểu tượng Đường, Đường nối, Khung thoại.<span class="why">Lý do: dùng lại đúng menu <code>HstInsertShapes</code> của thẻ Chèn; người dùng không phải đổi thẻ cho thao tác hay làm nhất.</span></li>
    <li><b>Thư viện “Kiểu hình” thay cho thư viện Kiểu của Writer.</b> 6 ô 96 px là các kiểu đồ họa có sẵn của Draw (Lấp đầy, Lấp đầy Xanh dương, Xanh lục, Đỏ, Vàng, Viền), kèm Tô màu ▾, Viền ▾, Bóng. Thư viện là phần co giãn của thẻ: 6 → 4 → 3 ô, rồi thu thành “Kiểu hình ▾” (ở cả ba bề rộng đo, vì các nhóm khác giữ nhãn); Tô màu, Viền, Bóng luôn có chữ; nút ↘ mở hộp thoại Vùng.<span class="why">Lý do: các nhóm khác giữ đúng nhãn theo bảng đo, thư viện lấy phần chỗ còn lại, như thư viện kiểu nhanh của bộ tham chiếu.</span></li>
    <li><b>Nhóm “Sắp xếp” ở Trang đầu có chữ:</b> Sắp xếp ▾ và Căn chỉnh ▾ là nút lớn; menu Sắp xếp ▾ có thêm Gộp nhóm, Hủy nhóm, Xoay.<span class="why">Lý do: Gộp nhóm và Xoay là thao tác hằng ngày khi vẽ sơ đồ; hiện chỉ có ở thẻ Sắp xếp. Để trong menu như nút Sắp xếp của bộ tham chiếu, để 1366 px đủ chỗ cho mọi nhãn.</span></li>
    <li><b>“Sửa PDF” chuyển từ đầu Trang đầu sang đầu thẻ PDF (chủ sở hữu đã duyệt)</b> (Hộp văn bản, Ảnh, Che thông tin là nút lớn; Xuất PDF vốn đã có ở nhóm PDF ngay bên cạnh).<span class="why">Lý do: Bảng tạm luôn đứng đầu Trang đầu ở mọi ứng dụng HST; người sửa PDF tìm ở thẻ PDF trước; Hộp văn bản và Ảnh đã có ở nhóm Hình và thẻ Chèn. Bớt nhóm này thì Trang đầu còn 7 nhóm và ở 1366 px chỉ thư viện phải thu.</span></li>
    <li><b>Đoạn văn gọn hơn:</b> bỏ Trái qua phải / Phải qua trái khỏi thanh (vẫn có trong hộp thoại ↘); ba nút Căn chữ lên trên, giữa, xuống dưới gộp vào “Căn chữ ▾”, đứng cùng cột với “Hướng văn bản ▾” bên phải nhóm.<span class="why">Lý do: chữ tiếng Việt không cần đổi hướng viết; cột Hướng văn bản / Căn chữ có chữ ở 1920 và chỉ còn biểu tượng ở 1485, 1366, đúng bảng đo nhóm Đoạn văn.</span></li>
    <li><b>Thẻ Chèn: gộp “Hình ảnh”, “Minh họa” và “Đa phương tiện” thành một nhóm Minh họa</b> (Ảnh, Hình dạng, Biểu đồ lớn; Bộ sưu tập, Âm thanh và video nhỏ), giống hình mẫu Writer.<span class="why">Lý do: ba nhóm chỉ có 1–2 nút mỗi nhóm, tốn vạch ngăn và tên nhóm.</span></li>
    <li><b>Thẻ Chèn: nhóm “Chữ nghệ thuật” chỉ còn một nút trong nhóm Văn bản.</b> Bốn nút Dạng chữ nghệ thuật, Cùng độ cao, Canh lề, Giãn cách ký tự chỉ dùng được khi đang chọn chữ nghệ thuật, nên để ở thẻ ngữ cảnh Định dạng hình dạng.<span class="why">Lý do: thẻ Chèn chỉ nên có lệnh chèn; bốn nút này luôn mờ khi chưa chọn gì.</span></li>
    <li><b>Thẻ Sắp xếp: “Phân phối” về nhóm Sắp xếp; Lật dọc, Lật ngang hiện thẳng trong “Xoay và lật”.</b> Gộp hình chỉ còn các phép trên hình: Kết hợp, Hợp nhất, Trừ, Giao nhau, Xẻ.<span class="why">Lý do: Phân phối là căn khoảng cách, cùng loại với Căn chỉnh; Lật đang nằm sâu trong menu Xoay ▾ dù tên nhóm có chữ “lật”.</span></li>
    <li><b>Thẻ Trang: tên nhóm “Xoay trang” giữ nguyên</b> để không lẫn với “Xoay và lật” của thẻ Sắp xếp (xoay hình).</li>
  </ol>

  <h2>Mọi thẻ: nhóm và mức theo bề ngang</h2>
  <p class="hint" style="margin-top:0">Tính bằng chính engine của hình mẫu (đo bề rộng thật của từng nhóm sau khi tải phông). Mức ở mỗi cột là mức theo quy tắc nhãn của bảng đo: L có chữ, M có chữ ở nút nhỏ, S chỉ biểu tượng (riêng Kiểu hình S vẫn có chữ ở Tô màu, Viền, Bóng), C thu thành nút có chữ. “Chỗ dùng” là phần trăm chỗ bên trái banner mà các nhóm chiếm. Bấm tên thẻ để xem trong cửa sổ mô phỏng.</p>
  <div class="lad-wrap"><table class="lad" id="ladTable"><thead><tr><th>Thẻ</th><th>Nhóm (thứ tự trái → phải) và chuỗi mức</th><th>1366</th><th>1485</th><th>1920</th></tr></thead><tbody></tbody></table></div>
  <p class="hint" id="ruleCheck"></p>

  <h2>KeyTip và phím tắt</h2>
  <ul class="prop">
    <li>KeyTip của lệnh là chữ của nút tương ứng ở bộ trình chiếu tham chiếu (<code>office-keytips-reference.json</code>, đo trên máy thử); chữ của thẻ từ <code>keytips-office-parity.json</code> (trùng bộ tham chiếu). Draw không có bộ tham chiếu riêng nên dùng cùng quy tắc với HST Slides. Hình mẫu không tự đặt chữ nào. Bật “Hiện KeyTip” để xem trên thanh công cụ; tooltip cũng ghi KeyTip.</li>
    <li>Chữ của thẻ: Tệp tin F, Trang đầu H, Chèn N, Xem lại R, Xem W, Trợ giúp Y, Phần mở rộng X. Thẻ Sắp xếp, Trang và PDF không có ở bộ tham chiếu nên chưa có chữ (xem câu hỏi trong notes-draw.md); lệnh của thẻ Sắp xếp dùng chữ của nhóm Sắp xếp ở thẻ định dạng hình (AF, AE, AA, AG, AY).</li>
    <li>Phím tắt: phím của bộ tham chiếu cho cùng hành động (<code>shortcuts-office-parity.json</code>, dòng của bộ trình chiếu và của Draw, mọi trạng thái). Một số phím sản phẩm hiện gán khác (Ctrl+Shift+C / V, F1, Alt+F8): hình mẫu vẫn ghi phím của bộ tham chiếu.</li>
    <li>Lệnh không có ở bộ tham chiếu thì không có KeyTip.</li>
  </ul>

  '''
cut('<h2>Điểm mới so với ribbon cũ</h2>', '<h2>Trước và sau ở 1366 px</h2>', PROPOSALS)

# ---------- before / after ----------
png = base64.b64encode(open(S + 'before-1366.png', 'rb').read()).decode()
h = re.sub(r'<figure><figcaption><b>Trước \(ribbon cũ\)</b>.*?</figcaption>\s*<div class="fit" data-fit><div class="fit-inner"><img class="before-img" alt="[^"]*" src="data:image/png;base64,[^"]+"',
           lambda m: '<figure><figcaption><b>Trước (thanh công cụ hiện tại)</b>: ảnh chụp thật HST Draw ở 1366 px (homefit035). Trang đầu có nhóm Sửa PDF đứng đầu, Bản vẽ chỉ có 4 nút không chữ, Chỉnh sửa đã thu, phần lớn nút nhỏ mất chữ, không có nút vẽ hình.</figcaption>\n      <div class="fit" data-fit><div class="fit-inner"><img class="before-img" style="height:172px" alt="Thanh công cụ HST Draw hiện tại, thẻ Trang đầu, ở 1366 px" src="data:image/png;base64,' + png + '"',
           h, count=1, flags=re.S)
rep('<figure><figcaption><b>Sau (1.0.2, ribbon mới)</b>: bản mô phỏng ở cùng bề ngang. Không nhóm nào bị thu, thư viện Kiểu còn 3 ô, banner 260 × 75 px.</figcaption>',
    '<figure><figcaption><b>Sau (đề xuất)</b>: hình mẫu ở cùng bề ngang, thẻ Trang đầu. Có thêm Hình, Kiểu hình và Sắp xếp có chữ; nhãn theo bảng đo, chỉ thư viện Kiểu hình co theo chỗ; banner 260 × 75 px.</figcaption>')
rep('<h2>Trước và sau ở 1366 px</h2>', '<h2>Trước và sau ở 1366 px</h2>')

# ---------- footer ----------
cut('<p class="foot">', '</p>',
    '<p class="foot">Nguồn: thẻ, nhóm, lệnh và menu từ <code>sd/uiconfig/sdraw/ui/notebookbar.ui</code> của cây đã vá (HST Draw 1.0.2, các bản vá thanh công cụ của HST); nhãn tiếng Việt từ <code>translations/source/vi</code> (sd, officecfg) và <code>l10n/vi-overrides.jsonl</code>; câu mô tả từ <code>tooltip-descriptions.json</code> và dòng mô tả trong .ui; nhãn theo bề rộng theo bảng đo bộ trình chiếu tham chiếu (16/11/2026); KeyTip từ <code>office-keytips-reference.json</code> và <code>keytips-office-parity.json</code>, phím tắt từ <code>shortcuts-office-parity.json</code>; hàng lệnh nhanh Trang đầu từ <code>quick-rows.json</code>; tên kiểu đồ họa từ <code>STR_POOLSHEET_*</code>. Biểu tượng theo kiểu mặc định “Cổ điển” (<code>hst_classic</code>): Colibre, thêm biểu tượng HST cho lệnh riêng. Banner từ <code>extensions/hst-vietnamese-tools/banners/</code>. Đây là hình mẫu để hình dung, các lệnh không chạy thật.')

# ---------- engine: KeyTips, gallery, Draw chrome ----------
rep('  case \'rows2\': return `<div class="hw-rows2">${spec[1].map(r => `<div class="hw-row">${rowItems(r)}</div>`).join(\'\')}</div>`;', '  case \'rows2\': return `<div class="hw-rows2">${spec[1].map(r => `<div class="hw-row">${rowItems(r)}</div>`).join(\'\')}</div>`;\n  /* col2: a column of small buttons standing on the two rows of a rows2 block in the same group (same icon top y) */\n  case \'col2\': return `<div class="hw-rows2 hw-col2">${spec[1].map(id => `<div class="hw-row">${smallBtn(id, spec[2])}</div>`).join(\'\')}</div>`;')
rep("function bigBtn(id){ const c = CMD[id];", "let KT_TAB = 'home';\nconst ktAttr = id => { const k = (KTIPS[KT_TAB] || {})[id]; return k ? ` data-kt=\"${k}\"` : ''; };\nfunction bigBtn(id){ const c = CMD[id];")
rep('return `<button class="hw-lb${c.m ? \' split\' : \'\'}" data-cmd="${id}" aria-label', 'return `<button class="hw-lb${c.m ? \' split\' : \'\'}" data-cmd="${id}"${ktAttr(id)} aria-label')
rep('return `<button class="hw-sb${label ? \'\' : \' icon\'}${c.on ? \' on\' : \'\'}" data-cmd="${id}" aria-label', 'return `<button class="hw-sb${label ? \'\' : \' icon\'}${c.on ? \' on\' : \'\'}" data-cmd="${id}"${ktAttr(id)} aria-label')
rep('<div class="hw-combo" data-cmd="fontname" style="width:128px"><span>Times New Roman</span>', '<div class="hw-combo" data-cmd="fontname"${ktAttr(\'fontname\')} style="width:128px"><span>Carlito</span>')
rep('<div class="hw-combo" data-cmd="fontsize" style="width:46px"><span>12</span>', '<div class="hw-combo" data-cmd="fontsize"${ktAttr(\'fontsize\')} style="width:46px"><span>18</span>')
cut('function gallery(n){', 'function colHTML(spec)',
    "function gallery(n){ return `<div class=\"hw-gal\" data-cmd=\"qstyles\"${ktAttr('qstyles')}>${STYLE_TILES.slice(0, n).map((t, i) => `<button class=\"hw-tile dr${i === 0 ? ' sel' : ''}\" aria-label=\"Kiểu hình ${esc(t[1])}\" title=\"${esc(t[1])}\"><span class=\"sw\" style=\"background:${t[2]};border-color:${t[3]}\"></span>${esc(t[0])}</button>`).join('')}<div class=\"hw-gal-sc\"><button aria-label=\"Hàng trước\"><span class=\"chev-up\"></span></button><button aria-label=\"Hàng sau\"><span class=\"chev-dn\"></span></button><button aria-label=\"Xem hết các kiểu hình\"><span class=\"car\"></span></button></div></div>`; }\n")
rep('<button class="hw-fold" data-fold="${g.id}"', '<button class="hw-fold" data-fold="${g.id}"${g.gk ? ` data-kt="${g.gk}"` : \'\'}')
rep('<button class="hw-launch" aria-label="Mở hộp thoại ${esc(g.name)}" data-launch="${g.id}">', '<button class="hw-launch" aria-label="Mở hộp thoại ${esc(g.name)}" data-launch="${g.id}"${g.lk ? ` data-kt="${g.lk}"` : \'\'}>')
rep("function renderGroups(el, tabId, avail){ const r = solve(tabId, avail);", "function renderGroups(el, tabId, avail){ KT_TAB = tabId; const r = solve(tabId, avail);")
rep("function measure(tabId, g, st){ const key = tabId + ':' + g.id + ':' + st; if (cache[key]) return cache[key];", "function measure(tabId, g, st){ const key = tabId + ':' + g.id + ':' + st; if (cache[key]) return cache[key]; KT_TAB = tabId;")
rep("pop.innerHTML = groupHTML(g, g.ladder[0]);", "KT_TAB = S.tab; pop.innerHTML = groupHTML(g, g.ladder[0]);")
rep('const tabs = TAB_ROW.map(([id, n]) => `<button class="hw-tab" role="tab" data-tab="${id}" aria-selected="${id === \'home\'}">${esc(n)}</button>`).join(\'\');',
    'const tabs = TAB_ROW.map(([id, n]) => `<button class="hw-tab" role="tab" data-tab="${id}"${TAB_KEYS[id] ? ` data-kt="${TAB_KEYS[id]}"` : \'\'} aria-selected="${id === \'home\'}">${esc(n)}</button>`).join(\'\');')
rep('<button class="hw-file" data-file>Tệp tin</button>', '<button class="hw-file" data-file${TAB_KEYS.file ? ` data-kt="${TAB_KEYS.file}"` : \'\'}>Tệp tin</button>')
rep('aria-label="Thẻ ribbon"', 'aria-label="Thẻ của thanh công cụ"')
rep("root.setAttribute('aria-label', 'Cửa sổ HST Writer mô phỏng');", "root.setAttribute('aria-label', 'Cửa sổ HST Draw mô phỏng');")
rep('<div class="ti-app"><span>W</span></div><div class="ti-name">Không tên 1 - HST Writer</div>', '<div class="ti-app"><span style="background:#c0392b">D</span></div><div class="ti-name">Không tên 1 - HST Draw</div>')
rep('aria-label="Thu gọn ribbon (Ctrl+F1)" title="Thu gọn ribbon (Ctrl+F1)"', 'aria-label="Thu gọn thanh công cụ (Ctrl+F1)" title="Thu gọn thanh công cụ (Ctrl+F1)"')
rep('aria-label="Ghim ribbon (Ctrl+F1)" title="Ghim ribbon (Ctrl+F1)"', 'aria-label="Ghim thanh công cụ (Ctrl+F1)" title="Ghim thanh công cụ (Ctrl+F1)"')
rep('aria-label="Hiện đầy đủ ribbon (Ctrl+F1)" title="Hiện đầy đủ ribbon (Ctrl+F1)"', 'aria-label="Hiện đầy đủ thanh công cụ (Ctrl+F1)" title="Hiện đầy đủ thanh công cụ (Ctrl+F1)"')
rep("say(S.mode === 'collapsed' ? 'Đã thu gọn ribbon (Ctrl+F1 để mở lại)' : 'Đã ghim ribbon');", "say(S.mode === 'collapsed' ? 'Đã thu gọn thanh công cụ (Ctrl+F1 để mở lại)' : 'Đã ghim thanh công cụ');")
rep("if (!id) { say('Bản mô phỏng có thẻ Trang đầu và Chèn; ' + tab.textContent + ' giữ như ribbon cũ.'); return; }", "if (!id) return;")
rep("S.mode === 'collapsed' ? (S.overlay ? 'thu gọn, ribbon nổi' : 'thu gọn (dải 80 px)')", "S.mode === 'collapsed' ? (S.overlay ? 'thu gọn, thanh công cụ nổi' : 'thu gọn (dải 80 px)')")
# tooltip: KeyTip line
rep("tip.innerHTML = `<b>${esc(c.n)}</b>${c.k ? `<span class=\"k\">(${esc(c.k)})</span>` : ''}<p>${esc(c.d)}</p>`;",
    "const kt = el.dataset.kt; const tk = TAB_KEYS[S.tab];\n    tip.innerHTML = `<b>${esc(c.n)}</b>${c.k ? `<span class=\"k\">(${esc(c.k)})</span>` : ''}<p>${esc(c.d)}</p>${kt && !inTab(el) ? `<span class=\"kt\">KeyTip: Alt, ${tk ? esc(tk) + ', ' : '(thẻ chưa có chữ), '}${esc(kt)}</span>` : ''}`;")
rep("function hideTip(){", "function inTab(el){ return !!el.closest('.hw-tabrow'); }\n  function hideTip(){")
# Draw document area
cut('<div class="hw-doc">', '<div class="hw-bs-main">', '''<div class="hw-doc"><div class="dr-pane"><div class="dr-ph">Trang</div>
      <div class="dr-th on"><b>1</b><span><svg viewBox="0 0 92 128" width="72" height="100"><rect x="20" y="16" width="52" height="12" rx="2" fill="#729fcf"/><rect x="20" y="40" width="52" height="12" rx="2" fill="#729fcf"/><path d="M46 62 64 72 46 82 28 72Z" fill="#ffde59" stroke="#b47804"/><rect x="8" y="96" width="34" height="12" rx="2" fill="#77bc65"/><rect x="50" y="96" width="34" height="12" rx="2" fill="#ff6d6d"/></svg></span></div>
      <div class="dr-th"><b>2</b><span></span></div></div>
      <div class="hw-doc-main"><div class="hw-ruler"><div style="width:794px"></div></div>
      <div class="hw-page dr-page" style="width:794px">
        <svg viewBox="0 0 714 230" width="714" height="230" role="img" aria-label="Sơ đồ quy trình tiếp nhận hồ sơ" font-family="Noto Sans, Segoe UI, sans-serif">
          <defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 10 5 0 10Z" fill="#3465a4"/></marker></defs>
          <text x="357" y="18" text-anchor="middle" font-size="15" font-weight="700" fill="#1e4a75">SƠ ĐỒ QUY TRÌNH TIẾP NHẬN HỒ SƠ MỘT CỬA</text>
          <rect x="22" y="58" width="132" height="46" rx="6" fill="#729fcf" stroke="#3465a4" stroke-width="1.5"/><text x="88" y="86" text-anchor="middle" font-size="13" fill="#fff">Tiếp nhận hồ sơ</text>
          <rect x="196" y="58" width="132" height="46" rx="6" fill="#729fcf" stroke="#3465a4" stroke-width="1.5"/><text x="262" y="86" text-anchor="middle" font-size="13" fill="#fff">Kiểm tra thành phần</text>
          <path d="M432 44 500 81 432 118 364 81Z" fill="#ffde59" stroke="#b47804" stroke-width="1.5"/><text x="432" y="86" text-anchor="middle" font-size="12.5" fill="#3a2a00">Đủ điều kiện?</text>
          <rect x="556" y="34" width="140" height="40" rx="6" fill="#77bc65" stroke="#3f8a2e" stroke-width="1.5"/><text x="626" y="59" text-anchor="middle" font-size="13" fill="#fff">Giải quyết, trả kết quả</text>
          <rect x="556" y="132" width="140" height="48" rx="6" fill="#fff" stroke="#c9211e" stroke-width="1.5"/><text x="626" y="152" text-anchor="middle" font-size="12.5" fill="#c9211e">Trả lại, hướng dẫn</text><text x="626" y="169" text-anchor="middle" font-size="12.5" fill="#c9211e">bổ sung giấy tờ</text>
          <g stroke="#3465a4" stroke-width="1.6" fill="none" marker-end="url(#ah)"><path d="M154 81H190"/><path d="M331 81H360"/><path d="M490 66 552 54"/><path d="M482 99 552 140"/></g>
          <text x="514" y="52" font-size="11" fill="#3f8a2e">Có</text><text x="526" y="112" font-size="11" fill="#c9211e">Chưa</text>
          <rect x="193" y="55" width="138" height="52" fill="none" stroke="#5b9bd5" stroke-dasharray="3 2"/>
          <g fill="#fff" stroke="#3465a4"><rect x="190" y="52" width="6" height="6"/><rect x="259" y="52" width="6" height="6"/><rect x="328" y="52" width="6" height="6"/><rect x="190" y="78" width="6" height="6"/><rect x="328" y="78" width="6" height="6"/><rect x="190" y="104" width="6" height="6"/><rect x="259" y="104" width="6" height="6"/><rect x="328" y="104" width="6" height="6"/></g>
        </svg>
      </div></div>
      <div class="hw-side">${['qstyles','gallery','image','find'].map(id => icon(id, false)).join('')}</div></div>
    ''')
cut('<div class="hw-tpls">', '<div class="hw-recent">', '''<div class="hw-tpls">
        <button class="hw-tpl"><span class="th"></span>Bản vẽ trống</button>
        <span class="hw-more">Thêm mẫu →</span>
      </div>
      ''')
rep('<div class="hw-status"><span>Trang 1 trên 1</span><span>78 từ, 452 ký tự</span><span>Kiểu trang mặc định</span><span>Việt</span>',
    '<div class="hw-status"><span>Trang 1 trên 2</span><span>Mặc định</span><span>Đã chọn hình chữ nhật</span><span>Việt</span>')
rep("<small>Tệp tin · Không tên 1</small>", "<small>Tệp tin · Không tên 1 (bản vẽ)</small>")

# API: solveAt for the ladder table
rep("    showTab(id){ S.tab = id; layout(); },", "    showTab(id){ S.tab = id; layout(); },\n    solveAt(tabId, W){ const avail = W - (bannerFull(W).w + GAP_RIGHT * 2) - 4; const r = solve(tabId, avail, W); return {st: r.st, sum: r.sum, avail}; },")

# page wiring: KeyTip toggle + ladder table
rep("  document.getElementById('badgeChk').addEventListener('change', e => main.root.classList.toggle('show-badges', e.target.checked));",
    "  document.getElementById('badgeChk').addEventListener('change', e => main.root.classList.toggle('show-badges', e.target.checked));\n  document.getElementById('ktChk').addEventListener('change', e => main.root.classList.toggle('show-kt', e.target.checked));\n  renderLadders();")
LADDER_JS = r'''
/* Ladder table for every tab, computed with the engine at the three reference widths. */
function renderLadders(){ const Ws = [1366, 1485, 1920]; const tb = document.querySelector('#ladTable tbody'); let rows = ''; const notes = []; const bad = [];
  for (const [tid, t] of Object.entries(TABS)) {
    const res = Ws.map(W => main.solveAt(tid, W));
    t.groups.forEach((g, gi) => {
      rows += `<tr class="${gi === 0 ? 'tab-first' : ''}">${gi === 0 ? `<td class="t" rowspan="${t.groups.length + 1}"><a href="#stage" data-show="${tid}">${esc(t.label)}</a></td>` : ''}<td>${esc(g.name)} <span style="color:var(--muted)">(${g.ladder.join(' → ')})</span></td>${res.map(r => `<td><span class="st st-${r.st[g.id]}">${r.st[g.id]}</span></td>`).join('')}</tr>`; });
    rows += `<tr><td style="color:var(--muted)">Chỗ dùng</td>${res.map(r => { const p = r.sum / r.avail * 100; return `<td class="num ${p > 100.05 ? 'bad' : ''}">${fmt(p)} %</td>`; }).join('')}</tr>`;
    res.forEach((r, i) => { const tier = (t.tiers || {})[Ws[i]] || {};
      t.groups.forEach(g => { if (g.id === 'qstyles') return; const want = tier[g.id] || g.ladder[0]; if (r.st[g.id] !== want) bad.push(`${t.label} ▸ ${g.name} ở ${Ws[i]} px: ${r.st[g.id]} thay vì ${want}`); }); });
  }
  notes.push(`Quy tắc nhãn theo bảng đo ở 1366, 1485, 1920 px (mọi nhóm trừ thư viện Kiểu hình giữ đúng mức): <span class="${bad.length ? 'bad' : 'ok'}">${bad.length ? 'chưa đạt' : 'đạt'}</span>${bad.length ? ' — ' + esc(bad.join('; ')) : ''}.`);
  tb.innerHTML = rows;
  document.getElementById('ruleCheck').innerHTML = notes.join(' ');
  tb.addEventListener('click', e => { const a = e.target.closest('[data-show]'); if (!a) return; e.preventDefault(); main.setMode('full'); main.showTab(a.dataset.show); document.getElementById('stage').scrollIntoView({behavior: 'smooth', block: 'center'}); });
}
'''
rep("/* theme toggle: auto → light → dark */", LADDER_JS + "/* theme toggle: auto → light → dark */")
rep("if (document.fonts) document.fonts.addEventListener('loadingdone', () => { if (started) { main.resetCache(); after.resetCache(); fitAll(); } });",
    "if (document.fonts) document.fonts.addEventListener('loadingdone', () => { if (started) { main.resetCache(); after.resetCache(); fitAll(); renderLadders(); } });")


# align with engine-notes.md (Sheets): refill after the ladder, and keep 20 px for the ˄ button
cut("  function solve(tabId, avail){", "  function zoneW(){", """  /* Width tier: the level of every group at 1366 / 1485 / 1920 px follows the label rule of the measured reference;
     a window between two tiers uses the narrower one, below 1366 px it starts from the 1366 tier. */
  function tierOf(t, W){ if (!t.tiers) return {}; const ks = Object.keys(t.tiers).map(Number).sort((a, b) => a - b); let k = ks[0];
    for (const x of ks) if (W >= x) k = x; return t.tiers[k]; }
  function solve(tabId, avail, W){ const t = TABS[tabId]; const st = {}; const tier = tierOf(t, W || S.W); t.groups.forEach(g => st[g.id] = tier[g.id] || g.ladder[0]);
    const total = () => t.groups.reduce((a, g) => a + measure(tabId, g, st[g.id]), 0);
    let sum = total(); const taken = [];
    for (const [gid, to] of t.steps) { if (sum <= avail) break; const g = t.groups.find(x => x.id === gid);
      if (g.ladder.indexOf(to) > g.ladder.indexOf(st[gid]) && measure(tabId, g, to) < measure(tabId, g, st[gid])) { taken.push([gid, st[gid]]); st[gid] = to; sum = total(); } }
    // refill (as the product, hst-ribbon-ladder-refill): undo taken steps, newest first, while everything still fits
    for (let i = taken.length - 1; i >= 0; i--) { const [gid, prev] = taken[i]; const cur = st[gid]; st[gid] = prev; const s2 = total(); if (s2 <= avail) sum = s2; else st[gid] = cur; }
    return {st, sum}; }
""")
rep("    const availFull = S.W - fullZone - 4;", "    const availFull = S.W - fullZone - 4 - COLLAPSE_W;")
rep("const r2 = renderGroups($('[data-ov]'), S.tab, ovW - 4); if (S.overlay) { S.states = r2.st; S.used = r2.sum; S.avail = ovW - 4; }", "const r2 = renderGroups($('[data-ov]'), S.tab, ovW - 4 - COLLAPSE_W); if (S.overlay) { S.states = r2.st; S.used = r2.sum; S.avail = ovW - 4 - COLLAPSE_W; }")
rep("const avail = W - (bannerFull(W).w + GAP_RIGHT * 2) - 4;", "const avail = W - (bannerFull(W).w + GAP_RIGHT * 2) - 4 - COLLAPSE_W;")
rep("const TITLE_H = 30,", "const COLLAPSE_W = 20; /* room for the ˄ button so the last caption never runs under it */\nconst TITLE_H = 30,")

open(OUT, 'w', encoding='utf8').write(h)
print('written', len(h.encode()))
