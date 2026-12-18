# BHXH Sheets: không in tên trang tính ở đầu trang — báo cáo

**Kết quả: DONE.** Nhánh `fix/bhxh-sheets-no-header-1.0.5` (commit `7f481b80`, từ `origin/rc/1.0.5-test` @ ff83b766) đã đẩy lên origin, chưa gộp vào rc, VERSION giữ nguyên. Từ nay trang tính mà người dùng thêm vào tài liệu tạo từ 24 mẫu Sheets BHXH không còn in tên trang tính và "Trang N". Các trang tính ban hành vốn đã không in gì ở đầu trang và chân trang. 9 mẫu Văn bản giữ nguyên từng byte.

## Chẩn đoán (khác với nhận định ban đầu)

- **Tệp gốc không có đầu trang/chân trang.** Cả 24 tệp `.xlsx` (77 trang tính): `<headerFooter>` hoặc không có, hoặc rỗng (`<headerFooter alignWithMargins="0"/>`). Tệp `.xls` B16-TS mở qua UNO bằng bản rc thì các trang tính hiện cũng không in đầu/chân trang. Tệp gốc không dùng `&A` và không có số trang.
- **Các trang tính ban hành trong mẫu cũng đúng như gốc.** Mỗi trang tính dùng kiểu trang riêng `PageStyle_<tên>`, với `style:display="false"` cho đầu trang và chân trang. Tôi xuất PDF bằng bản rc, kết quả không có tên trang tính.
- **Lỗi thật nằm ở kiểu trang "Default".** Đây là kiểu trang LibreOffice tự thêm khi nhập: đầu trang có `<text:sheet-name>`, chân trang có "Trang <số trang>". Kiểu này được lưu vào `.ots`, nên mọi trang tính người dùng thêm vào đều nhận nó. Nó cũng đè lên mặc định mới của patch `hst-sheets-new-workbook-no-header-footer.patch`, vì patch giữ nguyên kiểu trang lưu trong tệp. Tái hiện bằng bản rc: tạo tài liệu từ D02-LT, D05-TS hoặc C21-TS, thêm "Trang tính mới" rồi xuất PDF, thì dòng đầu là "Trang tính mới" và dòng cuối là "Trang 1".

## Sửa

- `scripts/templates/import-bhxh-forms.py`: thêm `plain_default_page_style()` (UNO), gọi ở đầu `fix_sheets`. Hàm tắt `HeaderIsOn` và `FooterIsOn` của "Default", xóa nội dung đầu trang để bật lại cũng không hiện tên trang tính. Chân trang vẫn giữ "Trang N" nhưng ở trạng thái tắt, giống patch dành cho bảng tính mới. Kiểu trang "Report" (kiểu có sẵn, không trang tính nào dùng) để nguyên như patch.
- `scripts/templates/official.py` (`check_official_archive`): với mẫu Sheets, trình kiểm từ chối hai trường hợp: "Default" in đầu trang hoặc chân trang, và trang tính có đầu/chân trang đang hiện chứa `text:sheet-name`.
- `tests/unit/test_templates.py`: thêm `test_sheets_print_no_sheet_name_or_page_number`, kiểm cả 24 mẫu và 3 tệp bị sửa có chủ đích (đầu trang Default, chân trang Default, đầu trang của trang tính ban hành) đều bị từ chối. Fixture của `test_normalize_drops_unused_names_printer_and_people` được thêm master page "Default".
- `docs/TEMPLATES.md`: thêm một đoạn vào mục Biểu mẫu BHXH.
- `catalog.json` không đổi. Manifest chỉ sinh trong `dist/` nên SHA-256 tự cập nhật khi sinh lại, và `--rebuild-check` đã đạt.

## Sinh lại mẫu

Tôi chạy lại toàn bộ bước nhập bằng bản rc (`q261204-133110-e1ac` .deb, giải nén vào scratchpad). Bản thân LibreOffice tạo ra kết quả không cố định giữa các lần chạy:
- mẫu Văn bản chỉ khác `Rsid` (số ngẫu nhiên);
- C69-HD, C83-HD và D11-TS bị đổi chỗ tên phông `X`/`X1`;
- B02, B03, B10… bị đổi thứ tự master page và tên `Mpm3`/`Mpm4`.

Để diff chỉ chứa thay đổi có chủ đích, bản commit lấy tệp cũ và chỉ thay khối `<style:master-page style:name="Default">` bằng khối mà bước nhập vừa sinh. Khối này giống hệt nhau ở cả 24 tệp. Với 14/24 tệp, kết quả trùng từng byte với lần nhập. 7 tệp khác chỉ khác thứ tự dòng, kiểm theo multiset. 3 tệp C69, C83 và D11 khác do đổi tên phông. Các mẫu `.ott` được khôi phục, giữ nguyên từng byte so với HEAD.

## Kiểm thử

- `python3 -m unittest tests.unit.test_templates`: 16 test đạt. `test_templates_multipage` và `test_update_policy_templates` (chạy từ `tests/unit`) đạt.
- Trình kiểm mới từ chối cả 24 mẫu `.ots` cũ với lỗi "the Default page style prints a header or footer", nên test có tác dụng phân biệt mẫu lỗi với mẫu đã sửa.
- `generate-templates.py` + `check-templates.py dist/templates --rebuild-check`: PASS (84 mẫu HST + 33 biểu mẫu, sinh lại trùng từng byte).
- Xuất PDF bằng soffice headless của bản rc rồi đọc bằng pdftotext, với D02-LT, D05-TS, C21-TS (4 trang tính) và B16-TS (3 trang tính, gốc là .xls). Ở mỗi mẫu, tôi tạo tài liệu từ mẫu, thêm một trang tính rồi xuất từng trang tính:
  - Trước khi sửa: Default có `HeaderIsOn=True`, trang tính thêm in "Trang tính mới" và "Trang 1".
  - Sau khi sửa: Default có `HeaderIsOn=False` và `FooterIsOn=False`, không trang nào có dòng mang tên trang tính, và trang tính thêm chỉ in "ô thử".
  - Mẫu TK1-TS là Văn bản (.ott), không thuộc lỗi này nên tôi không xuất PDF.
- Không dùng HST1, HST3, HST4 hay HST5.

## Ghi chú

- Trong scratchpad có một `soffice.bin` (profile `scratchpad/prof/p1`, chạy `--writer`) không do tôi khởi chạy, tôi để nguyên. Các tiến trình soffice tôi khởi chạy đều đã dừng.
- Worktree `/home/wt/bhxh-no-header-105` đã xóa sau khi đẩy nhánh.

## Câu hỏi

1. Kiểu trang "Report" trong các mẫu vẫn có đầu trang tên trang tính, tiêu đề, ngày giờ và chân trang "Trang N / M", giống LibreOffice gốc và patch bảng tính mới. Không trang tính nào dùng kiểu này, người dùng chỉ gặp khi tự chọn. Có cần tắt luôn không?
2. Trình kiểm mới sẽ chặn một đợt ban hành sau này nếu tệp gốc có `&A` đặt có chủ đích. Khi đó cần chủ dự án quyết; trình kiểm không tự bỏ. Cách này có ổn không?
