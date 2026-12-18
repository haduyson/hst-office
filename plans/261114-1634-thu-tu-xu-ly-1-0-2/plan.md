# Thứ tự xử lý 1.0.2: dễ trước, khó sau (14/11 16:40)

Mục đích: chốt việc gần xong trước để giảm số nhánh đang mở, giải phóng hàng đợi dựng, HST5 và người gộp.
Tài nguyên dùng chung theo thứ tự này: ưu tiên hàng đợi dựng (số lớn chạy trước), lượt HST5, lượt dựng gộp, gộp batch5.

## Mức 1: Dễ, gần xong (chỉ còn dựng gộp hoặc một kiểm tra ngắn); ưu tiên dựng 45
| Việc | Nhánh | Còn lại |
|---|---|---|
| Hai hàng nút PDF + đổi nhãn "Sửa tệp PDF" | fix/pdf-toolbar-balance | đổi nhãn, dựng gộp, gộp |
| Trang Tệp bị trống | fix/backstage-blank-pages | dựng gộp, gộp |
| Vẽ lại icon HST | fix/icon-stroke-weight | dựng gộp, unit test vcl, gộp |
| Nút ↘ đúng hộp thoại | fix/ribbon-launchers | dựng gộp 002, gộp |
| Trì hoãn hộp chào mừng | fix/welcome-deferred-modal | dựng gộp 002, gộp |
| Đặt làm mặc định | feat/set-as-default | thêm Thiết lập trang, gộp |
| macOS sập khi đóng tài liệu cuối | fix/macos-close-last-doc-crash | CI macOS, gộp |
| Hai hàng nút (Đơn/Thanh bên) | feat/toolbar-two-rows | sửa cửa sổ hẹp, dựng gộp |
| Trình chiếu pptx + hộp lỗi không có loa | fix/pptx-slideshow-compat | kiểm tra avmedia trên HST5 |

## Mức 2: Trung bình (đã rõ nguyên nhân, đang sửa); ưu tiên dựng 35
| Việc | Nhánh |
|---|---|
| Phím tắt/KeyTip (chuỗi Alt còn lỗi trên Windows) | feat/keytips |
| Treo khi đóng Writer (crash handler) | fix/close-autosave-crash |
| Bộ kiểu ảnh/bảng | feat/picture-table-styles |
| Tệp .txt 50 MB | fix/large-text-layout |
| Báo lỗi HSTO-000012 | fix/error-report-12 (nếu cần) |

## Mức 3: Khó (còn rủi ro, phụ thuộc nhau); ưu tiên dựng 30
| Việc | Nhánh | Phụ thuộc |
|---|---|---|
| Treo/sập clipboard gtk3, chớp thẻ | fix/er6-followups | sửa lỗi sập mới |
| Ribbon đồng bộ 4 ứng dụng + thanh truy cập nhanh | feat/ribbon-adaptive | làm mới bản vá trên batch5 |
| Trang In có xem trước | feat/backstage-print | sau ribbon-adaptive |
| Khôi phục khi mất điện/tắt máy | fix/close-autosave-crash | sau bản sửa treo |

## Lượt HST5
pptx (avmedia) → keytips (nếu cần chạy lại) → set-as-default → toolbar-two-rows → ribbon/QAT 100% và 150%.

## Gộp batch5
Theo đúng thứ tự mức 1 → 2 → 3. Riêng: backstage-blank-pages → ribbon-adaptive → backstage-print.
