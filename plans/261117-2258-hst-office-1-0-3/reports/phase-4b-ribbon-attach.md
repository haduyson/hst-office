# Pha 4b: gắn tính năng 1.0.3 lên ribbon (Claude, worker ribbon)

Cập nhật: 19/11/2026 16:30 (Asia/Saigon). Nhánh `feat/ribbon-1.0.3`, sau các commit v3. Ba commit riêng của 4b:
2c5eee12 (gắn lệnh lên ribbon), 53505d45 (cherry-pick -x d3799f9f: `banner_sizes`), 63d501e8 (chấm cập nhật, cỡ banner).

## Đã làm

| Mục | Kết quả |
|---|---|
| 1. Nhóm AI | Phần mở rộng › **Trợ lý AI** (cả 4 app), trước nhóm "Phần mở rộng": Hỗ trợ viết, Hỏi cách dùng, Cài đặt AI (`org.hst.office.ai:Writing/Help/Options`); Sheets thêm Viết công thức, Giải thích công thức (`FormulaWrite/FormulaExplain`). Writer/Slides/Draw nút L, Sheets 5 nút M (3+2). Nhãn/tooltip tiếng Việt như menu HST › Trợ lý AI |
| 2. Bảng Sheets | Thẻ ngữ cảnh Thiết kế bảng › nhóm mới **Tùy chọn bảng**: `.uno:HstTableAutoExpand`, `HstTableCalculatedColumns`, `HstTableUndoAutoExpand` (M, 1 cột). Nhãn/tooltip vi+en lấy từ CalcCommands.xcu của nhánh features-engine |
| 3. Tự điền nhanh | Dữ liệu › Công cụ dữ liệu: `.uno:FlashFill` ngay sau Tách thành cột như Excel (6 nút M, 3+3); KeyTip **FF** theo Excel (bảng tham chiếu đã có) |
| 4. Công thức hoá học | Đã có từ trước: `org.hst.office.vi:ChemFormula` (Writer, Slides, Draw) |
| 5. Chuyển/Mẫu công thức | Đã có từ trước (c5a157b8): `ConvertFormulas`, `FormulaTemplates`, icon `lc_/sc_insertobjectstarmath`; `AskConvertFormula` không có nút |
| 6. Trộn thư | Thẻ Gửi thư đủ lệnh: Wizard, FieldFormat, Finish* nằm trong menu ▾ của Bắt đầu, Chèn trường, Hoàn tất; không cần thêm |
| 7. Cỡ banner | Banner gửi bề rộng logic (`Width`) cho `org.hst.office.BannerFeed`; mục có `sizes` hiện ảnh 360/640/960 × 96 theo `fit_width`, 1x hoặc 2x; đổi kích thước sang cỡ chuẩn khác thì xin lại cùng slot. Feed tải ảnh `sizes` cùng ảnh cũ (`client_specs`). Mục không có `sizes` giữ ảnh cũ |
| Chấm cập nhật | Nút Tệp tin có chấm cam nhỏ (viền màu chữ của nút; tương phản cao: màu hệ thống) khi `org.hst.office.update:Available` bật. Lắng nghe trạng thái trên frame (`HstUpdateDot`), không có handler thì không có chấm; chấm vẽ trong hình nút, thẻ giữ nguyên kích thước |

Icon: 9 glyph HST mới (`icon-themes-src/{hst,hst-modern}/glyphs/stage-3/`: aiwriting, aihelp, aioptions,
aiformulawrite, aiformulaexplain, flashfill, hsttableautoexpand, hsttablecalculatedcolumns, hsttableundoautoexpand),
lưới 24, nét 1,65, màu theo bảng màu HST/Colibre; đủ 4 theme và các cỡ 16/24/32, @150, @250.

Bộ sinh .ui: tạo nhóm mới từ khung một nhóm cùng thẻ (lưới, nhãn, vạch), quan hệ a11y đúng; nút `.uno:` mới bỏ
nhãn/mô tả của nút mẫu, lấy nhãn của lệnh. Lệnh từ nhánh chưa gộp (AI, bảng, Flash Fill) xám khi chưa có, không lỗi.

## Kiểm tra

- Series 443 patch áp fuzz 0 lên cây sạch, trùng cây scratch; `hst-ribbon-custom-hooks.patch` (ribbon-custom) vẫn
  áp fuzz 0 ở cuối.
- gla11y 8 mô-đun 0 lỗi; layout v3 0 lỗi, **82 thẻ / 334 nhóm / 1.633 lệnh**; ảnh nút lớn 24 px 0 lỗi.
- Parity (cập nhật có chủ ý): Writer 642→648, Sheets 847→858, Slides 706→712, Draw 462→468; menu không đổi.
- KeyTip: 432 lệnh (thêm Flash Fill FF), 39 thẻ, 0 lỗi; KeyTip còn lại cấp tự động, không trùng.
- Unit: mọi mô-đun `test_ribbon*`, `test_banner*` đạt; mới: `test_banner_width_selection.py`, test bộ sinh (nhóm
  mới, nút `.uno:` mới), test patch (chấm cập nhật, cỡ banner); bộ xếp v3 khớp mockup 1.336/1.336 ca.
- Extension build + `check-extensions.py`: PASS.
- Build: 63d501e8 hỏng MSVC (C2694: `release()` riêng của UpdateDot che `XInterface::release`) → đổi tên
  `stopListening()` trong 9af54e97. VM103 `q261119-012157-52de` (1c24d4eb): vcl+sfx2 gcc đạt,
  `CppunitTest_sfx2_hst_update_dot` PASS.
- HST5 Windows (MSI b6f6 = 40035fca), 4 app 100/125 %: 0 vi phạm luật; ảnh: nhóm Trợ lý AI ở Phần mở rộng cả 4 app
  (xám, đúng vì nhánh AI chưa gộp); Tự điền nhanh ở Công cụ dữ liệu. `evidence/hst5-b6f6/`.
- Ma trận HST5 (4c5d61e2) 1366×768/1600×900/1920×1080 × 100/125/150 %: 0 vi phạm, trừ Help Sheets 112 px ở 125 %
  (nhãn dài "Kiểm tra cập nhật HST Office"). Chủ sở hữu 14:05: nút đọc **"Cập nhật HST Office"** ở cả 4 app (c08b9865,
  kèm tooltip, tên truy cập) → rc 9f2c ở 1920×1080 125 %: nhóm Trợ giúp 96 px, 0 vi phạm cả 4 app.
- Đã gộp vào rc/1.0.3 (rc cuối eff0a946, 525 patch fuzz 0; MSI d2ae: Help 96 px, 0 vi phạm 14 luật). Linux GitHub ở SHA cuối (44495878573) chưa xong: chờ.

## Lưu ý

- Commit 2c5eee12 ghi nhầm "eleven commands" (đúng là 9); không sửa vì không force-push.
- Khi nhánh features-engine chưa gộp, Flash Fill hiện tên lệnh "FlashFill" (chưa có nhãn trong CalcCommands.xcu);
  sau khi gộp RC thì lấy nhãn "Tự điền nhanh". Nhóm Tùy chọn bảng là thẻ ngữ cảnh, không có trong dump thẻ chính.
- Chấm cập nhật chưa thấy trên app thật vì handler (user-reports 2695c009) chưa gộp; CppunitTest dùng dispatch giả.
- 53505d45 là cherry-pick nguyên commit d3799f9f của features-engine; khi gộp RC, nội dung trùng nên gộp sạch.

Status: DONE_WITH_CONCERNS
Summary: 7 mục 4b và chấm cập nhật đã gộp rc/1.0.3; build Windows/gcc đạt; HST5 ma trận độ phân giải × tỉ lệ 0 vi phạm sau đổi nhãn "Cập nhật HST Office"; Linux ở SHA cuối chờ run GitHub.
Concerns/Blockers: nút AI/bảng/Flash Fill và chấm cập nhật chỉ hoạt động sau khi gộp nhánh AI, features-engine, user-reports.
