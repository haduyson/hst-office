# Vì sao HST Office giữ nhiều RAM hơn Excel và CHITUP khi mở tệp — báo cáo của Fable (19/11/2026)

> S0 lưu nguyên văn từ hand-back của tác tử Fable (a21e9e9ff6f387d67), vì công cụ Write của tác tử bị chặn. Fable chưa đọc report-codex.md. Mọi số đo là Linux (Xvfb, VCL gen, gói b061 = 1.0.3 base). Công cụ: `/data/hst-agents/ram-gap-fable/tools/`, kết quả: `/data/hst-agents/ram-gap-fable/runs/<nhãn>/`.

## 0. Kết luận
- Khoảng 820 MB sau khi mở ketoan-50 gồm: nền tiến trình (~250 MB RSS Linux), dữ liệu sống của tài liệu (~495 MB heap) và **lỗ hổng phân mảnh do import để lại (~168 MB)**.
- Phân mảnh được chứng minh bằng A/B: cùng dữ liệu, chuỗi inline (không có `sharedStrings.xml`) cho RSS 755 MB thay vì 918 MB, heap sống gần như bằng nhau.
- Bản vá `hst-calc-xlsx-release-shared-strings` không giảm RAM steady: giải phóng sớm hơn nhưng lỗ hổng vẫn nằm xen giữa các chuỗi sống (khớp số 822 → 823 MB).
- Mỗi chuỗi được giữ bốn lớp: UTF-16 gốc, bản chữ hoa, hai nút bảng băm, 16 byte mỗi ô.
- Không bản vá nào kịp 1.0.3 đưa HST về ngang Excel. Tốt nhất trong 1.0.3 là ~−165 MB (F1), nếu Windows cũng phân mảnh như Linux.

## 1. Số đo gốc

| Lần chạy | RSS | Anon | File | malloc hệ thống | Trống trong heap |
|---|---|---|---|---|---|
| Calc trống (`empty-calc`) | 253 MB | 95 | 158 | 72 | 5,6 |
| ketoan-50 (`ketoan-gui`, `ketoan-trim`) | 918–920 | 748–750 | 170 | 712 + 23 mmap | 174–176 |
| ketoan-50 inline (`ketoan-inline`) | 755 | 584 | 171 | 480 + 95 mmap | 20 |
| Writer trống | 298 | 143 | 155 | 119 | 12 |
| docx-report-1000p | 428 | 260 | 167 | 228 | 12 |
| docx-text-2mb | 782 | 615 | 167 | 573 | 20 |

- ketoan-50: `VmHWM` = `VmRSS`; bộ nhớ giải phóng cuối import không trả cho hệ điều hành.
- `malloc_trim(0)` chỉ trả 15/174 MB; còn lại là 1,12 triệu mảnh nhỏ trong các trang còn dữ liệu sống.
- heaptrack: heap sống steady 537,8 MB, đỉnh 683,8 MB, 4,36 triệu khối.

## 2. Phân rã RAM steady của ketoan-50
Fixture: 379.952 hàng × 20 cột; 5.319.321 ô chuỗi, 2,28 triệu ô số, 1 công thức; 1.156.302 chuỗi duy nhất, dài TB 39,6 đơn vị UTF-16.

| Nhóm | MB |
|---|---|
| Nền: trang từ tệp (thư viện) | 158–170 |
| Nền: anon (heap sống 67) | 95 |
| **Lỗ hổng phân mảnh sau import** | **168** |
| Khối ô chuỗi (mdds, 16 byte/ô; cần thật 85) | 117 |
| Văn bản chuỗi gốc UTF-16 | 103 |
| Bảng băm `SharedStringPool` | 97–100 |
| Bản chữ hoa | 85 |
| `CellTextAttr` (4 byte/ô) | 33 |
| Khối ô số (cần thật 18) | 25 |
| Thuộc tính, pattern, broadcaster | ~3 |
| Chiều cao hàng, undo, lớp vẽ | < 0,2 |
| Bộ đệm hiển thị, glyph | 4 |

Kiểm tra chéo: dữ liệu 463 MB byte yêu cầu, cộng đầu khối malloc ≈ 495 MB, khớp `malloc_info` (561 − 67). Dư dung lượng vector (~39 MB) phần lớn không vào RSS (trang chưa ghi), nhưng tính vào private bytes Windows (suy luận). Nền có ~21 MB heap Python trong tiến trình.

## 3. Nguyên nhân gốc theo byte (nguồn 26.8.3.1 nguyên bản)
1. **RichString tạm của SST — 168 MB.** `sc/source/filter/oox/sharedstringsbuffer.cxx:29-34` tạo `make_shared<RichString>` cho mỗi `<si>`, kể cả chuỗi thuần; mỗi chuỗi 80 B đối tượng + 32 B vector portion, xen kẽ văn bản sống. 144 B × 1,156 triệu ≈ 166 MB. Bản vá HST chỉ đổi thời điểm giải phóng.
2. **Ô chuỗi 16 byte — 117 MB.** `include/svl/sharedstring.hxx:22-23` hai con trỏ; vector gấp đôi dung lượng (524.288 cho 379.952 hàng).
3. **Bảng băm nút rời — ~100 MB.** `svl/source/misc/sharedstringpool.cxx:61`; 1.924.229 nút × 40 B + bucket 23,5 MB.
4. **Bản chữ hoa khi intern — 85 MB.** `sharedstringpool.cxx:91-113`; 66 % chuỗi khác bản hoa; chỉ đọc khi lọc/sắp xếp/tra cứu/so sánh (23 chỗ gọi `getDataIgnoreCase` trong `sc/source/core`).
5. **UTF-16, mỗi chuỗi một khối — 103 MB** (UTF-8 ~56 MB).
6. **`CellTextAttr` cho mọi ô — 33 MB.** `documentimport.cxx:756-757`.
7. **Dư dung lượng vector — ~39 MB commit.** `ScDocumentImport::finalize()` không shrink.
8. **Nền:** Python trong tiến trình 21 MB; Writer thêm ~31 MB do `SvxAutoCorrCfg` gọi `LanguageTag::isValidBcp47` nạp liblangtag.

## 4. Docx
docx-text-50mb không đo được trên máy chủ (2.352.935 đoạn; bản 10 MB đã quá giờ ở loạt base).

| Tệp | Đoạn / ô bảng | RSS | Anon thêm | Heap sống thêm |
|---|---|---|---|---|
| docx-report-1000p | 18.520 / 11.882 | 428 | 117 | 109 |
| docx-text-2mb | 93.963 / 70.920 | 782 | 472 | 446 |

- docx-text-2mb: 4,75 KB/đoạn; layout 244 MB (2,6 KB/đoạn, cận dưới), model 147 MB (1,56 KB/đoạn).
- Phân mảnh không phải vấn đề của Writer (12–20 MB trống).
- Nguyên nhân: mọi frame tạo và dàn ngay khi mở; `SdrAllFillAttributesHelper` riêng mỗi đoạn 61,6 MB (`ndtxt.cxx:5814-5828`); định dạng riêng mỗi ô bảng 24 MB.

## 5. Đề xuất sửa (MB cho ketoan-50, RSS Linux)

| # | Sửa | MB | Rủi ro | Công | Kịp 1.0.3? |
|---|---|---|---|---|---|
| F1 | Chuỗi thuần SST: giữ OUString, bỏ RichString khi đóng `</si>` | −165 RSS (A/B), đỉnh −130 | Thấp–vừa, chỉ import xlsx/xlsb | 0,5–1 ngày | Có điều kiện: A/B Windows |
| F2 | `shrink_to_fit` khối ô trong finalize | −39 private Windows; RSS ~0 | Thấp | 2 giờ | Kịp, giá trị nhỏ |
| F3 | Bảng băm địa chỉ mở cho pool | −55 đến −65 | Vừa | 1–2 ngày | Không |
| F4 | Bản chữ hoa tạo khi cần | −85 chuỗi, −50 bảng băm | Vừa–cao | 1–2 tuần | Không |
| F5 | Ô chuỗi 4–8 byte | −43 đến −64 | Cao | Nhiều tuần | Không |
| F6 | `CellTextAttr` chỉ lưu khi khác mặc định | −30 | Vừa | 3–5 ngày | Không |
| F7 | Python khởi động khi cần | −21 nền | Vừa | Chưa rõ | Không |
| W1 | Helper rỗng dùng chung cho đoạn không nền | −62 MB ở docx-text-2mb | Thấp–vừa | 1 ngày | Không |
| W2 | Không nạp liblangtag khi khởi động Writer | −31 nền | Thấp–vừa | 1 ngày | Không |
| W3 | Frame theo nhu cầu | phần lớn 2,6 KB/đoạn | Cao | Nhiều tháng | Không |

F1 phải giữ phép thử "thuần" của `RichString::extractPlainString` (`richstring.cxx:363-377`): font ô và ký tự xuống dòng.

## 6. Khoảng cách còn lại (Linux RSS)
| Sau khi áp | RSS |
|---|---|
| Hiện tại | 918 (đo) |
| F1 | 755 (đo gián tiếp) |
| F1 + F3 | ~695 |
| F1 + F3 + F4 | ~575 |
| + F5, F6, chuỗi gọn | ~450 (đổi kiến trúc) |

F1+F3+F4 đóng ~55 % khoảng cách tới Excel. Sàn thực tế của kiến trúc này ~350–450 MB cho tệp này, vẫn trên Excel (297) và CHITUP (249).

## 7. Câu hỏi mở
1. Heap Windows có giữ lỗ hổng như glibc không? (đo tệp inline trên HST4 — đang chờ tác tử benchmark)
2. Nền HST Windows với bảng tính trống?
3. Ai khởi động Python trong tiến trình lúc mở Calc, có hoãn được không?
4. Số Word cho bộ docx.
5. Chưa đo bản có các bản vá large-file 1–4.

## Ghi chú vận hành
- Tệp khóa `.~lock.xlsx-ketoan-50mb.xlsx#` lọt vào `/data/hst-agents/bench-103/fx/` khoảng 00:20–00:27 rồi được xóa.
- Không còn tiến trình nào của Fable; scratch 1,7 GB.

## Bổ sung của Fable sau số HST4 (01:55) — trả lời câu hỏi mở 1 và 2
- Heap Windows giữ lỗ hổng giống glibc: tệp inline thấp hơn 161 MB WS / 172 MB private (Linux 164 MB RSS). F1 đáng làm trên Windows, ước 822 → ~660 MB (mới 1 lượt hợp lệ, chờ 2 lượt nữa).
- Tách 822 MB Windows: nền 181, phân mảnh SST ~161, dữ liệu sống ~480 MB (khớp 495 MB heap Linux).
- Nền HST cao hơn Excel ~78 MB WS (181 vs 102). Sau F1 còn ~660 vs 297; phần lớn chênh lệch là dữ liệu sống (F3–F6, kiến trúc), không phải nền.
- Điều kiện của F1 cho 1.0.3 đã được đáp ứng về số đo; còn lại là thời gian và slot build.
