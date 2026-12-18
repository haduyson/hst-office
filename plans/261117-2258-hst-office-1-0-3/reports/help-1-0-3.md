# Hướng dẫn sử dụng 1.0.3: báo cáo

Thời điểm: 23:17 21/11/2026 (Asia/Saigon). Nhánh `docs/help-1.0.3` (đã push; main KHÔNG đụng tới).

## Commit trên nhánh

| Commit | Nội dung |
|---|---|
| `f5baa459` docs(help): … | Nguồn hướng dẫn `extensions/hst-vietnamese-tools/help/` |
| `7834c057` feat(website): rebuild /huong-dan/ … | Kết quả `sync-help.py --ref docs/help-1.0.3 --version 1.0.3` |
| `997ee6f4` merge origin/main | main đã đi tiếp (c0a6c864), merge sạch, không xung đột |
| `c72c03b9` feat(website): guide pages load the current site stylesheet | Chạy lại sync-help sau merge: `style.css?v=41` → `?v=43` như main |

Không force-push (bị chặn) nên dùng merge thay rebase.

## Trang hướng dẫn đã thêm / sửa

Mới:
- `tro-ly-ai.html` (Công cụ HST): vị trí (Phần mở rộng ▸ nhóm Trợ lý AI; menu HST ▸ Trợ lý AI), bật và chọn nhà cung cấp tại Công cụ ▸ Tùy chọn ▸ HST Office ▸ Trợ lý AI, nơi cất khóa (kho mật khẩu của hệ điều hành), gửi gì/khi nào (chỉ khi bấm Gửi, Xem nội dung sẽ gửi), Hỗ trợ viết, Hỏi cách dùng, Viết công thức từ mô tả, Giải thích công thức, lỗi thường gặp. Có câu đã chốt "Sử dụng API riêng của người dùng"; không có "tắt mặc định". Ảnh: `ai-cai-dat.png`, `ai-viet-cong-thuc.png`.
- `cong-thuc-toan.html` (Văn bản): Công thức mới / Ctrl+Alt+Q (macOS ⌘+Option+Q), Mẫu công thức, phím kiểu MathType trong trình soạn, Chuyển TeX ⇄ công thức (Alt+\, macOS dùng nút), HST Công thức cho MathType (thanh gợi ý, Chuyển công thức, nhấp đúp, tự chuyển khi mở, cảnh báo khi lưu .doc). Ảnh: `van-ban-tex-cong-thuc.png`.

Sửa:
- `bang-tinh-co-ban.html`: Tự điền nhanh (Ctrl+E, Dữ liệu ▸ Công cụ dữ liệu ▸ Tự điền nhanh), bảng tự mở rộng + cột tính toán (Thiết kế bảng ▸ Tùy chọn bảng). Ảnh `calc-tu-dien-nhanh.png`, `calc-bang-tu-gian.png`.
- `bang-tinh-cong-thuc.html`: mảng động tự tràn, `#SPILL!`, `A1#`. Ảnh `calc-mang-dong.png`.
- `giao-dien.html`: lớp áo giao diện (một đoạn), Tùy chỉnh ribbon (thẻ/nhóm Của tôi, ẩn, thứ tự, đặt lại, Xuất…/Nhập…), thẻ Sử dụng gần đây (30 ngày, tắt/xóa lịch sử ở Tùy chọn ▸ HST Office ▸ Ribbon), liên kết tới Trợ lý AI và Công thức toán. Sửa nhãn cũ sai: Kiểu biểu tượng nằm ở HST Office ▸ **Giao diện** (không phải "Diện mạo"; Appearance.xdl, OptionsDialog.xcu). Ảnh `ribbon-tuy-chinh.png`, `ribbon-su-dung-gan-day.png`.
- `tien-ich-tieng-viet.html`: Định dạng công thức hoá học (`#cong-thuc-hoa-hoc`).
- `lam-viec-voi-pdf.html`: Xuất PDF dạng sách (Tệp tin ▸ Xuất ▸ Xuất PDF dạng sách). Ảnh `pdf-dang-sach.png`.
- `van-ban-soan-thao.html`: phím căn lề áp cho ảnh/hình (Ctrl+E căn giữa ảnh), chọn bằng lề trái / bấm ba lần / Ctrl+bấm, Backspace xóa bảng, dán từ web giao diện tối, giữ chỉnh sửa ảnh khi lưu .docx/.doc.
- `phim-tat.html`: Alt+\ (Writer), Ctrl+E Tự điền nhanh (Sheets), căn lề áp cho ảnh, macOS ⌘+Option+Q và ghi chú Option+\.
- `meo-hay.html`: mục "Có cần tài khoản hoặc Internet?" thêm ngoại lệ Trợ lý AI.
- `index.html`: mục lục thêm 2 trang. Thanh bên của cả 34 trang và chuỗi Trang trước/Trang sau (tron-thu → cong-thuc-toan → bang-tinh-co-ban; trich-dan → tro-ly-ai → dinh-dang-office).

## Bằng chứng

- Nhãn kiểm ở tag v1.0.3: `Addons.xcu` (menu HST), `OptionsDialog.xcu`, `dialogs/AI.xdl`, `dialogs/Ribbon.xdl`, `dialogs/Formula.xdl`, `python/hst_office/ai_texts.py`, `ai_keystore*.py`, `tex_toggle_*.py`, `formula_action.py`, `chem_formula*.py`, `locales/vi.json`, `data/ribbon/ribbon-v3.json`, các patch `hst-ribbon-custom*.patch`, `hst-calc-table-auto-expand.patch`, `hst-sheets-flash-fill.patch`, `hst-backstage-booklet-update.patch`, `hst-sw-mathtype-hint-bar.patch`.
- Chạy thật trên gói `/data/hst-build-queue/out/q261121-174039-4ce4/HSTOffice_1.0.3_Linux_x86-64.deb` (Xvfb :103, hồ sơ riêng): xác nhận tooltip 4 nút nhóm Ký hiệu, Chuyển TeX (thanh trạng thái "Đã chuyển 5 công thức LaTeX…"), Định dạng công thức hoá học, Trợ lý AI (trang Tùy chọn, hộp Viết công thức từ mô tả, Xem nội dung sẽ gửi; không nhập khóa, không bấm Gửi), Tự điền nhanh, mảng động (nhập bằng bàn phím), Ctrl+T + bảng tự mở rộng + cột tính toán, Tùy chỉnh ribbon, thẻ Sử dụng gần đây, Tệp tin ▸ Xuất.
- Phần chỉ dựa vào release notes + mã (chưa thao tác thật): Alt+\ bằng phím (đã chạy lệnh qua dispatch), Ctrl+Alt+Q trong Sheets/Slides/Draw, Backspace xóa bảng, chọn bằng lề trái, dán web tối, giữ chỉnh sửa ảnh .docx, thanh gợi ý MathType (không có tệp MathType mẫu trong repo).

## Kiểm tra

- `tests/unit/test_user_guide.py`: OK (không github/LibreOffice, link nội bộ và ảnh đủ).
- Kiểm HTML (cân thẻ, id trùng), mọi link `#anchor` nội bộ, width/height ảnh khớp tệp, chuỗi Trang trước/sau khớp thanh bên: không lỗi. Không có "tắt mặc định" gắn với AI (chỉ còn một chỗ cũ ở `chuyen-ma.html`, nói về tùy chọn chuyển tên trang tính).
- Ảnh duyệt trang web (1280 px và 390 px, cả trang): `/data/hst-agents/help-103/review/` gồm index, tro-ly-ai, cong-thuc-toan, giao-dien, bang-tinh-co-ban, bang-tinh-cong-thuc, van-ban-soan-thao, tien-ich-tieng-viet, lam-viec-voi-pdf, phim-tat.

## Website /huong-dan/ (so với origin/main c0a6c864)

- Thêm (20): `huong-dan/tro-ly-ai/index.html`, `huong-dan/cong-thuc-toan/index.html`, 9 ảnh `.png` + 9 `.webp` trong `huong-dan/images/` (ai-cai-dat, ai-viet-cong-thuc, calc-bang-tu-gian, calc-mang-dong, calc-tu-dien-nhanh, pdf-dang-sach, ribbon-su-dung-gan-day, ribbon-tuy-chinh, van-ban-tex-cong-thuc).
- Sửa (33): `huong-dan/index.html`, 31 trang `huong-dan/<trang>/index.html` cũ, `sitemap.xml` (vùng huong-dan, lastmod 2026-11-21).
- Xóa: không có tệp nào (sync-help xóa rồi dựng lại cả thư mục, nhưng kết quả chứa đủ mọi tệp cũ; ảnh cũ byte-y-hệt).
- Nhãn phiên bản: "Hướng dẫn cho HST Office phiên bản 1.0.3"; JSON-LD `"version": "1.0.3"`.

## Chưa làm / cần lưu ý

- Hai trang mới chưa có mục trong `scripts/og/pages.json` nên ảnh chia sẻ tạm dùng ảnh của trang mục lục (sync-help cảnh báo). Cần thêm mục và chạy `scripts/render-og-images.py`.
- `config.js` vẫn `tag: "v1.0.2"`: chạy `sync-help.py` không tham số sẽ dựng lại bản 1.0.2.
- Không có ảnh cho thanh gợi ý MathType (thiếu tệp mẫu MathType tự soạn).
- `lam-viec-voi-pdf.html` mục 1 còn ghi "Tệp tin → Xuất dạng PDF" / "Xuất trực tiếp sang PDF"; bảng Tệp tin 1.0.3 ghi "Xuất PDF", "Xuất PDF ngay". Không sửa vì ngoài phạm vi, nên rà lại.
- Hướng dẫn trong ứng dụng 1.0.3 (đóng băng ở tag) vẫn là bản cũ; nội dung mới chỉ lên website cho tới bản 1.0.4.
