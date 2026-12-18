# Thiết kế: kiểm soát tự đánh số / gạch đầu dòng và Tự sửa kiểu Word (HST Writer)

Nhánh: `feat/autocorrect-options-1.0.5` (từ `origin/rc/1.0.5-test`), worktree `/home/wt/autocorrect-opt`.
Patch mới cuối series, không sửa patch cũ. Thứ tự ưu tiên theo điều phối: (1) Ctrl+Z đúng như Word, (2) công tắc trên ribbon, (3) nút nổi nếu nhẹ.

## Hiện trạng (đọc mã lõi 26.8.3.1 + cây đã áp series của rc)

- Tự tạo danh sách khi gõ = `Writer/AutoFunction/Format/ByInput/ApplyNumbering/Enable`. Mặc định **false** ở schema gốc LibreOffice, HST không ghi đè: **trên rc tính năng này đang TẮT** (khớp với báo cáo tester). Word bật mặc định. Tôi **không đổi mặc định**; điều phối/chủ dự án quyết. Nếu muốn bật, chỉ cần đổi một dòng `<value>` trong Writer.xcs.
- "Tự định dạng khi nhập" (`.uno:OnlineAutoFormat`, ByInput/Enable) mặc định bật.
- Gõ "1. abc" rồi Enter: `SwWrtShell::SplitNode` ghi bước hoàn tác "Đoạn mới" riêng, sau đó `AutoFormatBySplitNode` ghi bước "Tự định dạng" riêng (`SwUndoId::AUTOFORMAT`). `SwEditShell::Undo` đã giữ nguyên con trỏ khi hoàn tác AUTOFORMAT/AUTOCORRECT. Theo mã, Ctrl+Z lần 1 bỏ danh sách và trả lại "1. abc" (cả chữ hoa đầu câu do tự sửa thêm vào), con trỏ ở dòng mới; Ctrl+Z lần 2 bỏ dòng mới. Đây đúng hành vi Word. Việc của (1) là **chứng minh bằng CppUnit** (gõ phím thật qua `SwEditWin::KeyInput`), chỉ sửa lõi nếu test chỉ ra lệch.

## (2) Công tắc trên ribbon — làm

- Lệnh mới `.uno:HstAutoListWhileTyping` (`FN_HST_AUTO_LIST_WHILE_TYPING = FN_FORMAT + 20`, kiểu SfxBoolItem, Toggle), cùng chỗ với `FN_AUTOFORMAT_AUTO` trong `textsh1.cxx`: đổi `SvxSwAutoFormatFlags::bSetNumRule` rồi `SvxAutoCorrCfg::SetModified()+Commit()` → lưu vào registry hồ sơ người dùng, giữ qua phiên. Trạng thái = cờ hiện tại, nên ô đánh dấu trong hộp thoại Tự sửa và công tắc luôn khớp.
- Ribbon Writer: **Xem lại ▸ Soát lỗi** (đúng chỗ Word để "Soát lỗi/Proofing") thêm nút menu cỡ M "Tự sửa" (biểu tượng `cmd/sc_autocorrectdlg.png` của bộ HST). Menu:
  - Tùy chọn tự sửa (`.uno:AutoCorrectDlg`)
  - Tự định dạng khi nhập (`.uno:OnlineAutoFormat`, có dấu tích)
  - Tự động tạo danh sách (`.uno:HstAutoListWhileTyping`, có dấu tích; gồm cả danh sách dấu đầu dòng và danh sách đánh số vì LibreOffice chỉ có một tùy chọn cho cả hai)
- Thêm cùng mục vào menu cổ điển Công cụ ▸ Tự động sửa; nhãn, mô tả tooltip, KeyTip, FeatureSearch.xcu; `ribbon-v3-later.json` ghi thay đổi đã duyệt sau bản khóa v3 (bộ kiểm cây thêm loại `items_append`).
- Thuật ngữ theo Word tiếng Việt: "Tự sửa", "Tùy chọn Tự sửa", "Tự định dạng khi nhập", "Danh sách dấu đầu dòng/đánh số tự động".

## (3) Nút nổi "Tùy chọn Tự sửa" — để sau, không chặn bản phát hành

Không cần sửa vcl. Cần một cửa sổ con mới trong `sw/source/uibase/docvw` (theo mẫu nút "+" đầu/chân trang, SwFrameMenuButtonBase), SwEditWin hiện nó sau khi AutoFormatBySplitNode tạo danh sách, ẩn khi gõ phím/nhấp chỗ khác, cuộn, đổi tài liệu. Menu: Hoàn tác đánh số tự động (Undo nếu bước cuối vẫn là AUTOFORMAT), Ngừng tự tạo danh sách (tắt lệnh ở mục 2), Điều khiển tùy chọn Tự sửa (mở hộp thoại). Ước tính 300–400 dòng sw + test + a11y; rủi ro vẽ/tiêu điểm trên 3 hệ điều hành. Đề xuất: (1)+(2) vào 1.0.5, nút nổi làm patch riêng sau khi (1)+(2) đạt, điều phối quyết có gộp hay không.

## Kiểm

- CppUnit (sw core doc test, thêm vào tệp test có sẵn): "1. abc"+Enter → đoạn 1 có danh sách, chữ "abc"; Ctrl+Z (`.uno:Undo`) → đoạn 1 "1. abc" không danh sách, con trỏ ở đoạn 2 không chọn gì; Ctrl+Z nữa → một đoạn; tắt lệnh mới → không tạo danh sách; trạng thái lệnh và cờ cấu hình đổi theo; "- abc" tương tự.
- Python: kiểm cây ribbon v3, KeyTip, tooltip, FeatureSearch, gla11y (đụng .ui).
- Build Linux + MSI qua build-queue; ảnh thật HST5 100/125/150 % qua console_lock.

## Câu hỏi cho điều phối

1. Có bật mặc định "Tự động tạo danh sách" như Word không? (hiện tắt ở rc; tôi giữ nguyên)
