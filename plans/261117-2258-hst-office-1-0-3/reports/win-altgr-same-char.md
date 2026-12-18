# Windows: Ctrl+Alt+chữ vẫn là phím tắt khi mức AltGr chỉ lặp lại chữ đó — 21/11/2026

Nhánh `fix/win-altgr-same-char-shortcuts-1.0.3` @fb74907d (từ `rc/1.0.3` b1b94421), đã push. Ref đỏ
`build/win-altgr-same-char-red` @22db8ef9. S0 duyệt phương án (1) lúc 21/11, sau báo cáo `ctrl-alt-q-equation.md`.

## Nguyên nhân (đã chứng minh trên HST5)
- Trên Windows, Ctrl+Alt chính là AltGr.
- Bố cục "Vietnamese" có sẵn (0000042A) cho ra ký tự ở mức AltGr của mọi phím. Với chữ cái, dấu phẩy và dấu chấm,
  ký tự đó chính là ký tự gốc của phím (Ctrl+Alt+Q ra "q").
- Ở đường WM_KEYDOWN của `vcl/win/window/salframe.cxx`, `UnsetAltIfAltGr` thấy có ký tự nên bỏ Ctrl+Alt.
  Kết quả: HST gõ chữ thay vì chạy phím tắt.
- 31 phím Ctrl+Alt bị ảnh hưởng, chi tiết trong `ctrl-alt-q-equation.md`.

## Cách sửa (`patches/libreoffice/hst-win-altgr-same-char-shortcuts.patch`, cuối series)
- Ngay trước `UnsetAltIfAltGr`, khi đang giữ Ctrl+Alt và có ký tự, xét ba điều kiện:
  - phím là chữ cái A–Z, dấu `,` hoặc dấu `.`;
  - bố cục đang dùng cho ra đúng ký tự đó cho cùng phím khi không có Ctrl và Alt. Shift và Caps Lock giữ như lúc
    bấm. Tra bằng `ToUnicodeEx` với cờ 0x4 để không đụng trạng thái dấu chờ;
  - hai ký tự giống hệt nhau.
- Khi đủ cả ba điều kiện, bỏ ký tự đi. Phím đến LibreOffice dưới dạng Ctrl+Alt+phím, như trên bố cục US.
  - WM_CHAR đi kèm sẽ bị xóa nếu phím tắt chạy, hoặc bị bỏ qua nếu không có phím tắt. Logic xử lý này có sẵn.
- Những gì không đổi:
  - Ctrl+Alt+số: AltGr+số là cách gõ chữ số trên bố cục này;
  - `=` `[` `]`;
  - mọi ký tự AltGr thật: "@" và "€" của bố cục Đức, chữ có dấu của Ba Lan;
  - bố cục US: Ctrl+Alt không sinh ký tự, nên không vào nhánh mới.
- Phần móc và phần của HST:
  - móc trong tệp LibreOffice: `salframe.cxx` +5 dòng (1 include, 4 dòng gọi), `Library_vclplug_win.mk` +1,
    `Module_vcl.mk` +1;
  - tệp HST mới: `vcl/inc/hst/altgrsamechar.hxx` (quy tắc, constexpr), `vcl/win/hst/altgrsamechar.cxx` (tra bố
    cục), `vcl/qa/cppunit/hst/altgrsamechar.cxx`, `vcl/CppunitTest_vcl_hst_altgr_same_char.mk`.
    Tất cả mang SPDX `LicenseRef-HST-Proprietary`.
- Cả chuỗi 537 bản vá áp fuzz 0 trên cây sạch 26.8.3.1. Bản đỏ cũng áp fuzz 0.

## Test
- `CppunitTest_vcl_hst_altgr_same_char`, 5 test cho hàm so sánh tách riêng. Bộ dữ liệu là các ký tự đã đo thật trên
  HST5:
  - chữ cái của bố cục Việt, cả thường lẫn hoa;
  - dấu `,` và `.`;
  - chữ số (ă so với 1);
  - AltGr thật (@, €, ą);
  - `=` (₫), `[`, và trường hợp không có ký tự.
- Chạy cục bộ với libcppunit, chỉ phần test thuần, không build LibreOffice: xanh OK 5/5. Đỏ (hàm luôn trả false,
  tức cách cũ) báo lỗi.
- Phần gọi Windows (`altgrsamechar.cxx`) đã kiểm tra cú pháp bằng clang với khai báo Win32 giả. Build thật cho
  Windows chỉ có trong MSI của đợt gộp.
- Cặp job (S0 cho phép một cặp):
  - **đỏ q261121-072326-d91e lỗi như mong đợi:** khẳng định thất bại ở `KeepsCtrlAltShortcut(0x51,'q','q')` và
    `(0xBC,',',',')`, không crash;
  - **xanh q261121-072329-035b ĐẠT** (5/5).

## Xác minh trên HST5 (chờ MSI của đợt gộp)
- Bật bố cục 042A chỉ trong phiên thử, rồi trả lại danh sách bố cục ban đầu (máy hiện chỉ có en-US 00000409).
- Dùng SendInput, không nhấp chuột. Không dùng HST4.
- Các phím cần thử:
  - Ctrl+Alt+Q trong Writer: phải ra công thức mới, không có chữ "q";
  - Ctrl+Alt+M: chú thích;
  - Ctrl+Alt+1: vẫn gõ "1";
  - Ctrl+Alt+Shift+Q: không gõ "Q".
- Đối chứng bố cục Đức 00000407: AltGr+Q vẫn ra "@".

Status: DONE_WITH_CONCERNS
Summary: Trên bố cục Windows Vietnamese, Ctrl+Alt+chữ cái, `,` và `.` nay chạy phím tắt thay vì gõ chữ (28/31 phím,
gồm Ctrl+Alt+Q). Chữ số và AltGr thật không đổi. Đỏ/xanh đạt. @fb74907d, bản vá cuối series, fuzz 0.
Concerns/Blockers:
- Mã Windows mới chỉ được kiểm tra cú pháp với khai báo giả. Lần biên dịch MSVC đầu tiên và việc bấm thử thật trên
  HST5 phải chờ MSI của đợt gộp.
- Linux (xkb `vn`) chưa kiểm tra.
