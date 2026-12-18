# Pha 08 — Sau v1: trang, gộp/tách, mật khẩu, chú thích, biểu mẫu, PDF/A, LTV (tháng 9–14)

## Bối cảnh
- Pha này làm sau khi v1 đã phát hành.
- Các tính năng đã được xếp mốc ở `plan.md`.
- Mỗi tính năng đều sửa tệp, nên cùng tuân theo nguyên tắc chung của pha:
  - ghi ra bản sao hoặc hỏi trước khi ghi đè;
  - nếu tệp có chữ ký, cảnh báo rằng chữ ký sẽ mất hoặc trở thành "có thay đổi sau khi ký".

## Yêu cầu theo mốc
| Mốc | Tính năng | Ghi chú kỹ thuật | Đạt khi |
|---|---|---|---|
| v1.1 | Xoay, xóa, sắp lại trang (kéo thả ảnh thu nhỏ) | Ghi lại toàn bộ tệp, không ghi gia tăng. Thêm cảnh báo khi tệp có chữ ký | Kết quả mở được trong Adobe; số trang và hướng trang đúng |
| v1.1 | Gộp và tách tệp | Bản đầu dùng `lopdf`. Gộp cây trang, giữ phông và ảnh, bỏ trùng tài nguyên | Gộp 10 tệp bộ vàng mà không lỗi; trang khác ảnh dưới ngưỡng |
| v1.1 | Đặt hoặc gỡ mật khẩu | AES-256 (R6). Ô mật khẩu qua ma trận bộ gõ | Adobe mở được bằng mật khẩu; đặt quyền /P đúng |
| v1.2 | Chú thích: tô sáng, gạch chân, gạch ngang, ghi chú, chữ tự do | Bản sửa gia tăng, giữ chữ ký trước ở trạng thái "có thay đổi được phép" nếu DocMDP cho phép | Adobe hiện đúng; bộ gõ đạt trên hộp chữ nhiều dòng |
| v1.2 | Điền biểu mẫu AcroForm (chữ, hộp chọn, danh sách) | Không làm XFA | Mẫu NĐ30 có trường điền được và lưu lại được |
| v1.2 | Kiểm PDF/A (báo cáo) | Kiểm theo ISO 19005 phần 1–4 (danh sách luật tự viết từ chuẩn). Không dùng veraPDF trong bộ cài vì đó là GPL/MPL; chỉ dùng làm công cụ đối chiếu trên CI | Kết luận khớp veraPDF trên bộ mẫu PDF/A |
| v1.2 | Ký LTV (B-LT, B-LTA): DSS, VRI, OCSP/CRL, dấu thời gian tài liệu | Cần mạng. Hỏi trước khi tải | Adobe báo "LTV enabled" |
| sau v1.2 | Xuất PDF/A từ ảnh hoặc tệp quét; so sánh hai bản | `krilla` (hỗ trợ PDF/A) | Theo mốc cụ thể khi lên kế hoạch |

## Crate và quyền sở hữu
- `hst-pdf-edit`: crate mới cho trang, gộp và mật khẩu.
- `hst-pdf-annot`, `hst-pdf-forms`, `hst-pdfa-check`: mỗi crate một chủ.
- `hst-pdf-sign` thêm LTV, do chủ cũ (người của pha 05) làm.
- Có thể làm song song từng tính năng, vì chúng ở crate khác nhau. Riêng `apps/hst-pdf/src/<tính năng>` thì mỗi tính năng một thư mục.

## Các bước
Mỗi tính năng có một vòng riêng gồm:
1. đặc tả clean-room (nếu có hành vi tham chiếu từ HST Office);
2. cài đặt;
3. test trên bộ vàng;
4. phát hành theo kênh beta trước.

## Kiểm tra
- Visual diff trước và sau khi thao tác.
- Mở lại trong Adobe, `pdfsig`, pyHanko.
- Ma trận bộ gõ cho mọi ô nhập mới.
- Luật ribbon v3 cho thẻ mới "Công cụ PDF".

## Rủi ro
| Rủi ro | Khả năng × tác động | Giảm thiểu |
|---|---|---|
| Gộp hoặc tách làm hỏng tài nguyên dùng chung | Trung bình × Trung bình | Test trên bộ vàng; luôn ghi ra tệp mới |
| Chú thích làm chữ ký trước thành "không hợp lệ" | Trung bình × Cao | Kiểm DocMDP trước khi cho thêm chú thích; cảnh báo người dùng |

## Quay lui
Mỗi tính năng có cờ riêng và có thể tắt qua bản cập nhật. Tệp gốc của người dùng không bị ghi đè nếu họ chưa đồng ý.
