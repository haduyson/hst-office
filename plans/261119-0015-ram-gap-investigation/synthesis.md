# Đối chiếu hai báo cáo RAM (S0, 19/11/2026 01:15)

Nguồn: report-codex.md (Codex GPT-6.2 Astra), report-fable.md (Claude Fable). Hai bên làm độc lập, không đọc kết quả của nhau.

## Hai bên trùng khớp
1. Nguyên nhân lớn nhất có thể sửa nhanh: RichString tạm của bảng chuỗi dùng chung (SST) để lại lỗ hổng heap ~165–175 MB. Cả hai chứng minh bằng A/B tệp inline cùng dữ liệu (Codex 853→678, Fable 918→755 MB RSS Linux); heap sống không đổi; malloc_trim và MALLOC_ARENA_MAX không cứu được.
2. Bản vá giải phóng SST sớm (`hst-calc-xlsx-release-shared-strings`) không giảm RAM steady (khớp 822→823 MB HST4).
3. Phân rã giống nhau: chuỗi gốc 103, bản chữ hoa 85–89, bảng băm pool ~100, khối ô chuỗi 117, CellTextAttr 33, khối số 25 MB; định dạng/chiều cao hàng/undo ~0.
4. Bản chữ hoa tạo ngay khi intern: sửa rủi ro cao, không kịp 1.0.3.
5. Ô chuỗi 16 byte → 4 byte: thay đổi kiến trúc, không kịp.
6. Sàn của kiến trúc LibreOffice cho tệp này ~390–450 MB; không đạt ngang Excel (297) hay CHITUP (249) chỉ bằng vá.
7. Writer: chi phí do tạo và dàn mọi frame khi mở + SdrAllFillAttributesHelper riêng mỗi đoạn.

## Khác nhau
| Điểm | Codex | Fable | S0 chọn |
|---|---|---|---|
| Sửa SST kịp 1.0.3? | Không (rủi ro vừa) | Có điều kiện (0,5–1 ngày, nếu Windows cũng phân mảnh) | Đã giao large-file làm trong patch A (hst-calc-xlsx-sst-plain-strings), có công tắc tắt và bài kiểm so từng ô; gate 14:00 kèm đo WS HST4 |
| shrink_to_fit khối ô | Có thể chỉ chuyển sang arena rảnh | −39 MB private Windows, RSS ~0 | Giữ patch C; tiêu chí: WS/private HST4 + thời gian chèn 1.000 hàng |
| Bảng băm địa chỉ mở cho pool | Không nêu riêng | F3: −55–65 MB, 1–2 ngày, rủi ro vừa | Ứng viên 1.0.4/1.1 (không kịp kiểm đủ trước 18:00) |
| Writer helper nền mặc định | Có điều kiện (đã có patch + test) | W1 không kịp | Theo dõi patch đã có của large-docx; quyết theo kết quả kiểm |
| Nạp liblangtag khi mở Writer (~31 MB nền) | Ghi nhận 39,9 MB trên stack AutoCorrect | W2: −31 MB, 1 ngày | Ứng viên 1.0.4 |
| Python trong tiến trình (~21 MB) | — | F7 | Điều tra sau 1.0.3 |

## Còn thiếu
- WS HST4 cho Calc trống và tệp inline (đã giao tác tử benchmark): quyết định giá trị thật của sửa SST trên Windows.
- Số Word cho bộ docx.
- Đo hộp đen Excel/HST/CHITUP theo từng yếu tố (đã giao, theo quyết định chủ dự án 00:54).

## Cập nhật 01:55 — số Windows HST4 (1.0.3 base, steady)
| Đo | WS | Private |
|---|---|---|
| Calc trống | 180,8 MB | 132,8 MB |
| ketoan inline (không SST) | 660,5 MB (1 lượt hợp lệ) | 638,8 MB |
| ketoan có SST | 822 MB | 811 MB |
| Excel 2021 sổ trống | 102,3 MB | 84,9 MB |

Kết luận: phân mảnh SST có thật trên Windows (−162 MB WS), nên sửa SST (patch A của large-file) có giá trị ~160 MB trên Windows. Dữ liệu tài liệu riêng của HST (822 − 181) = 641 MB so với Excel (297 − 102) = 195 MB.
