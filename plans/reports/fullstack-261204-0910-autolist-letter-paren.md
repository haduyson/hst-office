# Tự tạo danh sách chữ cái "a) abc" + Enter (HST Office 1.0.5)

Nhánh `feat/autolist-letter-paren-1.0.5` (từ `origin/rc/1.0.5-test` @ a36fab3f), đã đẩy, head `401afbc6`. Không gộp rc, không đổi VERSION. Worktree `/home/wt/autolist-letter-105` đã xóa.

## Kết quả

- Patch mới `patches/libreoffice/hst-autocorrect-letter-list.patch`, nối cuối `series` (sau `hst-autocorrect-options-button.patch`). Không sửa patch cũ. Gỡ độc lập được: bỏ dòng trong series là xong, không patch nào khác phụ thuộc vào nó.
- Lõi: chỉ `sw/source/core/edit/autofmt.cxx`, hàm `SwAutoFormat::GetDigitLevel` (+12/−2 dòng). Không đụng `edtwin.cxx`, nút nổi hay phím tắt, nên không chồng với nhánh `feat/autocorrect-options-keyboard-1.0.5`.
- Mặc định giữ nguyên: ApplyNumbering=false. Chữ cái chỉ được nhận làm nhãn khi `bSetNumRule` đang bật (công tắc ribbon "Tự sửa"). Khi tắt, mọi thứ chạy như trước, kể cả "Công cụ ▸ Tự động sửa ▸ Áp dụng".

## Nguyên nhân và cách sửa

Upstream có sẵn nhánh mã cho chữ cái trong `GetDigitLevel` nhưng nó luôn `return USHRT_MAX` (chú thích "allow characters only if they appear once", không bao giờ chạy tới). Vì vậy "a)", "a.", "A)", "A." và "(a)" không thành danh sách. Số La Mã (i, v, x, l, c, d, m) đi theo nhánh riêng nên vẫn hoạt động.

Bản sửa nhận đúng **một** chữ Latin a–z/A–Z làm nhãn đầu tiên và đặt số bắt đầu theo chữ đó (a=1, b=2…). `BuildEnum` vốn đã dùng kiểu `SVX_NUM_CHARS_LOWER/UPPER_LETTER` cùng tiền tố và hậu tố đã đọc được. Các trường hợp sau vẫn là chữ thường:
- hai chữ, ví dụ "ab)";
- chữ đứng sau một nhãn khác, ví dụ "e.g.", "P.S.", "1.a)";
- chữ ngoài a–z, ví dụ "đ)".

## Đối chiếu kiểu Word

Tôi không có Word để chạy thử. Tài liệu Microsoft hiện hành chỉ xác nhận "1." và "1"+Tab. Nguồn cũ hơn (Dummies cho Word 2016, BetterSolutions) liệt kê thêm chữ cái, số La Mã và số trong ngoặc.

| Kiểu | LibreOffice trước | Sau patch |
|---|---|---|
| "1." "1)" "(1)" | có | có, không đổi (đã test) |
| "-" "*" | có | không đổi (test cũ) |
| "i." "I." "I)" "ii." | có (La Mã) | không đổi (đã test "ii.", "I)") |
| "a." "a)" "A." "A)" "(a)" "b)" | **không** | **có** (đã test) |

## Test

- CppUnit trong `sw/qa/core/doc/doc.cxx`, chèn ngay sau `testHstAutoBulletUndoKeepsTypedText` (không chèn ở cuối tệp, để tránh xung đột với patch phím tắt đang thêm test ở cuối). Test dùng lại `lcl_typeIntoEditWin` và `AutoListWhileTypingGuard` của patch list-undo. Phím được gõ thật qua `SwEditWin::KeyInput`.
  - `testHstAutoLetterListWhileTyping`: gõ "a) abc", Enter, "def", Enter cho ra nhãn a), b), c).
  - `testHstAutoLetterListUndoKeepsTypedText`: sau khi danh sách được tạo, nút nổi "Tùy chọn tự sửa" hiện ra (loại đánh số, không phải dấu đầu dòng). Ctrl+Z lần 1 trả lại "a) abc", bỏ danh sách, con trỏ ở dòng mới, không có vùng chọn. Ctrl+Z lần 2 bỏ dòng mới.
  - `testHstAutoLetterListKinds`: 15 ca, gồm các kiểu chữ cái mới, các kiểu cũ vẫn giữ (1. 1) (1) ii. I)) và các ca phải giữ là chữ (e.g., P.S., ab), 1.a), đ)).
  - `testHstAutoLetterListOnlyWhenListsAreMade`: khi công tắc tắt (mặc định), "a) abc" vẫn là chữ.
- Build-queue Linux, mỗi lần chỉ một job:
  - `q261204-091939-8ebb`: toàn bộ series áp sạch. 59 test chạy, 2 hỏng, đều do kỳ vọng của test sai, không phải lỗi lõi: "abc" được viết hoa thành "Abc" như với "1. abc", và "iii." bị viết hoa đầu câu thành "Iii." nên không còn là số La Mã (hành vi sẵn có). Tôi đã sửa test.
  - `q261204-094508-89a9` @ 401afbc6: **PASS** CppunitTest_sw_core_doc (220 s).
- Python (`tests/unit`): test_patch_series_complete, test_license_policy, test_authored_lines, test_build_queue_patch_lint, test_apply_patches_check: 24 test OK.
- Không build MSI. Chưa kiểm bằng giao diện thật trên Windows hay Linux.

## Ghi chú hành vi

- Sau khi danh sách được tạo, chữ đầu mục được viết hoa ("a) abc" cho ra mục "a) Abc"). Ca "1. abc" sẵn có cũng vậy, do tùy chọn "Viết hoa chữ cái đầu câu".
- Khi bật "danh sách sau dấu cách", "a) " cộng dấu cách nhiều khả năng cũng tạo danh sách, vì đi qua cùng hàm, nhưng chưa có test.

Status: DONE_WITH_CONCERNS
Summary: "a) abc"/"a."/"A)"/"A."/"(a)" + Enter tạo danh sách chữ cái khi công tắc Tự sửa bật; Ctrl+Z trả lại chữ đã gõ, nút nổi hiện ra; CppunitTest_sw_core_doc PASS trên Linux.
Concerns: chưa kiểm UI thật và MSI (để lượt build chung); hành vi Word cho chữ c/d/v/x/l/m đơn lẻ chưa đối chiếu được.

## Câu hỏi còn mở

1. Chữ đơn lẻ c, d, l, m, v, x hiện vẫn được hiểu là số La Mã như upstream. Ví dụ "c) abc" cho ra danh sách La Mã 100, nên mục kế tiếp là "ci)" chứ không phải "d)". Tôi không đổi vì yêu cầu là không làm hỏng kiểu đã có. Có muốn coi các chữ này là chữ cái (chỉ "i"/"I" là La Mã) như ý định ghi trong chú thích upstream không? Nên kiểm lại trên Word thật trước khi quyết.
2. Có cần chụp ảnh đối chiếu Word thật cho các kiểu "a)", "A.", "(a)", "c)" không?
