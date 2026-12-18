# Biểu mẫu BHXH (QĐ 366/QĐ-BHXH) trong danh sách mẫu bản 1.0.5

> **Cập nhật sau chỉ đạo (xem mục "Điều chỉnh sau chỉ đạo" ở cuối):** gói mẫu hiện có **33 mẫu** chia 4 nhóm: 9 mẫu Văn bản
> (8 biểu mẫu và Mẫu 01-ĐĐ) và 24 mẫu Bảng tính. 24 tệp tra cứu (23 "Hướng dẫn lập" và Phụ lục danh mục) đã loại khỏi gói.
> Nhánh ở commit `d900dc9d`. Các số liệu "57 mẫu / 7 nhóm" dưới đây là của lần giao đầu.

**Kết quả:** đã tích hợp đủ 57/57 tệp vào danh sách mẫu, trong đó 32 tệp vào mẫu Văn bản (`.ott`) và 25 tệp vào mẫu Bảng tính
(`.ots`). Các tệp được chia thành 7 nhóm "Biểu mẫu BHXH — …". Trên bản 1.0.5-beta.1 (bản .deb giải nén vào thư mục tạm, chép
cây mẫu mới vào extension rồi đọc danh sách qua UNO), dịch vụ mẫu `DocumentTemplates` liệt kê đúng 7 nhóm với số mẫu khớp bảng
dưới đây. Đã kết xuất PDF cả 57 tệp gốc lẫn 57 mẫu bằng cùng một bản HST: 55 cặp có cùng số trang và cùng chữ. Hai cặp còn lại
khác vì có chủ đích (xem phần "Điểm chuyển đổi cần xem lại"). Bộ kiểm `check-templates --rebuild-check` báo PASS: 84 mẫu HST và
57 biểu mẫu, hai lần sinh cho cùng SHA-256.

Nhánh `feat/bhxh-templates-1.0.5` (commit `2e21578c`, tách từ `origin/rc/1.0.5-test`) đã được đẩy lên. Tôi không gộp vào rc,
không đổi VERSION, không build.

## Số mẫu theo nhóm

Khóa chia ứng dụng là cột `ung_dung`, theo Telegram 308. Trong mỗi ứng dụng, mẫu được chia tiếp theo `nhom_doi_tuong` và
`phan_loai`.

| Nhóm hiện trong Trình quản lý mẫu | Ứng dụng | Số mẫu |
|---|---|---|
| Biểu mẫu BHXH — Đơn vị, người tham gia | Văn bản | 5 (TK1-TS, TK3-TS, Mẫu số 2, 3, 4) |
| Biểu mẫu BHXH — Hướng dẫn lập, văn bản kèm theo (đơn vị, người tham gia) | Văn bản | 6 (5 hướng dẫn lập, Mẫu 01-ĐĐ) |
| Biểu mẫu BHXH — Nội bộ | Văn bản | 3 (C02-TS, C16-TS, Mẫu số 1) |
| Biểu mẫu BHXH — Hướng dẫn lập (nội bộ) | Văn bản | 18 |
| Biểu mẫu BHXH — Bảng tính đơn vị, người tham gia | Bảng tính | 5 (D02-LT, D05-TS, D06-TS, D09-TS, C12-TS) |
| Biểu mẫu BHXH — Bảng tính nội bộ | Bảng tính | 19 (gồm B16-TS từ tệp .xls) |
| Biểu mẫu BHXH — Danh mục biểu mẫu | Bảng tính | 1 (Phụ lục danh mục) |

Tên mỗi mẫu có dạng "`<Ký hiệu> – <tên chính thức>`", ví dụ "TK1-TS – Tờ khai đăng ký, điều chỉnh thông tin tham gia bảo hiểm
xã hội, bảo hiểm y tế". Với hướng dẫn lập, tên có dạng "D02-LT – Hướng dẫn lập: …".

**Ảnh so sánh** (bên trái là tệp gốc, bên phải là mẫu HST, cả hai kết xuất bằng HST 1.0.5-beta.1) nằm trong
`/home/office/plans/reports/bhxh-templates-shots/`:
- `bhxh-tk1-ts-1.png` và `bhxh-mau-so-2-1.png`: Văn bản có ô đánh dấu và hình vẽ.
- `bhxh-d02-lt-1.png`: bảng ngang.
- `bhxh-b06-ts-1.png`: kiểm tra chiều cao hàng sau khi sửa.
- `bhxh-b16-ts-1.png` và `bhxh-b16c-ts-mau-hst.png`: tệp .xls.
- `bhxh-danh-muc-1.png`, `bhxh-c21-ts-1.png`, `bhxh-mau-01-dd-1.png`, `bhxh-d02-lt-hd-1.png`.

Bảng so sánh số trang và chữ của cả 57 cặp nằm trong `so-sanh-pdf.txt`. Nhật ký thay đổi khi nhập từng tệp nằm trong
`import-report.json`. Ảnh hai bên trùng khớp. Máy đo không có Times New Roman nên cả hai bên đều dùng Liberation Serif, vì vậy
đây chưa phải phép so với bản Word.

## Cách tích hợp

- **Chuyển đổi:** `scripts/templates/import-bhxh-forms.py` chạy bằng Python của chính HST Office, mở từng tệp gốc ở chế độ
  headless rồi lưu bằng bộ lọc `writer8_template` hoặc `calc8_template`. Các tệp chạy tuần tự trong một tiến trình soffice có
  profile riêng, cả lượt mất khoảng 20 phút. Mẫu không được tái tạo từ JSON.
- **Đóng gói lại:** `scripts/templates/official.py` (hàm `normalize`) đóng gói lại từng tệp sao cho tái lập được. Kết quả được
  commit vào `templates/bhxh/` (57 tệp, 2,3 MB) cùng `phan-loai-bhxh.json`.
- **Danh mục:** `templates/catalog.json` có thêm `officialGroups` (thư mục, ứng dụng, tên nhóm) và `official` (mỗi mẫu có
  `group`, `basis`, `keywords`, `license`). `templates/schema.json` được mở rộng tương ứng. Danh sách `templates` cũ và
  `EXPECTED_COUNTS` giữ nguyên, nên các bộ kiểm cũ (layout, multipage, requirements) không bị ảnh hưởng.
- **Bộ sinh và bộ kiểm:** bộ sinh chép nguyên byte từng tệp vào thư mục nhóm, sinh thẻ SVG và ghi SHA-256 vào
  `manifest.official`. Bộ kiểm (`check_official_archive`) từ chối các trường hợp sau:
  - macro hoặc script không rỗng, phông nhúng, tệp lạ trong ZIP;
  - `table:table-source`, DDE, đường dẫn `file:`, ổ đĩa hoặc UNC;
  - công thức gọi WEBSERVICE, DDE, HYPERLINK, hoặc công thức `#REF!`;
  - ảnh liên kết ngoài, liên kết văn bản không phải https;
  - `dc:creator`, người in;
  - manifest lệch phiên bản ODF với tài liệu.
- **Ảnh thu nhỏ:** dùng ảnh do chính HST kết xuất khi lưu, nhúng sẵn trong tệp.
- **Extension:** `extension_package_files.py` đọc `officialGroups` và đặt mẫu vào `template/hst-bhxh-*/`; `groupuinames.xml`
  có tên các nhóm. Không cần sửa Paths.xcu.
- **Tìm kiếm:**
  - Ô tìm của Trình quản lý mẫu vốn chỉ so khớp tên mẫu. Patch mới `hst-template-search-group-name.patch`, nối cuối `series`,
    là một dòng trong `sfx2/source/doc/templatedlg.cxx` để so khớp thêm tên nhóm. Nhờ đó gõ "BHXH" sẽ ra đủ 57 mẫu.
  - Ký hiệu chính (TK1-TS, D02-LT…) và chữ "bảo hiểm xã hội" tìm được qua tên mẫu, nhưng chỉ với những mẫu có chữ đó trong tên.
  - Tìm tính năng có thêm từ khóa (biểu mẫu, BHXH, bảo hiểm xã hội, tờ khai, quyết định 366) cho lệnh `.uno:TemplateManager`.
- **Đã cập nhật:** `docs/TEMPLATES.md` (số lượng mẫu, mục "Biểu mẫu BHXH", giấy phép, tìm kiếm), `tests/unit/test_templates.py`
  (5 test mới, gồm cả kiểm tệp bị sửa hoặc có dữ liệu cá nhân), `tests/runtime/check-template-lists.py` (đọc số mẫu theo nhóm từ
  catalog).

## Điểm chuyển đổi cần xem lại

1. **Chiều cao hàng (đã sửa):** ở lượt chuyển đầu, các bảng tính B01-TS, B02-TS, B06-TS, B15-UQ, C69-HD và C83-HD bị co hàng.
   Nguyên nhân là hàng "tự động" của Excel bị tính lại khi mở tệp ODF. Bước nhập giờ cố định chiều cao đúng như tệp gốc hiển thị;
   sau khi sửa, số trang và chữ của 55 cặp khớp. Đổi lại, hàng không tự giãn khi gõ chữ dài; người dùng chỉnh bằng Chiều cao tối
   ưu.
2. **Manifest ODF 1.4 (đã sửa):** bản đóng gói đầu ghi manifest phiên bản 1.3 trong khi tài liệu là 1.4, nên HST từ chối mở tệp.
   Bộ kiểm giờ bắt lỗi này và test có ca kiểm riêng.
3. **B09-TS:** tệp gốc có 80 công thức `=#REF!-#REF!` (Excel cũng hiện `#REF!`), nằm ở các ô C34:G43 và C36:G45, ngoài vùng in.
   Tôi đã bỏ các công thức này, để ô trống và giữ định dạng.
4. **Trang tính ẩn đã xóa:**
   - B16-TS (tệp .xls) có 27 trang ẩn chứa **số liệu thật của đơn vị**, như số nợ và "nợ (A Hùng)", "Số QP-CA", "SỐ NG_vp".
     PDF của tệp gốc in ra 39 trang, gồm cả các trang ẩn này; mẫu còn 20 trang, chỉ gồm B16a/b/c.
   - D15-TS và B10-TS mỗi tệp có một trang ẩn "Sheet1": bảng nháp tính lãi chậm đóng.
5. **Tên vùng:** đã xóa 688 đến 722 tên vùng mỗi tệp. Nhiều tên trỏ tới máy người soạn, ví dụ `\\Cuc-thu\d\MINHHUNG\…`,
   `C:\Users\ngoc\…`, `\\Pc22\d\…`, hoặc trỏ tới `#REF!`. Không công thức nào dùng các tên này.
6. **Siêu dữ liệu:** đã bỏ toàn bộ thông tin người tạo, người sửa, công ty, máy in. Trong tệp gốc có tên cá nhân, email
   `minhtuan6990@gmail.com` và "Company=Truong". Người tạo mới được đặt là "Bảo hiểm xã hội Việt Nam"; tệp có thêm các thuộc
   tính `Nguồn`, `Ký hiệu`, `License`. Quét lại chữ của 57 mẫu không còn email, số điện thoại, dãy số 9 chữ số trở lên hay họ
   tên người.
7. **Công thức:**
   - Các trang biểu mẫu nhìn thấy được không có công thức, trừ B16c-TS: dòng "Toàn tỉnh" = D12+D16, tính ra 6 trên các số
     minh họa 3 và 1 do cơ quan ban hành nhập sẵn trong mẫu.
   - Sau khi tính lại, không còn ô lỗi.
   - Công thức trên các trang nháp ẩn (32 ở D15-TS, 32 ở B10-TS, và của các trang ẩn B16-TS) đã bị xóa cùng các trang đó.
8. **Giữ nguyên như bản ban hành:**
   - Liên kết https: tới thuvienphapluat.vn trong Mẫu 01-ĐĐ và tới baohiemxahoi.gov.vn trong Mẫu số 4.
   - Nhãn "Mẫu B16a-UQ" trong tệp B16-TS, trong khi danh mục ghi B16a-TS. Đây là sai lệch của bản gốc, tôi không sửa.

## Kiểm tra đã chạy

- `generate-templates.py` cộng `check-templates.py --rebuild-check`: **PASS**, 84 mẫu và 57 biểu mẫu, cùng SHA-256.
- `python3 -m unittest test_templates test_templates_multipage test_license_policy test_patch_series_complete
  test_feature_search_keywords test_feature_search_ux test_extension_xcu_unique_nodes test_extension_entry_times`: OK.
- Toàn bộ `tests/unit` (3520 test): còn 4 FAIL và 1 ERROR **đã có sẵn trên `origin/rc/1.0.5-test`**. Tôi đã kiểm lại với
  `series` gốc và cùng các lỗi đó vẫn xuất hiện:
  - `test_pdf_pages_images_patch`, `test_crash_handler_bounded_flush`, `test_crash_recovery_ui_watchdog`,
    `test_light_appearance_default` đòi patch của chúng đứng cuối `series`, nhưng trên rc đã không đứng cuối;
  - `test_hst_icon_frame_set` (ERROR).

  Hai lỗi `test_templates` xuất hiện trong lần chạy đó là do bước nhập đang ghi lại `templates/bhxh` cùng lúc; chạy riêng thì
  qua.
- Patch: `patch --dry-run` trên cây nguồn 26.8.3.1 qua sạch, `queue_patch_lint` không báo lỗi. **Chưa biên dịch.** Thay đổi chỉ
  là thêm điều kiện `|| MatchSubstring(rItem.aRegionName)`, với `aRegionName` có sẵn trong `TemplateItemProperties`.
- Danh sách nhóm trên bản HST thật (headless, qua UNO): đủ 7 nhóm, số mẫu đúng bảng trên.
- **Chưa chạy** `tests/runtime/check-template-lists.py`: script cần Xvfb, xdotool và người dùng build cho phần ảnh chụp. Bước
  danh sách nhóm tương đương đã chạy như ở dòng trên.

## Còn lại (ước tính)

- Build rc lần hai (do điều phối chạy) để biên dịch patch tìm kiếm, sau đó thử trên HST5/HST3: gõ "BHXH" trong Trình quản lý
  mẫu, tạo văn bản từ TK1-TS và bảng tính từ D02-LT, lưu DOCX/XLSX rồi mở bằng Word/Excel. Khoảng 30–45 phút sau khi có bản build.
- Nếu chủ dự án đổi cách gom nhóm hay tên nhóm: chỉ cần sửa `GROUP` và tên nhóm trong `import-bhxh-forms.py` rồi chạy lại bước
  nhập (khoảng 20 phút), hoặc sửa tay `officialGroups`/`group` trong catalog.json (khoảng 15 phút cộng chạy test).

## Câu hỏi cần chủ dự án quyết

1. **Quyền đóng gói:** biểu mẫu là văn bản hành chính kèm Quyết định 366/QĐ-BHXH. Theo Điều 15 Luật Sở hữu trí tuệ, loại văn bản
   này không thuộc đối tượng bảo hộ quyền tác giả. Tôi ghi `license: LicenseRef-VN-Official-Document`, nguồn ghi trong catalog,
   manifest và thuộc tính tài liệu, và nói rõ trong docs là không thuộc phần CC BY 4.0 của HST. Xin xác nhận việc phân phối kèm
   HST Office là hợp lệ, và tên định danh giấy phép này có được chấp nhận không.
2. **Văn bản ban hành:** cột `van_ban_ban_hanh` trong bảng phân loại ghi "Quyết định số ..../2026/QĐ-BHXH", còn bản thân các mẫu
   ghi 366/QĐ-BHXH ngày 29/4/2026. Tôi dùng số 366 làm nguồn. Có cần ghi khác không?
3. **Cách gom nhóm:** hiện có 7 nhóm (4 Văn bản, 3 Bảng tính). Nhóm "Danh mục biểu mẫu" chỉ có 1 mẫu. Có hai phương án khác:
   - gộp hướng dẫn lập của hai nhóm đối tượng làm một (còn 6 nhóm);
   - đưa Phụ lục danh mục vào "Bảng tính nội bộ".

   Trình quản lý mẫu không hỗ trợ thư mục con, nên "nhóm con" được thể hiện bằng tên nhóm có tiền tố "Biểu mẫu BHXH — ".
4. **B16-TS:** giữ các số minh họa (3, 1, tổng 6) và nhãn "Mẫu B16a-UQ" như bản ban hành, hay xóa số và sửa nhãn thành B16a-TS?
5. **Chiều cao hàng cố định** (để giống bản in gốc) hay để tự giãn (mở ra bảng sẽ co thấp hơn bản gốc)? Hiện đang cố định.
6. **Liên kết thuvienphapluat.vn** trong Mẫu 01-ĐĐ (có sẵn trong bản ban hành): giữ hay bỏ? Hiện đang giữ.

## Điều chỉnh sau chỉ đạo

Ba commit trên nhánh `feat/bhxh-templates-1.0.5` (không force-push): `2e21578c` là lần giao đầu, `4ae680cf` loại tệp không
phải mẫu điền, `d900dc9d` bỏ liên kết.

**Kết quả: 33 mẫu, 4 nhóm.** Tên và cấu trúc các nhóm còn lại giữ nguyên; các nhóm chỉ chứa tệp bị loại không còn nữa.

| Nhóm | Ứng dụng | Số mẫu |
|---|---|---|
| Biểu mẫu BHXH — Đơn vị, người tham gia | Văn bản | 6 (TK1-TS, TK3-TS, Mẫu số 2, 3, 4, Mẫu 01-ĐĐ) |
| Biểu mẫu BHXH — Nội bộ | Văn bản | 3 (C02-TS, C16-TS, Mẫu số 1) |
| Biểu mẫu BHXH — Bảng tính đơn vị, người tham gia | Bảng tính | 5 |
| Biểu mẫu BHXH — Bảng tính nội bộ | Bảng tính | 19 |

Gõ "BHXH" trong Trình quản lý mẫu vẫn ra đủ 33 mẫu, vì cả 4 nhóm đều mang tên "Biểu mẫu BHXH — …". Patch tìm kiếm giữ
nguyên.

**Mẫu 01-ĐĐ là mẫu điền nên được giữ.** Đây là công văn có chỗ trống cho:
- tên cơ quan BHXH, số văn bản "Số …… BHXH/QLT", địa danh và ngày "………, ngày ….. tháng…… năm 20...";
- tên đơn vị (1), mã số (2), địa chỉ (3), số điện thoại;
- tháng của C12-TS (4);
- số tiền chậm đóng và trốn đóng, số ngày chậm đóng và trốn đóng, số tiền xử lý hành vi chậm đóng và trốn đóng;
- cơ quan BHXH quản lý (5).

Cuối tệp có đoạn ngắn "Hướng dẫn lập" giải thích các chỗ (1) đến (5). Đoạn này có sẵn trong bản ban hành nên tôi giữ nguyên.
Mẫu 01-ĐĐ được xếp vào nhóm "Đơn vị, người tham gia" (Văn bản), theo đúng `nhom_doi_tuong` của nó.

**24 tệp loại khỏi gói, không phải 25.** Bảng phân loại có 25 tệp "van-ban"; Mẫu 01-ĐĐ được giữ nên còn 24 tệp bị loại. Cả 24
tệp vẫn nằm trong `templates/bhxh/phan-loai-bhxh.json`, có thêm `"loai_khoi_goi": true` và `ly_do_loai_khoi_goi`. Bước nhập bỏ
qua các tệp này; các `.ott`/`.ots` tương ứng đã xóa khỏi `templates/bhxh/` và khỏi catalog. Danh sách:
- *Mau bieu don vi nguoi tham gia/*: 3a. HD Mau D02-LT.docx; 4a. HD Mau  D05-TS.docx; 5a. HD Mau D06-TS.docx;
  9a. HD Mau D09-TS.docx; 10a. HD Mau C12-TS.docx
- *Mau bieu noi bo/*: 12a. HD Mau D15-TS.docx; 15a. HD Mau C09-TS.docx; 16a. HD Mau C18-TS.docx; 17a. HD Mau C21-TS.docx;
  18a. HD Mau C69-HD.docx; 19a. HD Mau C83-HD.docx; 20a. HD Mau D11-TS.docx; 21a. HD Mau B01-TS.docx; 22a. HD Mau B02-TS.docx;
  23a. HD Mau B03-TS.docx; 24a. HD Mau B04-TS.docx; 25a. HD Mau B05-TS.docx; 26a. HD Mau B06-TS.docx; 27a. HD Mau B09-TS.docx;
  28a. HD Mau B10-TS.docx; 29a. HD Mau B03-BHYT.docx; 31a. Mau B15-UQ.docx (cũng là hướng dẫn lập B15-UQ);
  33a. HD Mau D16-TS.docx
- Phu luc_ DM mau bieu.xlsx (danh mục tra cứu)

**Trả lời các câu hỏi cũ:**
1. **Giấy phép:** chủ dự án xác nhận. Giữ `LicenseRef-VN-Official-Document`, ghi nguồn trong catalog và manifest;
   `docs/TEMPLATES.md` ghi rõ việc xác nhận ngày 2026-12-04.
2. **Số quyết định:** giữ 366/QĐ-BHXH ngày 29/4/2026 làm nguồn.
3. **Gom nhóm:** không gộp thêm; còn 4 nhóm như bảng trên.
4. **B16-TS:** giữ số minh họa 3, 1, tổng 6 và nhãn "Mẫu B16a-UQ" như bản ban hành; đã ghi trong docs.
5. **Chiều cao hàng:** giữ cố định như bản in gốc.
6. **Liên kết thuvienphapluat.vn:** đã bỏ.
   - Chữ "Luật Bảo hiểm xã hội" giữ nguyên, chỉ bỏ liên kết và kiểu chữ liên kết.
   - Bỏ luôn các dấu trang `tvpllink_*` mà trang đó để lại trong Mẫu 01-ĐĐ và TK3-TS.
   - Liên kết baohiemxahoi.gov.vn trong Mẫu số 4 giữ lại.

   Quy tắc này nằm trong `official.normalize`, nên chạy lại bước nhập cũng cho cùng kết quả. Bộ kiểm giờ chỉ chấp nhận liên
   kết văn bản tới `*.gov.vn`.

**Thay đổi mã:**
- `import-bhxh-forms.py`: bỏ qua bản ghi `loai_khoi_goi`, gom 4 nhóm theo ứng dụng và nhóm đối tượng. Lần chạy sau dùng
  `--classification templates/bhxh/phan-loai-bhxh.json`.
- `official.py`: `OFFICIAL_COUNTS` = 9 Văn bản, 24 Bảng tính; thêm bước bỏ liên kết ngoài `*.gov.vn`.
- `catalog.json` và `docs/TEMPLATES.md` cập nhật số lượng mẫu và nhóm.
- `test_templates.py`: kiểm 33 mẫu, 24 tệp bị loại, 4 nhóm, các tệp bị loại không còn trong gói, và liên kết chỉ tới
  `*.gov.vn`.

**Kiểm tra:**
- `check-templates --rebuild-check`: PASS, 84 mẫu HST và 33 biểu mẫu, hai lần sinh cùng SHA-256.
- `test_templates`, `test_templates_multipage`, `test_license_policy`, `test_patch_series_complete`: OK.
- Sau khi bỏ liên kết, Mẫu 01-ĐĐ và TK3-TS được đóng gói lại bằng đúng bước đã dùng cho cả 57 tệp, nhưng **chưa mở lại bằng
  soffice**: tôi đã xóa bản HST tạm. Lần thử tiếp theo trên bản build cần mở hai mẫu này.

**Còn lại:** build rc lần hai rồi thử trên HST5/HST3, khoảng 30–45 phút:
- gõ "BHXH" trong Trình quản lý mẫu, phải ra 33 mẫu;
- tạo văn bản từ TK1-TS và Mẫu 01-ĐĐ, tạo bảng tính từ D02-LT;
- lưu DOCX/XLSX rồi mở bằng Word/Excel.

Không còn câu hỏi mở.

Status: DONE
