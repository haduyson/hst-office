# Kiểm tính năng tự sửa kiểu Word (AutoCorrect, tự đánh số) — HST Office 1.0.5

Status: DONE_WITH_CONCERNS
Summary: Hành vi gõ đã kiểm bằng ảnh thật trên Linux/Xvfb, nhưng bằng LibreOffice 24.2.7.2 hệ thống (stock, KHÔNG phải bản HST). Không có bản Linux rc 1.0.5 để chạy. Windows/HST5 chưa kiểm vì khóa console bị debugger-scroll52 giữ suốt phiên. Kết luận dưới đây là mốc tham chiếu upstream, phải chạy lại trên bản HST rc để chốt.

## Phạm vi đã kiểm và cách kiểm

- Môi trường: Xvfb :99 riêng, LibreOffice 24.2.7.2 (Build 2) của hệ thống, profile mới ở scratchpad (không dùng profile người khác), giao diện en-US. Gõ bằng xdotool, chụp bằng import.
- Bản HST: không có bản Linux rc/1.0.5 chạy được. Thư mục job Linux trong /data/hst-build-queue/out chỉ có overlay tarball và gói dict; job q261202-210236-0ee1 (AppImage 1.0.4) đã bị xóa. Các cây build cs9/cs-prea trong build/home-hstbuild có từ 2026-09-17, không phải rc. Vì vậy không có commit HST nào được kiểm trực tiếp.
- Nhánh: origin/rc/1.0.5-test ở c6dfde8f; nhánh feat/autocorrect-options-1.0.5 tách từ c6dfde8f (theo chỉ dẫn). Chưa kiểm nhánh này.
- Windows/HST5: lượt chạy đã đi qua console_lock.py (chờ tới 2 giờ) nhưng khóa do debugger-scroll52 giữ từ 21:45 đến ít nhất 22:46 và sau đó vẫn giữ (67 phút ở lần kiểm cuối). Không phá khóa. Trình chạy đã dừng bằng SIGTERM, khóa của debugger-scroll52 không bị đụng. Kịch bản UI trên Windows (audit.ps1) chưa được chạy. Ghi nhận: chưa kiểm trên Windows.

## Bảng kết luận (mốc LibreOffice 24.2 stock, Linux)

| Tính năng | Kết quả | Ảnh |
|---|---|---|
| Mặc định "Bulleted and numbered lists" khi gõ | Tắt. Gõ "1. abc", "- abc", "* abc" + Enter đều không tạo danh sách | linux-default-numbered-off.png, linux-default-dash-off.png |
| Bật tùy chọn, gõ "1. abc" + Enter | Có. Tạo danh sách đánh số, đồng thời viết hoa "abc" thành "Abc" | linux-option-on-numbered-enter.png |
| "- abc" + Enter (bật) | Có, nhưng ký hiệu là gạch ngang "–" thay vì dấu đầu dòng "•" (do Replace dashes) | linux-option-on-dash.png |
| "* abc" + Enter (bật) | Có, dấu đầu dòng "•" | linux-option-on-star.png |
| "a) abc" + Enter (bật) | Chưa có. Không tạo danh sách chữ cái | linux-option-on-letter-paren.png |
| Ctrl+Z ngay sau khi tự tạo danh sách | Có một phần. Bỏ định dạng danh sách, giữ "1. abc" làm chữ thường. Sau đó LibreOffice chọn đoạn "1. " (Word không chọn) | linux-option-on-ctrlz-immediate.png |
| Ctrl+Z sau khi đã gõ thêm chữ | Chỉ hoàn tác chữ vừa gõ, không hoàn tác việc tạo danh sách | linux-option-on-ctrlz-after-typing.png |
| Enter hai lần để thoát danh sách | Có. Đoạn kế tiếp là đoạn thường | linux-option-on-enter-twice-exit.png |
| Tắt tùy chọn rồi thử lại | Có. Quay về hành vi mặc định (không tạo danh sách) | linux-default-numbered-off.png |
| Nút "AutoCorrect Options" hoặc "Dừng tự tạo danh sách" như Word | Chưa có. Không thấy nút hay popup nào sau khi tự tạo danh sách | linux-option-on-numbered-enter.png |
| Đường dẫn trong menu | Có: Công cụ ▸ AutoCorrect ▸ While Typing / Apply / Apply and Edit Changes / AutoCorrect Options... | linux-tools-autocorrect-submenu-en.png |
| Đường dẫn trên ribbon HST | Chưa kiểm (đây là menu của LibreOffice, không phải ribbon HST) | — |
| Hộp thoại AutoCorrect, tab Options: các mục danh sách | Có. Hai mục "Bulleted and numbered lists..." ở cột [T] đều tắt mặc định | linux-autocorrect-options-tab-en.png, linux-option-bulleted-numbered-checked.png |

Kết luận tổng: tự tạo danh sách khi gõ là "có một phần" (có, nhưng mặc định tắt; thiếu nút Dừng/Hoàn tác kiểu Word; ký tự "-" và chữ cái "a)" không khớp Word). Hoàn tác kiểu Word là "có một phần". Thoát danh sách bằng Enter hai lần là "có". Chưa có nút AutoCorrect Options sau khi tự đánh số.

## Mặc định: LibreOffice hay cấu hình HST?

- Mặc định tắt đã thấy trên LibreOffice 24.2 stock (bằng ảnh, không suy đoán).
- Tìm trong patches/ và config/ của HST, build-config, scripts, extensions/hst-vietnamese-tools: không thấy patch hay cấu hình nào đặt ApplyNumbering, ByInput hay ApplyBulletsAfterSpace. Mặc định này vì vậy được kế thừa từ upstream LibreOffice, không phải từ HST.
- Registry của cây build cs9 (ngày 2026-09-17) cũng ghi ApplyNumbering/Enable = false, nhất quán với stock. Cây này không phải rc 1.0.5 nên chỉ là đối chiếu.
- Quyết định có đổi mặc định hay không là của chủ dự án.

## Nhãn tiếng Việt của hộp thoại AutoCorrect

- Ảnh chụp là giao diện en-US, nên CHƯA xác nhận nhãn tiếng Việt bằng ảnh. Đây là chỗ thiếu.
- Đối chiếu l10n/vi/*.jsonl (chỉ dùng msgid trong đúng context):
  - Có bản dịch: "Replace dashes" = "Thay thế gạch ngang"; "Capitalize first letter" = "Viết hoa chữ cái đầu câu"; "Use replacement table" = "Dùng bảng thay thế"; "Localized Options" = "Tùy chọn bản địa hóa"; "Exceptions" = "Ngoại lệ"; "Word Completion" = "Hoàn thành từ"; "Combine single line paragraphs" = "Gộp các đoạn văn một dòng"; "Automatic *bold*" = "Tự động *đậm*"; "Apply border" = "Áp dụng viền và bóng"; "Correct TWo INitial CApitals" = "Sửa HAi CHữ HOa ĐẦu".
  - Chưa có bản dịch trong l10n/vi: "Bulleted and numbered lists" (cả hai mục), "Delete spaces and tabs at beginning and end of paragraph", "Delete spaces and tabs at end and start of line", "URL Recognition", "Apply Styles", "Replace bullets with", "Remove blank paragraphs", "Ignore double spaces", "Replace Custom Styles". Đây là các mục liên quan trực tiếp đến danh sách.
  - Một dòng "Create table" tra được ra bản dịch thuộc ngữ cảnh dbaccess, không dùng được; đã loại khỏi kết luận.
- Chuỗi "AutoCorrect" = "Tự động sửa" (STR_AUTOCORRECT) và "AutoCorrect _To" = "Tự động sửa _thành" có sẵn.

## Ảnh

Thư mục: /home/office/plans/reports/assets/autocorrect-audit-261203/ (12 ảnh PNG, toàn bộ là Linux, LibreOffice stock). Chưa có ảnh Windows hay ảnh HST.

## Việc tiếp theo

1. Dựng hoặc lấy bản Linux rc 1.0.5 (từ nhánh rc/1.0.5-test hoặc feat/autocorrect-options-1.0.5) rồi chạy lại đúng kịch bản này với profile mới, để chốt bảng trên cho HST.
2. Chạy audit Windows trên HST5 khi khóa được nhả (kịch bản audit.ps1 đã sẵn trong scratchpad, cần kiểm lại trước khi chạy).
3. Dịch các nhãn còn thiếu trong l10n/vi (danh sách ở trên) trước khi agent tính năng làm việc với các nhãn đó.
4. Với tính năng Tự sửa kiểu Word: thêm nút/popup sau khi tự tạo danh sách và xử lý hoàn tác đúng như Word.

## Câu hỏi mở

1. Tính năng Tự sửa kiểu Word nhắm vào bản MSI nào của nhánh feat/autocorrect-options-1.0.5, và có đổi mặc định "Bulleted and numbered lists" từ tắt sang bật không? Đó là quyết định của chủ dự án.
2. Ai nhả khóa HST5 (debugger-scroll52)? Có cho phép dùng máy GUI khác để kiểm Windows không? HST3 có Excel của chủ dự án nên tránh.
3. Có cần kiểm ảnh chụp Word thật để đối chiếu nút AutoCorrect Options và hoàn tác không? Hiện chưa có ảnh Word.
