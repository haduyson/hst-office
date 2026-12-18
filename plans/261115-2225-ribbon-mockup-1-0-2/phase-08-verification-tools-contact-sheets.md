# Phase 8: công cụ kiểm theo hình mẫu và bảng ảnh so sánh

Người làm: Tester. Ước lượng: 6 giờ (không cần dựng: chỉ tests/, nên không được gửi build theo quy tắc ngân sách dựng). Phụ thuộc: không; dùng bản vá ghi số đo của P0
khi có. Bắt đầu ngay.

## Bối cảnh

- Kiểm thử hiện có: `tests/runtime/check-ribbon-home-fit.py` (88/88, kỳ vọng cũ: Phông chữ, Bảng tạm thành icon trước; nhãn chỉ ở 2400), `check-ribbon-labels.py`
  (chưa bắt nút ▾ chỉ còn icon > 40 px), `check-ribbon-layout.py --shots`, `ribbon_scorecard*.py`, `r1auto/ribbon_fit.py`, `windows-msaa-ribbon.ps1`.
- Số và ảnh hình mẫu: `plans/261115-2225-ribbon-mockup-1-0-2/reference/` (render bằng `render-mockup.py`, Chromium 1248, Noto Sans).

## Yêu cầu

1. `tests/runtime/ribbon-mockup-expected.json`: chép từ `reference/mockup-expected.json` (vectơ bậc 1100–1920 cho Writer Trang đầu/Chèn, hình học, banner, tooltip) cộng
   bất biến 4.3 của plan.
2. `tests/runtime/check-ribbon-mockup.py` (gtk3/Xvfb, AT-SPI + dòng `HST_RIBBON_WIDTHS` của P0):
   - `--states-only`: vectơ bậc từng nhóm so với kỳ vọng; đơn điệu (quét 1100→1920/10); chuỗi tối thiểu.
   - hình học: thân, 147 px, đường tên nhóm giữa thẻ/ứng dụng, đệm, vạch, ô phông/cỡ, số ô Kiểu, nút L/M/S (đo bằng AT-SPI extents + ảnh), nội dung trang ≤ 106;
   - banner 3 bề rộng; chế độ gọn (dải 80, banner 260 × 75, hàng lệnh, ribbon nổi, Esc); Tệp tin giữ banner; tooltip (vị trí, đậm, ≤ 300).
   - in bảng và ghi `results.json`; mã thoát 1 khi lỗi.
3. `tests/runtime/windows-ribbon-mockup.py` (chạy trên HST5/HST3 bằng `windows-own-session-task.ps1`, MSAA + PrintWindow, lớp nhập an toàn
   `fix/harness-no-blind-keys`): cùng các kiểm ở 100 % và 150 % (`windows_dpi.set_scale`), luôn trả 100 % trước khi nhả khóa.
4. `tests/runtime/ribbon_mockup_contact.py` (PIL): tấm ghép cho cổng cuối (plan mục 5) – ảnh hình mẫu, ảnh Linux, ảnh Windows cùng bề rộng, xếp dọc, nhãn,
   bảng số đo, khung đỏ chỗ lệch > dung sai.
5. Cập nhật kỳ vọng: `check-ribbon-home-fit.py` theo hành vi mới (nhãn giữ tới bậc S; MUST_SHOW theo vectơ 4.2), `check-ribbon-labels.py` bắt nút ▾ chỉ còn icon.
6. Unit `tests/unit/test_ribbon_mockup_expected.py`: JSON hợp lệ, vectơ đơn điệu, hàm so sánh của checker chạy trên dữ liệu giả lập.

## Tệp sở hữu

Mới: `tests/runtime/check-ribbon-mockup.py`, `ribbon_mockup_geometry.py`, `ribbon_mockup_contact.py`, `windows-ribbon-mockup.py`, `ribbon-mockup-expected.json`,
`tests/unit/test_ribbon_mockup_expected.py`. Sửa: `tests/runtime/check-ribbon-home-fit.py`, `tests/runtime/check-ribbon-labels.py`.
Mỗi tệp tác giả ≤ 199 dòng (`check-authored-lines.py`): tách helper.

## Bước

1. JSON + unit (1 h). 2. Checker Linux, chạy thử trên gói batch5 hiện tại để có "trước" (2 h). 3. Bản Windows (2 h, cần khóa console). 4. Tấm ghép (1 h).

## Kiểm

Chạy trên gói batch5 hiện tại phải ra **lỗi** đúng các khoảng cách đã biết (Kiểu ▾ ở 1920, thân > 106, ô phông 175…): đó là bằng chứng checker bắt được lệch.
Lưu `reports/p8-before/`.

## Rủi ro

- AT-SPI không trả extents của một số item toolbox: đo bằng ảnh (tìm vạch 1 px, dải tên) làm dự phòng.
- HST5/HST3 bận: xếp lượt qua điều phối; HST1 chỉ ngoài giờ kế toán.
