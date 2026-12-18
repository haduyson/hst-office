# Văn bản hành chính (NĐ 30): công tắc số trang, độ dài đường kẻ, Enter, Thẩm quyền ban hành, Kính gửi

Ngày 02/12/2026, giờ Việt Nam. Nhánh `feat/vbhc-options-1.0.5`, commit `94480a66` (gốc `main` `18f54b5f`).
Không merge, không push, không nâng VERSION. Worktree `/home/wt/vbhc-options` đã xoá; nhánh còn nguyên.

## Kết quả

1. **Công tắc tự đánh số trang (#38, #84, #88).** Ô đã có từ trước nhưng không được ghi nhớ, nên lần nào cũng bật lại.
   Ô nay tên là "Tự đánh số trang, từ trang 2 (xóa lịch sử Hoàn tác)" và có lời giải thích khi rê chuột. Lựa chọn được ghi nhớ
   cho từng người dùng, kể cả sau khi khởi động lại.
   - **Mặc định vẫn bật ở lần dùng đầu tiên.** Lý do: NĐ 30, Phụ lục I, Phần I, Mục I, khoản 7 bắt buộc đánh số trang và
     không hiện số ở trang đầu. Ba báo lỗi là người dùng muốn tắt; khi họ tắt một lần thì lần sau vẫn tắt.
   - **Chỗ lưu:** `<hồ sơ người dùng>/hst-nd30/choices.json`, chỉ có `{"pageNumbers": true|false}`, ghi kiểu nguyên tử.
     Không lưu vào `/org.hasontech.hstoffice.Nd30` vì schema đó nằm trong lõi (`hst-extension-settings-core.patch`).
     Thêm thuộc tính vào đó là sửa ngoài phạm vi được giao và phải build lại lõi.
2. **Độ dài đường kẻ dưới tên cơ quan (#8).** Ô chọn và ô nhập mm đã có từ 1.0.2. Phần thêm mới:
   - danh sách đơn vị **mm / cm**; gõ kèm đơn vị như `3 cm` cũng được;
   - giới hạn **5 mm đến 6 cm**, vì ô tên cơ quan rộng khoảng 62,7 mm. Ngoài khoảng này hộp thoại báo lỗi đỏ và nút Chèn bị khoá;
   - mục "Tự nhập (mm)" đổi tên thành "Tự nhập độ dài";
   - mặc định vẫn là 2/5 dòng chữ.

   Giá trị cũ đã lưu ngoài khoảng (ví dụ `mm:400`) vẫn mở được; hộp thoại chỉ báo để người dùng sửa.
3. **Enter (#57).**
   - **Tái hiện trên HST3 (Windows 11, bản 1.0.2 đã cài, mã wizard giống hệt 1.0.4).** Enter ở ô một dòng (Cơ quan ban
     hành) đóng hộp thoại và trả kết quả để chèn, dù form mới điền dở. Ô nhiều dòng (Nội dung, Kính gửi, Trích yếu, Nơi
     nhận) vẫn xuống dòng. Linux không tái hiện được.
   - **Nguyên nhân:** nút "Chèn văn bản" là nút mặc định (`DefaultButton`).
   - **Sửa:** bỏ nút mặc định. Kiểm lại trên HST3 với mã nhánh: Enter ở các ô Cơ quan ban hành, Chức vụ, Ký hiệu không
     đóng hộp thoại; ô Nội dung vẫn xuống dòng.
   - **Sửa tiếp không phải gõ lại:** khi mở lại hộp thoại trong cùng phiên, mọi ô và loại văn bản lần trước đều được giữ,
     kể cả khi đã bấm Hủy. Phần này chỉ nằm trong bộ nhớ, không ghi ra đĩa. Nút mới **"Nhập mới"** xoá các ô.
4. **Thẩm quyền ban hành (#83) và Kính gửi (#86).** Cả hai hàng nay hiện theo dữ liệu thể thức:
   - **Kính gửi:** chỉ hiện với loại có `kinhGui: true` trong `document-types.json` (công văn, báo cáo, tờ trình, thư
     công, 2 loại Đảng). QUYẾT ĐỊNH không có trường này trong dữ liệu, nên ô bị ẩn.
   - **Thẩm quyền ban hành:** hiện ở cùng chỗ cho các loại mà khung nội dung có dòng `@authority` (Quyết định, Quyết định
     gián tiếp, Nghị quyết). Chữ nhập vào được in hoa, in đậm, đặt thay chỗ giữ chỗ `[THẨM QUYỀN BAN HÀNH]`. Nếu người
     dùng đã gõ dòng thẩm quyền ở đầu Nội dung thì ô này thay cho dòng đó.
   - Hàng bị ẩn không được đọc và không được kiểm lỗi, nhưng vẫn giữ chữ khi đổi loại qua lại. Ở chế độ form cuộn (màn hình
     nhỏ), hàng ẩn không hiện lại khi cuộn; trước khi sửa thì có hiện lại.

## Tệp đã sửa

- `extensions/hst-vietnamese-tools/python/hst_office/`:
  - `wizard_nd30.py`, `wizard_nd30_rule.py`
  - `wizard_nd30_session.py` (mới)
  - `nd30_prefs.py`, `nd30_rule_length.py`, `nd30_layout.py`, `nd30.py` (thêm khoá `authority`)
  - `wizard_scroll_band.py` (thêm thuộc tính `hidden`)
- `extensions/hst-vietnamese-tools/locales/vi.json`, `en.json`
- `extensions/hst-vietnamese-tools/help/nd30.html`: thêm mục "Sửa lại thông tin đã nhập", đoạn về Enter, số trang, cm/mm,
  Kính gửi và Thẩm quyền ban hành.
- `tests/unit/test_nd30_wizard_options.py` (mới, 14 test)
- `tests/unit/test_wizard_scroll_band.py`, `test_nd30_wizard_model_order.py`, `test_dialogs_fit_edits.py`: cho phép
  cặp hàng thay thế Kính gửi / Thẩm quyền ban hành nằm chồng chỗ nhau.
- `tests/runtime/check-nd30-wizard-fit.py`: bỏ qua hàng mà loại văn bản không dùng.

## Kiểm thử

- **Đỏ rồi xanh.** Chạy bộ test mới trên mã `main`: 14 lỗi. Test cuộn với hàng ẩn: đỏ trước khi sửa `wizard_scroll_band`.
  Trên nhánh, toàn bộ test `test_nd30*`, `test_wizard_scroll_band`, `test_dialog*` đều xanh.
- **Toàn bộ `tests/unit` (437 tệp):** chỉ 2 tệp lỗi, và cả hai lỗi y hệt trên `main`, do môi trường:
  - `test_hst_icon_frame_set`: thiếu `colibre_svg`;
  - `test_mail_merge_design`: thiếu `XCallback`.
- **Windows HST3** (phiên riêng của `kiemtra`, phím gửi qua `PostMessage`, không đụng console nên không cần khoá):
  - tái hiện lỗi Enter, rồi kiểm lại bản sửa;
  - chụp hộp thoại thật cho Quyết định và Công văn: bố cục hàng đường kẻ (ô nhập + danh sách mm/cm), hàng Thẩm quyền ban
    hành, nút Nhập mới đều gọn, không chồng nhau.
- **Không build bộ cài.** Thay đổi chỉ ở Python, chuỗi và trợ giúp của extension, không có tệp `.ui`; gla11y không áp dụng.
  Wizard được chạy thật qua cầu UNO trên bản đã cài.
- **Dọn dẹp:**
  - HST3: đã xoá `C:\hst-test\vbhc`;
  - máy build: đã dừng Xvfb `:523` và xoá `/data/hst-agents/vbhc-probe`.

  Trên HST3 còn một tác vụ lịch `hst-test-own-session-4759c6fc` không phải của tôi; tôi không đụng vào.

## Câu hỏi còn mở

- Nhánh chỉ được đọc báo lỗi #8, #57, #83 qua mô tả trong yêu cầu; truy cập DB báo lỗi bị chặn. Cách hiểu #83 là "không
  sửa được thẩm quyền trước khi chèn" (đã thêm ô trong hộp thoại). Nếu người dùng ý nói chuyện khác thì cần xem lại.
- Lựa chọn số trang lưu ở tệp trong hồ sơ người dùng. Chủ dự án có muốn chuyển sang schema lõi `Nd30.xcs` (thuộc tính
  `PageNumbers`) ở lần build lõi tới không? Nếu chuyển, quản trị viên có thể khoá được lựa chọn này qua chính sách.
- `docs/user-guide/labels.md` và trang hướng dẫn trên website (`website/.../huong-dan/nd30/`) vẫn ghi nhãn cũ. Các tệp
  này ngoài phạm vi được sửa; phiên website cần đồng bộ lại khi phát hành 1.0.5.
