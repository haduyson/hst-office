# Chữ đơn c, d, l, m, v, x trong tự tạo danh sách là chữ cái (HST Office 1.0.5)

Nhánh `feat/autolist-letter-paren-1.0.5`: đã đẩy commit `2c21eb1e` lên trên `401afbc6`, không force-push. Không gộp rc, không đổi VERSION, không build MSI. Worktree `/home/wt/autolist-letter-fix-105` đã xóa.

## Thay đổi

Tôi sửa trực tiếp `patches/libreoffice/hst-autocorrect-letter-list.patch`; patch vẫn nằm cuối `series` và phần mô tả đầu patch đã được cập nhật. Thay đổi lõi chỉ ở `SwAutoFormat::GetDigitLevel` (`sw/source/core/edit/autofmt.cxx`). Biến mới `bOneLetterLabel` đúng khi thỏa cả bốn điều kiện sau:
- đang bật tự tạo danh sách (`bSetNumRule`);
- đây là nhãn đầu tiên, trước đó chưa đọc số nào;
- chữ không phải `i`;
- ký tự kế tiếp không phải chữ.

Khi `bOneLetterLabel` đúng, các chữ c, d, l, m, v, x (thường hoặc hoa) đi theo nhánh chữ cái thay vì nhánh số La Mã. Nhánh chữ cái đã có từ patch trước đặt số bắt đầu theo chữ, ví dụ c=3.

Kết quả:
- "c) abc" + Enter cho ra c), rồi d), e). Trước đây kết quả là c), ci), cii).
- "i)", "I)" vẫn là số La Mã.
- Mọi nhãn nhiều chữ cái giữ nguyên như trước: "ii.", "iv)", "xii.", và cả "ci)" (vẫn là La Mã ci), cii), theo chốt của điều phối).
- Khi tắt Tự sửa (mặc định), mọi thứ chạy như upstream.

Phần đếm tiếp (d) sau c)) không cần mã riêng. BuildEnum tạo quy tắc đánh số kiểu chữ cái bắt đầu từ c, nên đoạn mới sau Enter tự nhận d).

## Test (CppUnit sw_core_doc)

- Test mới `testHstAutoLetterListFromCWhileTyping`: gõ "c) abc", Enter, "def", Enter cho ra c), d), e).
- `testHstAutoLetterListKinds` tăng từ 15 lên 30 ca:
  - c) d) l) m. v) x. và C) D. L) M) V. X), mỗi ca kiểm cả nhãn kế tiếp (d), e), m), n., w), y.…);
  - "(d)" cho ra (d), rồi (e);
  - "i)" cho ra i), ii) (so sánh không phân biệt hoa thường, vì Tự sửa có thể đổi i thành I);
  - "iv)" cho ra iv), v); "ci)" cho ra ci), cii);
  - các ca cũ ("ii.", "I)", "1.", e.g., ab)…) giữ nguyên.
- Tôi không đưa "(c)" vào test vì Tự sửa thay nó bằng ©.

## Kiểm tra

- Build-queue `q261204-102717-2b68` @ `2c21eb1e` (Linux, tăng dần `--modules sw`, vm103:1): **PASS** CppunitTest_sw_core_doc (282 s). Tôi đã kiểm `libtest_sw_core_doc.so` có chứa test mới. Toàn bộ series áp sạch.
- Python (`tests/unit`): test_patch_series_complete, test_license_policy, test_authored_lines, test_build_queue_patch_lint, test_apply_patches_check: 24 OK.
- Tôi gửi build sau khi job xlsx-progress xong. Lúc job chạy, một job sc khác (xlsx-speed, của phiên khác) cũng đang chạy trên vm103:2, do dispatcher kiểm soát mức tải.

## Ghi chú

- Nhãn "xii." 3 chữ có thể bị viết hoa đầu câu thành "Xii." (hành vi sẵn có, như "iii."), nên không có trong test.
- Chưa kiểm bằng UI thật hay MSI.

Status: DONE
