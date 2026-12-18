# Chú giải ribbon đầy đủ (1.0.2): báo cáo, 15/11/2026 07:20

Agent: fullstack-developer. Nhánh `feat/ribbon-tooltips`, đầu nhánh `dbfcb8d7`, tách từ `origin/feat/ribbon-adaptive`. Báo cáo này ghi lại trạng thái, không phải tài liệu sản phẩm.

## Kết quả

Khi rê chuột lên một nút ribbon, chú giải hiện tên lệnh in đậm, phím tắt trong ngoặc (nếu có) và một câu tiếng Việt nói lệnh làm gì. Cả 576 câu đều ngắn hơn 90 ký tự. Mọi lệnh trên ribbon của Writer, Sheets, Slides và Draw đều có câu mô tả, kể cả thẻ ngữ cảnh. Danh sách ngoại lệ đang rỗng.

Nhánh đã qua chuyến tàu `train/1.0.2-018` ở cả Linux và Windows, với MSI `q261115-061331-2bee`. Tôi chưa merge và chưa đẩy lên main.

## Thiết kế

- **Một nguồn dữ liệu:** `data/ribbon/tooltip-descriptions.json` ánh xạ lệnh `.uno` sang câu mô tả, gồm `en` (msgid) và `vi`. Có thể ghi đè riêng cho từng ứng dụng (`app_descriptions`) và có mục `except` cho lệnh cố ý không có câu.
  - `scripts/patches/generate-ribbon-tooltips.py` sinh `hst-ribbon-tooltip-descriptions.patch`. Patch này tạo bảng `HstRibbonTooltipTable.hrc` và nối các câu tiếng Việt vào cuối `translations/source/vi/sfx2/messages.po` của tarball gốc.
  - Không sửa tệp `.ui` nào. Các nút đã có dòng `hst-ribbon-description` trong `.ui` thì giữ nguyên dòng đó.
- **Tra cứu lúc rê chuột:** `NotebookbarToolBox::RequestHelp` gọi `hst::ribbon::RequestRichHelp`. Hàm này lấy lệnh của nút và module của frame, rồi gắn câu mô tả vào dưới dòng "Tên (Phím tắt)". Lệnh không có câu thì chỉ hiện tên. Mẹo mở rộng (Shift+F1) và các ô nhập trong ribbon, như ô phông chữ, vẫn dùng chú giải riêng của chúng.
- **Cách vẽ:** dùng cờ mới `QuickHelpFlags::RichTitle`.
  - Windows, macOS và gen dùng chung `HelpTextWindow`: dòng đầu in đậm. Câu mô tả nằm một dòng nếu ngắn (khoảng 60 ký tự trung bình trở xuống) hoặc nếu tiêu đề gần rộng bằng nó. Câu dài hơn chia thành hai dòng gần bằng nhau.
  - Ở theme tối, tip dùng màu trình đơn của theme thay cho nền tooltip hệ thống (trên Windows nền này luôn sáng).
  - gtk3 dùng tooltip native qua `SalFrame::ShowRichTooltip`, đặt bằng `gtk_tooltip_set_markup`. Cả tiêu đề lẫn câu đều được thoát ký tự markup.
  - Độ trễ, vị trí và thời gian ẩn tip không đổi.
- **Patch ở cuối series:** `hst-ribbon-rich-tooltips.patch` (viết tay) và `hst-ribbon-tooltip-descriptions.patch` (sinh tự động). Đã thống nhất với agent ribbon (a5929feaeb646b622) để không đụng tệp của nhau.

## Tệp

- Patch:
  - `patches/libreoffice/hst-ribbon-rich-tooltips.patch` sửa `help.hxx`, `helpwin.hxx`, `help.cxx`, `salframe.hxx`, `gtkframe.hxx` và `gtkframe.cxx` (gtk3), `SidebarToolBox.cxx` và `Library_sfx.mk`; thêm mới `HstRibbonTooltip.hxx` và `HstRibbonTooltip.cxx`.
  - `patches/libreoffice/hst-ribbon-tooltip-descriptions.patch`.
  - `patches/libreoffice/series`: thêm 2 dòng.
- Dữ liệu:
  - `data/ribbon/tooltip-descriptions.json`: 576 câu.
  - `data/ribbon/tooltip-inventory.json`: danh sách lệnh ribbon theo ứng dụng, sinh tự động.
- Script:
  - `scripts/ribbon/ribbon-tooltip-inventory.py` đọc cây đã fresh-apply và báo khi ribbon thay đổi.
  - `scripts/patches/generate-ribbon-tooltips.py`.
- Kiểm thử:
  - `tests/unit/test_ribbon_tooltips.py`.
  - `tests/runtime/check-windows-ribbon-tooltips.py`: kiểm tra trên Windows, rê chuột qua lớp nhập có kiểm soát.

## Kiểm tra

- **Unit test:** `test_ribbon_tooltips` có 9 test, đều đạt.
  - Nội dung kiểm: mọi lệnh ribbon của 4 ứng dụng có câu mô tả hoặc nằm trong ngoại lệ; câu tiếng Việt có dấu, không quá 90 ký tự, kết thúc bằng dấu chấm, viết "tệp tin", dùng dấu kiểu mới và không nhắc tên sản phẩm hãng khác; patch sinh ra khớp với dữ liệu; cả tiêu đề lẫn câu đều được thoát markup.
  - 295 test ribbon, series và patch liên quan cũng đạt. Kiểm tra số dòng tác giả báo 0 lỗi.
- **Fresh-apply** trên đầu nhánh cuối: kết thúc với 0. Tệp `.po` vi của sfx2 qua được `msgfmt --check`.
- **Dựng bản:** các bản dựng module Linux trên VM103 qua hàng đợi, ưu tiên 30, đều thành công (`q261115-011433-40f5`, `q261115-023613-db39`, `q261115-032620-b671`, `q261115-061327-c10a`). Chuyến tàu 016 (chỉ Windows; phần Linux lỗi do hạ tầng) và chuyến 018 (cả hai nền) đều đạt.
- **Linux**, chạy dưới Xvfb trên bản cài train-010 đã phủ overlay của nhánh. Ảnh ở `plans/reports/ribbon-tooltips-shots/`.
  - Trước khi sửa: hai dòng chữ thường, không in đậm, và chỉ khoảng 120 lệnh có câu mô tả (`linux-gtk3-truoc-*`, `linux-gen-truoc-*`).
  - gtk3, sau khi sửa: tên đậm và câu mô tả hiện đúng ở cả theme sáng lẫn theme tối Adwaita. Ở Slides, các câu lấy từ bảng mới hiện đúng: Dán đặc biệt, Thụt đầu dòng treo, Gạch đè, Xoay vòng kiểu chữ.
  - gtk3 ở 150 % và 200 %: tip vẫn gọn, câu nằm một dòng.
  - Giao diện tiếng Anh hiện câu tiếng Anh (`linux-gtk3-tieng-anh-*`).
  - gen ở 100 % và 150 %: tên đậm. Câu ngắn nằm một dòng; câu dài đi kèm tiêu đề dài cũng nằm một dòng.
- **Windows HST5**, chạy trong phiên console với khóa console. Hai lượt, mỗi lượt dưới 20 phút; khóa đã được trả, tỉ lệ màn hình không đổi.
  - MSI chuyến 016: lượt sáng đạt 4/5 (lỗi còn lại là do phép dò của kịch bản, đã sửa), lượt tối đạt 3/3. Phát hiện tip vẫn nền vàng ở chế độ tối, và câu dài sinh dòng mồ côi. Cả hai đã sửa trong `dbfcb8d7`.
  - MSI chuyến 018: lượt sáng 3/3 và lượt tối 3/3. Ở chế độ tối, tip có nền tối, chữ sáng và viền xám. Câu 74 ký tự nằm trọn một dòng.
  - Bằng chứng: `windows-hst5-*.png` và các tệp `windows-hst5-018-*-results.json`.
- **Dọn dẹp:** đã dừng Xvfb :188 do tôi khởi động và xóa thư mục tạm trên /data. Trên HST5 đã xóa ảnh cài và MSI; `D:\hst-test\rtips` chỉ còn `repo` và `.hst-owner`.

## Lưu ý và giới hạn

- Câu ước tính ban đầu khoảng 160. Thực tế các thẻ ribbon có 665 lệnh khác nhau, trong đó 120 lệnh đã có câu sẵn trong `.ui`. Vì vậy tôi viết thêm khoảng 546 câu để phủ hết, kể cả thẻ ngữ cảnh.
- Một số tiêu đề dài là nhãn sẵn có từ upstream, ví dụ "Sao chép định dạng (nhấp đúp và Ctrl hoặc Cmd để thay đổi cách hoạt động)". Khi đó tip rộng theo tiêu đề. Rút gọn nhãn này không thuộc phạm vi nhánh.
- Backend gen của Linux không có chế độ tối: cả giao diện lẫn tip đều sáng, nên vẫn khớp nhau.
- macOS dùng chung đường vẽ `HelpTextWindow` với Windows và gen, nhưng chưa chụp trên máy Mac.
- Hàng nút nhanh của chế độ ribbon thu gọn (`HstQuickToolBox`, nhánh ribbon-adaptive) chưa có tip đầy đủ. Agent ribbon sẽ gọi `hst::ribbon::RequestRichHelp` sau khi nhánh này được merge, nếu điều phối viên đồng ý.
- Trên HST5, cây accessibility qua UNO không trả về các nút ribbon, nên kịch bản Windows rê chuột theo toạ độ đọc từ ảnh `<app>-ribbon.png` (tuỳ chọn `--points`).

## Câu hỏi còn mở

- Điều phối viên có muốn rút gọn những nhãn upstream quá dài (như "Sao chép định dạng (…)") để tip gọn hơn không? Nếu có, nên làm trong một nhánh riêng về nhãn.
- Có cần chụp kiểm tra trên macOS trước bản 1.0.2 không, khi đã có máy Mac rảnh?

Status: DONE
Summary: Chú giải ribbon đầy đủ (tên đậm, phím tắt, một câu tiếng Việt) đã chạy trên gtk3, gen và Windows, phủ mọi lệnh ribbon của bốn ứng dụng bằng 576 câu từ một nguồn dữ liệu. Nhánh `feat/ribbon-tooltips` @dbfcb8d7 đã qua chuyến tàu 018 ở cả hai nền; tôi chưa merge.

## Cập nhật 15/11/2026 16:15: merge rc và chuyến tàu cuối

- **Merge rc vào nhánh** (commit merge, không force-push), nhánh giờ ở `896505a0`:
  - Merge `origin/rc/1.0.2-batch5` ở ba7ead07 (đã có feat/ribbon-adaptive), rồi ở 822978dd. Hai patch tooltip vẫn đứng cuối series.
  - Rc thêm hai lệnh ở thẻ ngữ cảnh: `.uno:HstPictureStyles` và `.uno:HstTableStyles`. Đã viết câu cho cả hai, nâng tổng số lên 578 câu.
- **Lý do bị loại khỏi chuyến 023:** `hst-backstage-print.patch` cũng nối vào cuối `.po` vi của sfx2. Hunk của tôi cũng neo ở cuối tệp và chỉ có ngữ cảnh phía trước, nên GNU patch đòi hunk nằm đúng cuối tệp.
  - Cách sửa: generator giờ chèn các câu ngay trước một mục gốc ở giữa tệp (`addtargetdialog|checkboxCaseSensitive`), có 3 dòng ngữ cảnh gốc ở mỗi phía. Không patch nào đụng mục này hay hai mục kề bên. Có unit test giữ điều kiện này.
  - Không chuyển sang `l10n/vi-overrides.jsonl` được, vì luồng đó chỉ thay msgstr của khoá đã có sẵn trong `.po`, còn các msgid của tôi đều mới.
- **Chuyến 027 hỏng ở Linux:**
  - Chuyến 029 (chỉ có nhánh tôi) qua ở cả hai nền, và chuyến 028 (không có nhánh tôi) cũng qua.
  - Nhánh đi chung, fix/extension-heap-corruption, chỉ đụng hai tệp sw, không có tệp nào chung với nhánh tôi.
  - Log trên dev server dừng giữa lúc `make` vừa khởi động lại với -j12 và không có dòng lỗi biên dịch. Vì vậy nhiều khả năng lỗi do hạ tầng.
  - Tôi không đọc được `build.log` trên VM103: hệ thống quyền chặn SSH bằng khóa của hàng đợi, và tôi không vòng qua.
- **Kết quả cuối:** `train/1.0.2-031` (base rc@15b5c9e3, đi cùng feat/ribbon-regrow-chain và feat/ribbon-g10-menus) đã qua ở Linux (`q261115-154507-05f4`) và Windows (`q261115-154507-a2a2`). Nhánh chờ integrator merge.
