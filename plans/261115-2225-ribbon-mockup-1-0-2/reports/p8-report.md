# P8: công cụ kiểm hình mẫu và parity (báo cáo)

Ngày: 15/11/2026. Nhánh `rm102/p8-verify-tools` từ `origin/rc/1.0.2-batch5` (080291a8), worktree `/home/wt-rm102-p8`. Commit `9c6d95f6`. Chưa push, chưa merge.

## Kết quả chính

- Công cụ kiểm hình mẫu cho Writer (Trang đầu và Chèn, 1100 đến 1920 px) đã chạy được trên gói batch5 đã dựng. Mốc "trước": **49 lỗi trên 70 kiểm**.
- Bộ kiểm parity dữ liệu (100 %, theo quy tắc chủ sở hữu) báo **56 dòng phím tắt chưa khớp** trên 211 dòng. Ctrl+F1 chưa khớp ở cả bốn ứng dụng.
- Bộ kiểm KeyTip và phím tắt có sẵn (`check-keytips-office-parity.py`, Linux) đạt 59/59. Con số này không phải là 100 % theo quy tắc, vì bộ đó không kiểm 56 dòng ở trên.
- **Chưa xong** so với phase 8: bản Windows, cập nhật `check-ribbon-home-fit.py` và `check-ribbon-labels.py`, tấm ghép từ ảnh thật, và kiểm parity runtime cho QAT, Ctrl+F1, hàng lệnh gọn và thanh nổi.

## Tệp trong commit

- `tests/runtime/check-ribbon-mockup.py`: driver AT-SPI cho Writer. Đo trạng thái L/M/S/C từng nhóm, thân nhóm, khoảng thẻ đến thanh thẻ tài liệu (147 px), banner theo công thức, ô phông 128 px và ô cỡ 46 px, và tùy chọn quét đơn điệu (`--sweep-step`).
- `tests/runtime/ribbon_mockup_geometry.py`: đo cây AT-SPI và phân loại nhóm (heuristic).
- `tests/runtime/ribbon_mockup_rules.py`: quy tắc thuần (so sánh vectơ, đơn điệu, công thức banner), không cần màn hình.
- `tests/runtime/ribbon-mockup-expected.json`: sao chép từ `reference/mockup-expected.json`.
- `tests/runtime/check-ribbon-parity-data.py`: kiểm 100 % cho `data/ribbon/shortcuts-office-parity.json`, không có danh sách ngoại lệ.
- `tests/runtime/ribbon_mockup_contact.py`: tấm ghép Pillow, nhãn và khung đỏ cho dòng lệch.
- `tests/unit/test_ribbon_mockup_expected.py`: 9 test, đạt.
- `tests/runtime/check-windows-quick-access.py`: QAT 6 nút (Mới, Mở, Lưu, Hoàn tác, Làm lại, In), phím vị trí Alt+4 (Hoàn tác) và Alt+5 (Làm lại). Điều phối đã duyệt việc sửa tệp này (ngoài danh sách phase 8 ban đầu).

Kiểm tra: `scripts/check-authored-lines.py` đạt (7 tệp). Unit test đạt. Cả hai tệp `ribbon_mockup_*` và `check-*` biên dịch.

## Mốc "trước" trên batch5 (gói 3f3a7555, cùng nội dung với 080291a8 trừ một dòng tài liệu)

Gói: `/data/hst-build-queue/out/q261115-214048-09db/HSTOffice_1.0.2_Linux_x86-64.deb`, đã kiểm SHA256 và giải nén vào `/data/hst-agents/rm102-p8/pkg`. Bằng chứng: `/home/office/plans/261115-2225-ribbon-mockup-1-0-2/reports/p8-before/`.

| Mục | Mốc "trước" |
|---|---|
| Vectơ bậc Writer (14 bề rộng × 2 thẻ, 1100 đến 1920) | lệch ở hầu hết bề rộng. Ví dụ 1485 Trang đầu: Chỉnh sửa M (mẫu L), Phông chữ S (mẫu L), Kiểu C (mẫu S) |
| Thân nhóm 106 px | 108 px ở Trang đầu, 111 đến 112 px ở Chèn |
| Khoảng thẻ đến thanh thẻ tài liệu 147 px | 169 px ở mọi bề rộng |
| Banner 1485 (269×78) | 266×76 |
| Banner 1920 (360×104) | 357×103 |
| Banner 1600 (theo công thức) | 290×83, mẫu 293×85 |
| Đơn điệu | Trang đầu đạt, Chèn lệch ở `hf` (S, M, S, M, M, M, M) |
| Parity phím tắt (dữ liệu) | 155/211 khớp; Writer 19, Sheets 16, Slides 14, Draw 7 dòng chưa khớp |
| Ctrl+F1 | "deviation" ở cả bốn ứng dụng: "no ribbon collapse yet (planned for 1.0.3)" |
| Parity KeyTip và phím tắt (runtime, Linux) | 59/59 đạt (không bao gồm 56 dòng trên) |
| `check-ribbon-labels.py` (chỉ Writer, chạy để tham khảo) | 20 kiểm, 6 lỗi (Trang đầu 1485 có "Cắt, Sao chép định dạng, Sao chép, Đậm" mất nhãn, Chèn 1485 có nhiều nhãn bị ẩn) |

Lưu ý về độ tin cậy: số đo nhóm (đặc biệt là M so với S) dựa trên heuristic chiều rộng nút. Vài kết quả đơn điệu (`hf` ở Chèn) có thể là nhiễu phân loại, không phải lỗi của ribbon. Thân Chèn đo 111 px, không phải 106. Chưa rõ đây là khác biệt thật hay do định nghĩa "đỉnh nhóm" của công cụ. Cần hiệu chuẩn sau P0 (số đo bề rộng thật).

## Chưa làm và lý do

1. **Bản Windows** (`windows-ribbon-mockup.py`): chưa viết. HST3 đang bị agent khác dùng console (smoke-102), và chưa kiểm khóa console HST5. Sẽ làm sau khi có khóa.
2. **Cập nhật `check-ribbon-home-fit.py` và `check-ribbon-labels.py`**: chưa sửa. Kỳ vọng mới (nhãn giữ tới bậc S, MUST_SHOW theo vectơ) phụ thuộc quyết định P1 và P7.
3. **Parity runtime cho QAT, Ctrl+F1, hàng lệnh gọn, thanh nổi**: chưa có kiểm trên GUI. Trong dữ liệu, Ctrl+F1 là "deviation" nên sẽ luôn lỗi cho đến khi P5 có thu gọn ribbon.
4. **Tấm ghép ảnh thật**: công cụ đã có, nhưng checker chưa lưu ảnh chụp để đưa vào. Đã thử tấm ghép từ ảnh mẫu.
5. **QAT 3 nút còn trong các tệp dùng chung**: `tests/runtime/quick_access_config.py` (`DEFAULTS`, đọc bởi `check-quick-access.py` trên Linux) và `tests/unit/test_ribbon_qat.py` (dòng 26 và 34) vẫn giả định 3 nút. Chưa sửa vì nằm ngoài danh sách được duyệt.

## Ghi chú vận hành

- Chạy trên Xvfb riêng `:281` dưới user `hstbuild`. Phải chạy dưới `hstbuild` (tự động khi chạy với root), vì khi chạy trực tiếp dưới root AT-SPI không đăng ký ứng dụng.
- Đã dừng Xvfb `:281`. Không còn tiến trình nào của tôi. Các `soffice.bin` khác trên máy thuộc agent khác và không bị đụng đến.
- Không gửi build, không dùng console Windows, không chạm `/home/office` ngoài thư mục báo cáo này.

## Trạng thái

Status: DONE_WITH_CONCERNS. Phần Linux (công cụ hình mẫu, parity dữ liệu, unit test, QAT Windows) đã xong và có mốc "trước". Bản Windows, cập nhật kỳ vọng hai checker cũ, và parity runtime cho QAT, Ctrl+F1, hàng lệnh gọn, thanh nổi chưa xong.

Commit: `9c6d95f6 test(ribbon): mockup vector checker, parity data gate and six-button QAT keys`.

## Câu hỏi chưa giải quyết

1. Thân Chèn đo 111 px, Trang đầu 108 px: cần xác nhận định nghĩa "đỉnh nhóm" của công cụ có khớp với hình mẫu hay không (cần P0).
2. Ai sở hữu `quick_access_config.py` và `test_ribbon_qat.py` để đổi QAT về 6 nút? Đề xuất: người làm P5.
3. Ctrl+F1 chưa có trong batch5 và ghi chú "planned for 1.0.3" trong dữ liệu parity mâu thuẫn với yêu cầu 100 % của chủ sở hữu. Cần điều phối quyết định: đưa Ctrl+F1 vào 1.0.2 (P5) hay ghi ngoại lệ có văn bản.
4. Có chấp nhận 56 dòng phím tắt lệch (đã ghi trong dữ liệu) làm ngoại lệ có văn bản, hay phải sửa hết trước cổng P10?
