# 1.0.6 nhóm mẫu và backstage (việc 1, 3, 4, 7a, 11, 12) và lõi Calc không in trang chỉ có hàng/cột ẩn

**Status: DONE_WITH_CONCERNS.** Phần C++ chưa được build, đang chờ rc: VM103 đã bị xóa và điều phối viên cấm build Linux trên DevServer.

Nhánh `feat/106-templates-backstage` tách từ `origin/main` @ 8a23b05a, đã đẩy, đầu nhánh `f80b4868` (đợt 2, 05/12 tối: B01-TS và lõi Calc). Chưa gộp main hay rc. VERSION, web và tag không đổi.

## Kết quả từng mục

| Mục | Kết quả | Bằng chứng | Trạng thái |
|---|---|---|---|
| 1. Dòng gợi ý của "Mẫu của tôi" khi rỗng bị cắt | Chuỗi rút còn "Chưa có mẫu: Lưu thành ▸ Lưu thành mẫu" (38 ký tự, trước là 71). Cột "Mẫu" rộng 42 chữ số như cũ, hoặc nới bằng độ rộng dòng gợi ý cộng lề nếu dòng gợi ý dài hơn. | Ảnh trước: `assets/template-save-visible-105/after/01-new-page-empty-swriter.png` (bị cắt ở "…chọn một định dạn"). Có test đọc patch. | Mã xong, **chưa build** |
| 3. Mẫu .dotx/.xltx/.potx hiện tên kèm đuôi | Nguyên nhân nằm ở `doctemplates.cxx` `addFsysGroup`: hàm truyền tên tệp vào `getTitleFromURL`, và với OOXML (không đọc được thuộc tính tài liệu) tên này được giữ nguyên, đuôi vẫn còn. Đã sửa để hàm bắt đầu từ tiêu đề rỗng. Hai mẫu cùng tên trong một thư mục (X.ott và X.dotx) vẫn hiện cả hai: mẫu thứ hai giữ tên tệp, vì dịch vụ phân biệt mục theo tiêu đề. | Ảnh trước: `…/after/18-templates-dialog-my-templates.png` ("Mau DOTX van ban.dotx", "Mau XLTX bang tinh.xltx"). CppUnit mới `testOoxmlTemplateIsListedWithoutExtension`. | Mã xong, **chưa build** |
| 4. Gõ "X.dotm" ghi đè "X.dotx" mà không hỏi | `GetUnconfirmedReplaceURL()` phát hiện tệp có đuôi chuẩn đã tồn tại. Khi đó hiện câu hỏi có sẵn bản dịch: "Một mẫu có tên X.dotx đã tồn tại trong Mẫu của tôi. Bạn có muốn ghi đè…", mặc định chọn Không. Chọn Không thì hộp lưu mở lại đúng tên và thư mục đó; Hủy thì không lưu gì. | CppUnit mới `testReplacingTheCanonicalTemplateIsAsked` (hiện có, viết hoa, gõ đúng tên chuẩn, chưa có, đã xóa, định dạng một đuôi). | Mã xong, **chưa build** |
| 7a. `testSavedTemplateIsListed` luôn hỏng (regions: 0) | **Nguyên nhân thật** (đọc `test/source/bootstrapfixture.cxx`): bản dựng test chỉ đăng ký nhà cung cấp nội dung `file` và `vnd.sun.star.tdoc`. Dịch vụ mẫu lưu danh sách trong `vnd.sun.star.hier`, nên không tạo được gốc và liệt kê 0 thư mục. Lỗi nằm ở môi trường test, không phải test sai. `setUp` nay đăng ký `HierarchyContentProvider` giống cấu hình UCB của office. Test cũng khẳng định trước là dịch vụ có liệt kê thư mục (`CPPUNIT_ASSERT_GREATER(0, GetRegionCount())`), để không thể đạt nhờ nhầm. Không xóa hay nới assert nào. | Log cũ `/data/hst-build-queue/out/q261204-222112-bc3f/test-logs/…` | Mã xong, **chưa chạy** |
| 11a. Nút "Lưu thành mẫu" ở trang Lưu thành | Nút `saveastemplate` nằm cạnh "Duyệt" và gọi `.uno:SaveAsTemplate`, trong đó "Mẫu của tôi" đã được chọn sẵn từ 1.0.5. Có chú giải. Nhãn vi không có dấu "…" theo quy tắc 06/11. | Có test đọc patch. | Mã xong, **chưa build** |
| 11b. Hộp Lưu thành chung chọn kiểu mẫu thì chuyển sang thư mục mẫu | `FileDialogHelper`: trong hộp lưu (không áp cho hộp xuất), đổi bộ lọc sang kiểu mẫu thì `setDisplayDirectory(GetUserTemplateFolder())`; đổi lại kiểu tài liệu thì về thư mục trước đó. Kiểu có sẵn lúc mở hộp giữ nguyên thư mục, để mẫu đang sửa được lưu tại chỗ của nó. Hộp nội bộ của office (fpicker/office) trước đây không báo khi đổi bộ lọc và bỏ qua `setDisplayDirectory` khi đang mở; nay sửa cả hai. | Có test đọc patch. | Mã xong, **chưa build**. Windows/GTK/macOS: xem "Còn hở" |
| 12. BHXH B09-TS trang 3 trắng, B02-TS trang chỉ có viền | **B09-TS**: ẩn thêm hai hàng trống 33–34 của "Mẫu B09b-TS", còn **2 trang**. **Không đặt vùng in A1:H32**, vì làm vậy thì hàng 35–45 (danh mục BHXH đang ẩn) không bao giờ in được kể cả sau khi bỏ ẩn. Với cách đã chọn, bỏ ẩn 35–45 thì chúng in ở trang 3 (đã đo: 3 trang, có chữ). **B02-TS**: kiểu trang chung đổi từ 50 % sang "vừa 1 trang chiều ngang", chiều dọc tự do: **24 → 12 trang**, không mất hàng hay cột nào, tỉ lệ thực khoảng 45–47 %. Chữ, ô, định dạng, chiều cao hàng và độ rộng cột không đổi. | Ảnh và PDF trước/sau: `plans/reports/assets/106-templates/`. B09 trang 1–2 trùng từng điểm ảnh với trước; chữ PDF giống hệt. Test Python 6 ca; `check-templates.py --rebuild-check` PASS. | **Xong, đã kiểm** bằng .deb rc 1.0.5 |
| 12b. B01-TS (chủ dự án quyết đợt 2) | Áp cùng cách "vừa 1 trang chiều ngang" cho cả ba trang tính (A4 dọc, tệp gốc 90 %). Cột G "Chuyển kỳ sau" không còn in sang trang riêng: **52 → 42 trang**. Tập từ trong PDF giữ nguyên; chỉ mất vài mảnh chữ bị cắt ở mép trang cũ ("Na", "THA"…). B02-TS giữ cách cũ theo quyết định. | `assets/106-templates/b01-*.png`, `bhxh-b01-ts-*.pdf`. Test Python mở rộng cho B01; `--rebuild-check` PASS. | **Xong, đã kiểm** bằng .deb rc 1.0.5 |
| Lõi Calc: trang chỉ có nội dung ở hàng hoặc cột ẩn | Xem mục "Lõi Calc" bên dưới. Patch `hst-sheets-skip-pages-of-hidden-content.patch` kèm `CppunitTest_sc_hst_print_hidden_content` (5 test). | Tệp tối thiểu và PDF: `assets/106-templates/calc-hidden-minimal/` | Mã xong, **chưa build** |

## Lõi Calc: trang chỉ có nội dung ở hàng hoặc cột ẩn (đợt 2)

### Chứng minh nguyên nhân bằng tệp tối thiểu

Tôi dựng các tệp bằng UNO trên .deb rc 1.0.5, chèn ngắt trang thủ công, rồi đếm số trang in và số trang PDF:

| Tệp | Số trang | Nhận xét |
|---|---|---|
| A1 "x", ngắt trước hàng 2, A3 có chữ, hàng 3 ẩn | **2** | Trang 2 không có chữ nào (`pdftotext` ra 0 ký tự) |
| Như trên nhưng không có chữ ở A3 | 1 | Trang trống vốn đã bị bỏ |
| Như trên, A3 hiện | 2 | Đúng |
| Ngắt trước B và D, C1 có chữ, cột C ẩn, D1 "y" | **3** | Trang B:C trắng |
| Như trên, C rỗng | 2 | |

- **Nguyên nhân**: `ScDocument::IsPrintEmpty` (`sc/source/core/data/documen9.cxx`) gọi `IsBlockEmpty` trên toàn vùng của trang. `IsBlockEmpty` tính cả ô của hàng và cột ẩn, nên chữ nằm ở đó làm trang "không trống" và trang vẫn được in. Tùy chọn "Không in trang trống" (bật mặc định) không bỏ được trang này.
- Vùng in tự động (`ScTable::GetPrintArea`) bỏ qua dữ liệu của cột ẩn nhưng vẫn tính dữ liệu của hàng ẩn. Vì thế hàng ẩn ở cuối trang tính (như B09-TS) sinh thêm trang trắng ở cuối.

### Hành vi Excel tôi đối chiếu

- Excel không in hàng và cột ẩn. Excel không tạo trang chỉ để in phần ô ẩn: một trang không có gì nhìn thấy thì không có trong bản in hay PDF.
- Excel vẫn in trang có ô hiện mang viền hoặc màu nền. Hàng lặp đầu trang chỉ in kèm theo trang có nội dung của riêng nó.
- Đây là hành vi đã biết của Excel. **Tôi chưa chạy Excel thật để đối chiếu**, vì không được dùng các máy HST. Khi kiểm rc trên Windows có Office nên chạy lại hai tệp `row-break-then-hidden-row-text.ods` và `col-break-hidden-col-text-in-middle.ods` (lưu thành .xlsx) bằng Excel.

### Cách sửa

Patch mới `hst-sheets-skip-pages-of-hidden-content.patch` nằm cuối `series`.

**`IsContentOnlyInHiddenCells()`**
- Hàm mới trong `documen9.cxx` và `document.hxx`. Nó chỉ trả về đúng khi mọi chữ và viền của trang đều nằm ở hàng hoặc cột ẩn.
- Ở các khối ô nhìn thấy (đoạn hàng hiện × đoạn cột hiện) không được có nội dung, viền, bóng, định dạng có điều kiện hay thuộc tính nhìn thấy nào (gồm nền, qua `ScPatternAttr::IsVisible`).
- Toàn vùng không được có ô gộp. Lý do: ô gộp bắt đầu ở ô ẩn vẫn có thể hiện ở ô bên cạnh.
- Toàn vùng không được có ghi chú ô. Lý do: ghi chú có thể được in kèm trang.

**`IsPrintEmpty`**
- Chỉ đổi đúng một điều kiện: khi có chữ hoặc viền mà tất cả đều ở ô ẩn thì trang được coi như trống.
- Các bước kiểm sau đó giữ nguyên: đối tượng vẽ (ảnh, biểu đồ, hình) và chữ tràn từ ô bên trái.
- Các trường hợp còn lại giữ đúng hành vi cũ: trang trống thật vẫn bị bỏ; trang có nội dung hiện vẫn được in.

**Xem trước ngắt trang** (`printfun.cxx` FillPageData, `pagedata.cxx/.hxx`, `gridwin4.cxx`)
- Trước đây chế độ này đánh số cả những trang không in (kể cả trang trống trong upstream). Nay mỗi trang mang cờ "không in", nên số trang khớp với bản in. Trang không in thì không có số.
- `ScPrintRangeData` và `ScPageBreakData` được xuất (`SC_DLLPUBLIC`) để test đọc được.
- Không phải sửa gì cho số trang khi in, xem trước khi in và xuất PDF: cả ba đều đếm theo danh sách trang của `ScPrintFunc`.

### CppUnit `CppunitTest_sc_hst_print_hidden_content` (mới, đã đăng ký trong `Module_sc.mk`)

- Mỗi ca dùng một sổ mới. Số trang được đếm bằng `XRenderable` cả khi in (`IsPrinter`) lẫn khi xuất PDF.
- Các ca:
  - hàng ẩn;
  - danh sách ẩn ở cuối giống B09;
  - cột ẩn ở giữa, kèm số trang ở Xem trước ngắt trang ("1 -1 2", bỏ ẩn thì "1 2 3");
  - giữ trang khi có viền, nền, hình vẽ, ô gộp hoặc ghi chú;
  - chữ tràn từ A sang trang B:C có vùng in đặt tay;
  - vùng in đặt tay;
  - hàng lặp đầu trang.
- Trước bản sửa, các ca "1 trang" ra 2 hoặc 3 trang, nên test bắt được lỗi.

### Rủi ro hồi quy và cách kiểm trên rc

- **Rủi ro**: trang nào trước đây in ra trắng (chỉ có ô ẩn) nay không in nữa, kéo theo số trang và tổng số trang đổi. Đây là thay đổi chủ ý.
- **Rủi ro nhỏ hơn**: bảng có rất nhiều hàng bị lọc hoặc ẩn xen kẽ thì mất thêm thời gian khi đếm trang, vì hàm duyệt từng đoạn hàng hiện. Hàm chỉ chạy với những trang có nội dung, và dừng ngay ở khối hiện đầu tiên có chữ.
- **Cách kiểm trên rc**:
  - chạy `CppunitTest_sc_hst_print_hidden_content` và `sc_pdf_export`;
  - in thử và xuất PDF B09-TS từ tệp xlsx gốc (trước ra 3 trang, nay phải ra 2);
  - mở một bảng có lọc tự động và xem Xem trước khi in, Xem trước ngắt trang;
  - đối chiếu số trang ở chân trang với số trong Xem trước ngắt trang.
- **Chỗ có thể xung đột với `feat/106-sheets-pdf-footer`**:
  - Hai nhánh không sửa chung tệp nguồn nào. Nhánh kia sửa `docsh4`, `hstpagenumbers`, `prevwsh`, `scpdfexport.cxx` và `filter/pdf`. Nhánh này sửa `documen9`, `document.hxx`, `printfun`, `pagedata`, `gridwin4` và `Module_sc.mk`.
  - Thử gộp (`git merge-tree`) chỉ vướng ở các dòng cuối của `series`; giữ cả hai khối là được.
  - `printfun.cxx` vốn đã có bản sửa đầu/chân trang của `hst-sheets-page-number-toggle.patch` (đã phát hành). Nếu nhánh kia sau này sửa `ScPrintFunc::FillPageData` hoặc `InitParam` thì phải áp lại với fuzz 0.

## Cách làm và kiểm thử

- **Patch mới, nối cuối `series` theo thứ tự**: `hst-template-test-hierarchy-provider`, `hst-backstage-save-as-template-button`, `hst-template-empty-hint-fits`, `hst-template-ooxml-title-no-extension`, `hst-template-save-replace-query`, `hst-save-as-template-folder`, rồi `hst-sheets-skip-pages-of-hidden-content` (đợt 2). Không sửa patch cũ nào.
- **Áp series với fuzz 0** trên cây dựng từ `/data/hst-upstream/dl-26.8.3.1/*.tar.xz`, gồm các tệp series chạm, sfx2, include/sfx2, fpicker/office và các tệp dictionaries/translations liên quan. Cây đặt trong scratchpad, không dùng `/data/hst-upstream/libreoffice-26.8.3.1`.
  - Kết quả: **635/635 patch áp sạch, không cảnh báo**. Đợt 2 dựng lại cây mới và áp lại: **636/636 patch sạch**.
  - Cây áp xong trùng hoàn toàn với cây tôi đã sửa rồi tạo patch.
- **Rà biên dịch bằng đọc header** (không build được):
  - Đã đối chiếu chữ ký `weld::Widget::get_pixel_size` và `get_approximate_digit_width` (trả về float, đã ép kiểu tường minh), `Application::CreateMessageDialog`, `weld::MessageDialog`, `INetURLObject` (`removeSegment`, `removeFinalSlash`, `getFSysPath(FSysStyle::Detect)`, `operator==`), `SfxDocumentTemplates::GetRegionCount() const`, `ucb::UniversalContentBroker::create`, `registerContentProvider`, các virtual của `SvtFileDialog_Base`, `m_bIsInExecute` và `m_pCurrentAsyncAction`.
  - Đã bỏ một ép kiểu `bool(...)` thừa mà loplugin có thể bắt.
  - Đợt 2 đã đối chiếu:
    - `RowHidden`/`ColHidden` (khi thất bại, `pLastRow`/`pLastCol` vẫn được đặt hoặc giữ nguyên, nên vòng lặp luôn tiến);
    - `HasHiddenRows`, `IsNotesBlockEmpty`, `ScDocAttrIterator` (cần `ScDocument&`, nên dùng `const_cast` khi chỉ đọc), `HasAttrFlags` (cờ kiểu `o3tl`);
    - các member public của `PrintPageRanges`;
    - `SvxBorderLine`, `SvxBoxItem::SetLine`, `SvxBrushItem(Color, nWhich)`, `ScPostIt::SetText`, `OUStringBuffer::append(sal_Int64)`;
    - `UnoApiTest::dispose`, vì `loadFromURL` khẳng định chưa có tài liệu nào đang mở.
- **Python**:
  - `tests.unit.test_bhxh_print_pages` (mới, 6 ca, đợt 2 thêm B01), `test_sheets_skip_hidden_pages_patch` (mới, 4 ca), `test_template_save_backstage_patches` (mới, 7 ca), `test_templates`, `test_templates_multipage`, `test_patch_series_complete`, `test_vi_no_ellipsis`, `test_license_policy`, `test_apply_patches_check`: **đạt**.
  - Toàn bộ `tests/unit`: xem dòng cuối mục này.
- **Giao diện thật**:
  - Phần dữ liệu (việc 12) được kiểm bằng .deb rc 1.0.5 (`q261204-234233-1b87`) không cài đặt: chạy headless qua UNO, đếm trang khi in, xuất PDF, so ảnh từng trang.
  - Phần C++ **chưa có ảnh "sau"**, vì không có bản build. Ảnh "trước" của việc 1 và 3 lấy từ báo cáo 1.0.5 nêu trên, nên tôi không chạy lại Xvfb trên DevServer đang quá tải.
- **Docs**: thêm mục in của B09/B02 vào `docs/TEMPLATES.md` (Biểu mẫu BHXH).
- **Toàn bộ `tests/unit`** chưa chạy xong: bị giới hạn 900 giây cắt ngang, vì DevServer đang quá tải (load khoảng 70). Tôi không chạy lại. Các bộ test liên quan nêu trên đều đạt.

## Commit (mỗi việc một commit)

- `79e592e3` fix(templates): BHXH B09-TS / B02-TS. Gồm `scripts/templates/bhxh_print.py` mới; `normalize` gọi nó để lần nhập lại sau vẫn giữ bản sửa, và trình kiểm từ chối mẫu thiếu bản sửa.
- `e4166991` test(templates): 7a
- `5b8b5b63` feat(backstage): 11a
- `667c0e9e` fix(backstage): 1
- `53b593c1` fix(templates): 3
- `d766e1f0` fix(backstage): 4
- `7033b15a` feat(save-as): 11b
- `c135c2df` test(templates): test đọc các patch mới
- `45a5c84f` fix(templates): B01-TS vừa 1 trang chiều ngang (đợt 2)
- `f80b4868` fix(sheets): không in trang chỉ có nội dung ở hàng hoặc cột ẩn (đợt 2)
- `b5f6ab8e` fix(sheets): Xem trước ngắt trang chỉ đánh số trang được in (đợt 3, sửa thẳng patch chưa phát hành)

## Đợt 3: Xem trước ngắt trang đánh số không khớp bản in (HST3, MSI tmp/trial-106 @ e26845a8)

- **Nguyên nhân**: `ScTabView::UpdatePageBreakData` (tabview2.cxx) dựng `ScPrintFunc` có `pPageData`. Khi đó `InitParam` đặt `aTableParam.bSkipEmpty = false` (thượng nguồn: "chỉ ngắt trang mới đáng kể"). Bản trước của tôi chỉ đánh dấu trang bị bỏ khi `bSkipEmpty` đúng, nên ở Xem trước ngắt trang không trang nào bị đánh dấu. Kết quả: trang chỉ có hàng ẩn vẫn mang "Trang 2", và trang sau thành "Trang 3", trong khi PDF và Xem trước khi in (dựng không có page data, `bSkipEmpty` theo tùy chọn in) chỉ có 2 trang. Lỗi không do cache: `UpdatePageBreakData` dựng lại page data mỗi lần. Ẩn tay hay ẩn do lọc đều đi qua `RowHidden`, nên đi cùng một đường. Vùng in đặt tay cũng vậy.
- **Cách sửa** (`FillPageData`): cờ bỏ trang theo `aTableParam.bSkipEmpty`, hoặc khi có page data thì theo `ScModule::GetPrintOptions().GetSkipEmpty()` (mặc định bật, chính là tùy chọn bản in dùng). Cách kiểm giống `PrintPageRanges::calculate`: `IsPrintEmpty` cho cả dải hàng, rồi `lcl_SetHidden` cho từng trang theo cột. Không còn dựa vào `m_xPageRows`, vốn rỗng khi `bSkipEmpty` tắt.
- **CppUnit**: `testHiddenRowsOnlyPageIsNotPrinted` thêm phần kiểm Xem trước ngắt trang. Có hàng ẩn: "1 -1". Đúng kịch bản tester (thêm một trang hiện sau trang ẩn): in ra 2 trang và xem trước là "1 -1 2". Bỏ ẩn: "1 2". Kiểu B09: "1 -1". Ca cột ẩn "1 -1 2" có từ trước; với bản cũ ca này cũng sẽ hỏng, nhưng chưa từng chạy vì chưa build.
- **Kiểm**: áp 636/636 patch với fuzz 0 trên cây dựng từ tarball, kết quả trùng cây scratch. Ba bộ test Python liên quan (17 test) đều đạt. Chưa build: C++ chờ rc. Trên rc cần kiểm lại trên HST3: số trang của Xem trước ngắt trang phải bằng "Trang x / N" của Xem trước khi in và bằng số trang PDF.
- **Ngoại lệ còn lại**: nếu người dùng tắt "Bỏ trang trống" ngay trong hộp In cho một lần in (khác tùy chọn đã lưu), Xem trước ngắt trang vẫn đánh số theo tùy chọn đã lưu.

## Còn hở

- **Chưa build và chưa chạy CppUnit.** Cần chạy khi có rc 1.0.6:
  - `CppunitTest_sfx2_hst_backstage_templates`: 7 test. `testSavedTemplateIsListed` lần đầu chạy thật sau sửa 7a, nên có thể lộ ra lỗi khác của dịch vụ mẫu trong môi trường test. Nếu lỗi, log nay sẽ cho thấy `regions` khác 0.
  - `CppunitTest_sc_hst_print_hidden_content`: 5 test của lõi Calc, gồm phần kiểm số trang của Xem trước ngắt trang thêm ở đợt 3.
  - Kiểm giao diện các việc 1, 3, 4, 11a, 11b. Có thể mở rộng `tests/runtime/check-template-save-visible.py`.
- **Việc 11b theo từng hệ điều hành:**
  - Linux plugin gen (hộp nội bộ) và Windows: theo mã nguồn thì chạy. Hộp Vista gửi `LISTBOX_FILTER` qua `OnTypeChange`, và `SetFolder` có tác dụng khi hộp đang mở.
  - Windows có một giới hạn: khi đang mở, `getDisplayDirectory` trả về thư mục lúc mở hộp chứ không phải thư mục người dùng vừa duyệt tới. Vì vậy, đổi lại kiểu tài liệu thì hộp quay về thư mục ban đầu.
  - GTK3 trên Ubuntu: chưa kiểm.
  - macOS NSSavePanel: chưa rõ có báo đổi bộ lọc và có nhận đổi thư mục khi đang mở hay không. Nếu không thì hành vi giữ như cũ, không gây hỏng.
- **Việc 3 với hồ sơ cũ:** mẫu đã lưu ở 1.0.5 hết đuôi khi dịch vụ mẫu đọc lại thư mục. Việc này xảy ra khi thư mục mẫu đổi, ví dụ lưu thêm một mẫu. Nếu không có gì đổi, tên kèm đuôi có thể còn tới lần cập nhật kế tiếp.
- **`scripts/check-authored-lines.py`** báo `official.py` dài quá 199 dòng. Tệp vốn đã 304 dòng; tôi chỉ thêm 3 dòng gọi sang module mới. Các nhánh BHXH trước cũng sửa tệp này.
- **Tài nguyên:** cả hai đợt đều không gửi job build nào và không dùng HST1, HST3, HST4, HST5. Đã gỡ worktree `/home/wt/106-templates` (tạo lại cho đợt 2, rồi gỡ lại), cây scratch và mọi soffice của tôi.

## Câu hỏi

Ba câu của đợt 1 (giữ cách in của B02, áp cho B01, sửa lõi Calc) đã được chủ dự án trả lời và tôi đã làm ở đợt 2.

1. **B09-TS**: lõi Calc mới cũng bỏ được trang 3. Có giữ thêm bản sửa ở dữ liệu mẫu (ẩn hàng 33–34) không? Tôi đề nghị giữ, vì nó vô hại và giúp người mở mẫu bằng phần mềm khác.
2. **Ô gộp và ghi chú nằm ở ô ẩn**: tôi để như cũ (vẫn in trang), cho an toàn. Có cần xử lý kỹ hơn không?
