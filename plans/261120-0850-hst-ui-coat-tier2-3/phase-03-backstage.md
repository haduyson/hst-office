# Phase 03 — Tab Tệp (backstage)

Executor: **Claude worker** — backstage có 13 patch HST, panel In nhúng `hstprintjobpanel` của vcl, có lỗi sẵn ở 125 %.
Phụ thuộc: 01. Ước lượng: 2,5 ngày.

## Bối cảnh
- Mã: `sfx2/source/backstage/hstbackstagewindow.cxx|hxx` (vẽ cột trái, trang), `hstbackstage.cxx`, `hstbackstagedata.*`, `hstbackstageprint*.cxx`, `sfx2/uiconfig/ui/hstbackstage.ui`, panel In `include/vcl/hstprintjobpanel.hxx` + `vcl/source/gdi/print3.cxx`.
- Màu đang viết cứng trong patch (ví dụ `Color(0x1d,0x24,0x33)`, `Color(0xcf,0xd6,0xe0)`, `COL_WHITE` ×7) — thay bằng token.
- Lỗi có sẵn (skin-103, xảy ra cả khi `HST_UI_COAT=0`): ở 125 % trong cửa sổ rộng 1042 px panel In bị cắt bên phải (nút "Quay lại", dòng trạng thái).
- Ngôn ngữ đích: cột điều hướng như Trang chủ v2 (`DrawSidePanel`, `DrawPill`, mục cao 40 px), trang nội dung dùng `DrawCard`.

## Yêu cầu
- Cột trái: nền `DrawSidePanel`, mục chọn `DrawPill`, vòng focus `DrawFocusRing`; biểu tượng mục từ phase 08 (tạm dùng biểu tượng hiện có nếu 08 chưa xong).
- Trang Mới/Mở/Gần đây/Thông tin/Lưu/In/Xuất: tiêu đề `type::Title`, khối nội dung dạng thẻ; danh sách tệp dùng hover hàng `radius::Row`.
- Sửa cắt panel In ở 125 %/1042 px bằng bố cục (co giãn/cuộn), không đổi chức năng.
- Không màu viết cứng còn lại trong mã backstage (test grep).

## Tệp sở hữu
- `sfx2/source/backstage/*`, `sfx2/inc/backstage/*`, `sfx2/uiconfig/ui/hstbackstage.ui`
- `include/vcl/hstprintjobpanel.hxx`, `vcl/source/gdi/print3.cxx` (chỉ phần panel HST), `vcl/uiconfig/ui/` tệp panel In HST nếu có
- `vcl/source/hst/coat/css/backstage.cxx`
- Test: `sfx2/qa/cppunit/hstbackstagecoat.cxx` + makefile mới; mở rộng `tests/runtime/check-backstage*.py`, `backstage_visual.py`
- Patch: `patches/libreoffice/hst-ui-coat-backstage.patch`
- Không đụng: `vcl/uiconfig/ui/printdialog.ui` (phase 14), Start Center (`sfx2/source/startcenter/*`).

## Các bước
1. Lập bảng mọi chỗ vẽ và màu viết cứng (file:line).
2. Test đỏ: không màu viết cứng; mục chọn là pill token; panel In vừa 1042 px ở 125 % (nút Quay lại thấy trọn); thứ tự Tab và tên accessible không đổi.
3. Cài đặt; `gla11y` cho `hstbackstage.ui`.
4. Ảnh: mỗi trang backstage, Writer và Sheets, sáng/tối × 100/125 %, Linux/Windows; trang In ở 1042 px.

## Kiểm tra
- `check-backstage.py`, `check-backstage-flows.py`, `check-backstage-print.py`, `check-backstage-print-margins.py` đạt.
- gla11y sạch; đi bằng bàn phím hết các mục.
- Mở backstage (thời gian từ bấm Tệp đến vẽ xong) ≤ +2 % trên HST1.

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Lỗi "đóng tài liệu sau .uno:Print làm office thoát" che kết quả kiểm | Trung bình × Trung bình | Không thuộc phase; harness tránh close ngay sau Print; ghi báo cáo |
| Đổi bố cục panel In làm hỏng lề in (check-backstage-print-margins) | Thấp × Cao | Chỉ đổi khung chứa; test lề chạy mỗi commit |

## Hoàn tác
`FrameCoat/Backstage=false` (màu cũ được giữ làm nhánh dự phòng); revert patch.

## Ghi chú từ phase 10 (S0, 20/11 12:15)
- hstbackstage.ui: 9 cặp nút điều hướng sát nhau 0 px; phase này đặt spacing ≥ 4 px (hoặc ngoại lệ có lý do) để test_spacing xanh.
