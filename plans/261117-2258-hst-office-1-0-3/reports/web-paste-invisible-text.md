# Dán văn bản từ Facebook vào HST Writer: chữ không hiện (chẩn đoán)

Ngày 21/11/2026. Báo lỗi của chủ dự án lúc 10:52. Mới chẩn đoán, chưa sửa mã.

## Kết luận

Đã tái hiện trên HST5 (Windows) bằng Chrome 158, hồ sơ trình duyệt mới, không đăng nhập, trang công khai "Thông tin Chính phủ". Lỗi có trên cả bản 1.0.2 đã cài lẫn bản rc 1.0.3 (q261121-100559-d0e5). Hai bản cho kết quả giống hệt nhau.

- **Chữ CÓ trong văn bản, không mất. Chữ chỉ vô hình** vì mang màu cứng gần trắng.
- Lỗi chỉ xảy ra khi **Facebook đang ở chế độ tối**. Ở chế độ sáng, chữ hiện bình thường.
- Chỉ **Writer** bị. Impress và Calc bỏ qua màu CSS, chữ ra màu đen.
- "Dán không định dạng" (`.uno:PasteUnformatted`, Ctrl+Alt+Shift+V) cho chữ màu tự động, đọc được.

Nguyên nhân gồm hai mắt xích, đều nằm trong mã upstream. Không có bản vá HST nào chạm vào bộ nhập HTML.

1. **Chromium ghi màu đã tính sẵn của giao diện tối vào clipboard.** "HTML Format" chứa `color: rgb(226, 229, 233)` (#E2E5E9) trên mọi đoạn. Nền tối của trang (`body`) không được ghi kèm. Chromium chỉ gắn "nền đang có hiệu lực" lên phần tử gốc của đoạn trích, ví dụ `background-color: rgb(37, 39, 40)`. Writer nhận màu chữ nguyên văn: `sw/source/filter/html/svxcss1.cxx` `ParseCSS1_color` (khoảng dòng 1330) đặt `SvxColorItem` mà không xét nền. Kết quả là chữ #E2E5E9 trên trang trắng, độ tương phản 1,26:1.
2. **Trong Writer, `background-color: transparent` xoá nền tối của phần tử cha.** Facebook đặt `background-color: transparent` cho liên kết, nút, tên trang và mốc thời gian. Trong CSS, "transparent" nghĩa là để lộ nền của phần tử cha. Writer thì khác:
   - `ParseCSS1_background_color` (svxcss1.cxx khoảng dòng 1595) tạo một `SvxBrushItem(COL_TRANSPARENT)`.
   - `NewDivision` gọi `InsertAttrs(..., bCharLvl = true)` (htmlsect.cxx:379), và htmlctxt.cxx:727 biến nền của div thành nền ký tự.
   - `NewAttr` (swhtml.cxx:3114) xếp chồng thuộc tính, cái vào sau thắng.

   Vì vậy chữ nằm trong phần tử "transparent" mất nền tối và trở nên vô hình. Đã chứng minh trên Linux: bỏ các khai báo `background-color: transparent` thì "9m" lấy lại nền #252728 và "Thông tin Chính phủ" lấy lại nền #333334.

Những gì người dùng thấy:
- Thân bài viết và bình luận có nền tối đi kèm nên hiện thành dải chữ trắng trên nền tối. Đọc được nhưng xấu.
- Tên trang, "Author", mốc thời gian và chữ trong liên kết có màu #E2E5E9 hoặc #B0B3B8 mà không có nền, nên **vô hình hoặc gần vô hình**.

## Ma trận đã chạy (HST5)

| Tình huống | Kết quả trong Writer | Bằng chứng |
|---|---|---|
| FB sáng, 1.0.2, Ctrl+V | Chữ đen #080809, hiện bình thường | `/data/hst-agents/fb-paste/r102-light/paste-paste.png` |
| FB tối, bình luận, 1.0.2, Ctrl+V | #E2E5E9; tên trang và "Author" vô hình | `/data/hst-agents/fb-paste/r102-dark-writer-ctrlv.png` |
| FB tối, bình luận, rc, Ctrl+V | Giống 1.0.2 | `/data/hst-agents/fb-paste/rc-dark-comment/writer/` (paste-paste.png, shot-swriter-paste-*.png) |
| FB tối, rc, dán không định dạng | Màu tự động, đọc được | `.../rc-dark-comment/writer-uf/` |
| FB tối, rc, Impress / Calc | Chữ đen, không có màu | `.../rc-dark-comment/impress/`, `.../calc/` |
| FB tối, thân bài thường, rc | Chữ trắng trên dải nền #252728 | `.../rc-dark-regular/writer/paste-paste.png` |
| FB tối, chọn một phần câu, rc | Thẻ span có cả color lẫn nền #252728; hiện thành dải tối | `.../rc-dark-partial/` |
| Bài "chữ trên nền màu" của FB | Chữ cam nhạt rgb(255,200,145) nằm trong khung neo trang (do `position:absolute`); ảnh nền bị mất nên chữ rất mờ | `.../rc-dark-post/shot-swriter-paste-1.png` |
| HST giao diện tối + FB sáng | Trang vẫn trắng (`UseOnlyWhiteDocBackground` = true), chữ đen, đọc được: **đã loại trừ** | `.../rc-appdark-fblight/shot-swriter-paste-1.png` |

Clipboard thô (mọi định dạng, có "HTML Format"): `/data/hst-agents/fb-paste/clip-chrome-{light,dark}/` và `.../rc-*/clip/`. Chỉ có HTML và văn bản thuần, không có RTF, nên Writer đi đường nhập HTML.

Cách thực hiện: Chrome được điều khiển qua DevTools (chọn vùng bằng Range, rồi chạy lệnh copy gốc của trình duyệt, cùng bộ tuần tự hoá với Ctrl+C). Chế độ tối được bật bằng chính class `__fb-dark-mode` của Facebook, vì khi không đăng nhập Facebook bỏ qua `prefers-color-scheme`. Dán bằng `.uno:Paste`, cùng đường với Ctrl+V. Tài liệu được đọc lại qua UNO (CharColor, CharBackColor, khung) và kèm ảnh chụp cửa sổ.

## Các giả thuyết đã loại trừ

- **Chữ bị mất (không được nhập):** sai. Toàn bộ văn bản có trong `Text.getString()`.
- **Cỡ chữ 0, CharHidden hoặc độ trong suốt:** sai. CharHeight là 9 pt, CharHidden false, CharTransparence 0.
- **Bản vá HST làm hỏng việc dán:** sai. Không bản vá nào chạm `sw/source/filter/html`, `svtools/svhtml`, `eehtml` hay `swdtflvr` theo kiểu này, và 1.0.2 cho kết quả giống rc.
- **HST ở giao diện tối:** sai. Nền tài liệu vẫn trắng.
- **Đơn vị rem, `calc()`, `display:flex`:** không phải nguyên nhân. Đã thử bỏ từng thuộc tính CSS một: không thuộc tính đơn lẻ nào trả lại nền. Thủ phạm là cặp "color sáng + transparent".

## Hướng sửa đề xuất (chưa làm)

Các hướng A, B, C chỉ áp dụng khi dán hoặc chèn (`!IsNewDoc()`), nên việc mở tệp .html không thay đổi.

- **A. Khi dán, bỏ màu chữ có tương phản quá thấp (khuyến nghị chính).** Trong `SwHTMLParser::InsertAttrs` (htmlctxt.cxx) và chỗ xử lý `<font color>` (swhtml.cxx:3926/3954):
  - Tính nền mà chữ sẽ thực sự có trong Writer: nền ký tự đang mở bỏ qua transparent, rồi tới nền đoạn, rồi tới nền trang của tài liệu đích, mặc định là trắng.
  - Nếu tỷ lệ tương phản WCAG nhỏ hơn khoảng 1,5 thì không đặt màu, chữ sẽ ở màu tự động.
  - Hướng này sửa được mọi trang web chế độ tối (Facebook, Zalo web, GitHub, ChatGPT…) mà vẫn giữ màu đỏ/xanh hợp lệ.
- **B. `background-color: transparent` không được xoá nền kế thừa** (đúng ngữ nghĩa CSS). Khi brush có màu COL_TRANSPARENT và không có ảnh thì bỏ qua, không đẩy thuộc tính mới. Riêng hướng B thì chữ hiện như trên trình duyệt (dải tối), đáng gửi upstream.
- **C. (Tuỳ chọn UX) Khi dán, bỏ luôn dải nền tối** mà Chromium gắn ở phần tử gốc nếu chữ sáng, để văn bản trông như bản giao diện sáng. Đây là quyết định UX của chủ dự án: giữ dải tối hay "làm sạch".
- **D. Bỏ hết màu khi dán HTML:** quá thô, sẽ mất màu hợp lệ. Không khuyến nghị.
- **Việc tách riêng:** bài "chữ trên nền màu" thành khung neo trang (DoPositioning do `position:absolute`) khi dán. Nên cân nhắc không tạo khung tuyệt đối lúc dán.

Kiểm thử đề xuất: CppUnit trong sw/qa (paste HTML vào tài liệu có sẵn) dùng hai đoạn trích đã thu, rút gọn từ `/data/hst-agents/fb-paste/clip-chrome-dark/`. Kiểm tra rằng màu #E2E5E9 không có nền thì thành COL_AUTO, và "transparent" lồng trong nền tối thì giữ nền cha. Có thể lặp nhanh trên Linux bằng `soffice --headless --infilter="HTML (StarWriter)"` với đoạn trích, nhưng chế độ này là IsNewDoc nên test thật phải đi qua đường dán.

## Câu hỏi còn mở

- Chủ dự án dùng trình duyệt nào: Chrome, Edge hay Cốc Cốc (đều là Chromium)? Edge chưa đo được, vì lệnh copy gửi từ xa không tới được clipboard khi cửa sổ Edge không có foreground. Firefox tuần tự hoá khác (không chèn style đã tính) nên có lẽ không bị, nhưng chưa thử.
- Muốn giữ dải nền tối (hướng B) hay làm sạch về giao diện sáng (A + C)?
- Máy HST5 không có Word nên chưa so sánh được với Word.
