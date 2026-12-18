# Pha 4a: phần máy tính năng 1.0.3

Cập nhật: 18/11/2026 (Asia/Saigon). Nhánh `feat/features-engine-1.0.3`, worktree `/home/wt-103-features`, gốc `b2dafdb6`. Commit cuối `bcaf27c8` (đã đẩy).

## 1. Định dạng banner chuẩn (xong)
- Lược đồ: trường mới `sizes` trong mỗi mục `banners-online.json`: đúng 3 phần tử 360/640/960 × 96, mỗi phần tử có `1x` và `2x` (720/1280/1920 × 192), ảnh PNG/JPG ≤ 300 KB, kích thước điểm ảnh chính xác. `schemaVersion` giữ 1, trường cũ `image` vẫn bắt buộc → bản 1.0.2 đọc được (đã thử bằng chính bộ phân tích của 1.0.2 tại 9aa9a2fd: chấp nhận manifest có `sizes`).
- Mã: `banner_sizes.py` (mới, kèm `fit_width()` = kích thước chuẩn lớn nhất vừa chỗ, tối thiểu 360, không kéo giãn), `banner_schema.py`, `banner_image.py` (khóa ảnh `640@2x`…). Không đụng bản vá banner, ribbon hay feed thật; client 1.0.3 chưa tải ảnh `sizes` (`image_specs` giữ nguyên, phần hiển thị thuộc pha 4b).
- Công cụ: `scripts/brand/validate-banner-manifest.py` (kiểm manifest + thư mục ảnh, `--require-sizes`; `--campaign DIR --id ID` kiểm bộ 6 tệp nhà quảng cáo nộp).
- Tài liệu: `docs/BANNER_ADVERTISER_SPEC.md` (tiếng Việt, cho nhà quảng cáo), thêm dòng `sizes` vào `docs/BANNERS.md`.
- Test: `tests/unit/test_banner_standard_sizes.py` (9 test); toàn bộ `test_banner*` 176 test đạt.
- Commit `d3799f9f`.

## 2. Trợ lý AI (máy xong, chờ nút ribbon)
- Kiến trúc (Python trong extension, theo mẫu tra cứu trích dẫn/báo lỗi):
  - `ai_providers.py`: OpenAI (Responses API `/v1/responses`, `store:false`), Gemini (`generateContent`), Claude (`/v1/messages`, `anthropic-version 2023-06-01`); đọc câu trả lời bỏ phần suy luận; ánh xạ lỗi (khóa sai, hết hạn mức, mô hình không có, chặn nội dung, mạng, quá giờ).
  - Mô hình (tra trang mô hình chính thức 18/11/2026): `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6-luna`, `gpt-6.2-astra`; `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`; `claude-sonnet-5-5`, `claude-haiku-5-5`, `claude-opus-5-5`. Nút "Tải danh sách" hỏi chính nhà cung cấp nên không phụ thuộc danh sách cứng.
  - `ai_http.py`: tiến trình riêng, chỉ HTTPS tới đúng host của nhà cung cấp đã chọn, không theo chuyển hướng, khóa chỉ qua stdin; `ai_client.py`: hạn 120 giây.
  - Khóa: `ai_keystore*.py`: Windows Credential Manager, Keychain macOS, Secret Service (libsecret) Linux qua ctypes; không có kho → kho mật khẩu HST chỉ khi có mật khẩu chính do người dùng đặt, nếu không thì chỉ giữ trong bộ nhớ tới khi đóng. Không bao giờ ghi khóa vào hồ sơ.
  - Cấu hình `ai.xcs` (`Enabled`=false, `Provider`="" mặc định; quản trị viên khóa được). Trang **Tùy chọn ▸ HST Office ▸ Trợ lý AI** (`dialogs/AI.xdl`, `ai_options.py`).
  - Lệnh `org.hst.office.ai:FormulaWrite`, `FormulaExplain` (Sheets), `Writing` (sửa chính tả, văn phong hành chính NĐ 30, rút gọn, tóm tắt, viết tiếp, dịch, yêu cầu riêng), `Help` (hỏi cách dùng), `Options`. Xám khi tắt. Menu HST ▸ Trợ lý AI.
  - Hộp thoại: điền sẵn vùng chọn/công thức, sửa được; "Xem nội dung sẽ gửi"; chỉ gửi khi bấm Gửi; chèn công thức (cú pháp Excel qua FormulaParser của tài liệu) / thay hoặc chèn sau vùng chọn trong 1 bước Undo "Trợ lý AI".
  - Không telemetry; `docs/PRIVACY.md`, `docs/EXTENSION_CONTRACT.md` đã cập nhật; `scripts/extension_content.py` cho phép mạng/ctypes đúng các tệp mới.
- Test: `tests/unit/test_ai_assistant.py` (20 test). `check-extensions.py`: PASS.
- Kiểm trên ứng dụng thật (HST 1.0.2 Linux giải nén + extension mới, chạy headless/Xvfb): 13/13 (lược đồ mặc định tắt, dịch vụ đăng ký, trạng thái lệnh tắt/bật, chèn 6 công thức Excel gồm SUMIF, VLOOKUP, mảng, tham chiếu trang tính tiếng Việt, 1 bước Undo). Gửi thật từ trong tiến trình office tới cả 3 API bằng khóa giả: nhận đúng lỗi "khóa không hợp lệ" (chứng minh TLS, định dạng yêu cầu, đọc lỗi). Ảnh: `/data/hst-agents/features-103/shots/` (trang Tùy chọn, hộp thoại công thức, hỗ trợ viết).
- Commit `dfc64def`; mục menu chuyển lên trước phần cuối cố định của menu HST trong `bcaf27c8`.
- Còn chờ: chưa thử với khóa thật (cần khóa của chủ sở hữu); kho khóa Windows/macOS chưa chạy trên máy thật (máy chủ không có Secret Service, đường dự phòng phiên đã kiểm).

## 3. In thành sách / PDF booklet (máy xong, chờ build)
- Nguyên nhân thiết kế: "Brochure" của Writer (`PrintProspect`) phụ thuộc máy in và chỉ Writer; bộ lọc PDF đã ghi từng trang thành metafile cho mọi loại tài liệu → sắp trang tại `filter/source/pdf/pdfexport.cxx`.
- `hst-pdf-export-booklet.patch` (cuối series): FilterData `Booklet` (+ `BookletKeepPageSize`), thêm trang trắng cho đủ bội 4, thứ tự gập giữa lật cạnh ngắn (8 trang: 8|1, 2|7, 6|3, 4|5); A4 → A4 ngang 2 trang A5. Ô "Booklet" trong hộp Xuất PDF (không lưu cấu hình), có tiếng Việt. Dùng được cho Writer/Sheets/Slides/Draw (cả PDF mở bằng Draw).
- Test: `CppunitTest_filter_pdf` (8 và 5 trang). Áp patch fuzz 0. Commit `9b0cbd99`.
- Giới hạn: tệp booklet không có tag/PDF/UA, liên kết, mục lục, chú thích, biểu mẫu (trang gốc không còn). In qua hộp In cũ: Brochure đã có sẵn trong lõi.

## 4. Bảng Sheets như Excel (máy xong, chờ build)
- Lõi 26.8 đã có: bảng = vùng CSDL có kiểu bảng, tham chiếu có cấu trúc, `ModifyDBData`. Còn thiếu: tự mở rộng, cột tính toán; `calculatedColumnFormula` bị bỏ qua (TODO khi xuất).
- `hst-calc-table-auto-expand.patch` (cuối series):
  - (a) nhập công thức vào một ô dữ liệu của cột trống hoặc đã có một công thức chung → điền cả cột (bước Undo riêng "Cột tính toán");
  - (b) nhập ở hàng ngay dưới (bảng không có hàng tổng) hoặc cột ngay phải → bảng mở rộng, mang định dạng, công thức cột, vùng lọc, tham chiếu `Table1[Cột]`; cột mới tên "Column4" nếu chưa đặt;
  - (c) mở rộng là 1 bước Undo riêng "Tự mở rộng bảng": Ctrl+Z giữ dữ liệu vừa nhập;
  - xuất .xlsx ghi `calculatedColumnFormula`.
  - Lệnh `.uno:HstTableAutoExpand`, `.uno:HstTableCalculatedColumns` (bật/tắt, cấu hình `Office.Calc/Input/…`, mặc định bật), `.uno:HstTableUndoAutoExpand`; trong menu Dữ liệu ▸ Bảng; nhãn tiếng Việt.
- Test: `CppunitTest_sc_hst_table_input` (7 test) + chạy lại `CppunitTest_sc_subsequent_export_test6`.
- Chưa làm: mở rộng khi dán/điền/API; cột tính toán Excel đã bị sửa tay một ô thì không còn nhận ra; thử Excel mở tệp xuất trên HST5.

## 5. Định dạng công thức hoá học (xong, đã kiểm trên HST thật)
- **Lệnh: `org.hst.office.vi:ChemFormula`** (giao thức của extension; không dùng được `.uno:HstChemicalFormula` vì lệnh `.uno:` cần slot C++ trong sfx2, còn extension Python chỉ có ProtocolHandler). Nút ribbon nên đổi placeholder sang URL này.
- **Biểu tượng** (tên khoá trong theme; sáng/tối tự theo theme `hst_modern`/`hst_modern_dark`, `hst_classic`/`hst_classic_dark`, `hst`/`hst_dark`): `cmd/sc_chemformula.png` (16), `cmd/lc_chemformula.png` (24), `cmd/32/chemformula.png` (32). Hình: chữ O, chỉ số dưới 2 (xanh), chỉ số trên 2− (đỏ san hô). Nguồn `icon-themes-src/{hst,hst-modern}/glyphs/stage-3/chemformula.svg`, `families.json` gắn lệnh trên.
- Menu HST: "Định dạng công thức hoá học" (Writer/Slides/Draw); Alt+Q: từ khoá "công thức hoá/hóa học, chỉ số dưới, điện tích, ion, phản ứng, chemistry, h2so4…".
- Hành vi: vùng chọn, hoặc từ trước con trỏ; hình chữ đang chọn ở Slides/Draw. Định dạng thật `CharEscapement` ∓14000/58% (như x₂/x²), .docx ghi `w:vertAlign`. Thay ký tự chỉ cho `->`→`→`, `<->`→`⇌`, `-` điện tích→`−`, hydrat `.`→`·`. Chỉ khi bấm (không Job/listener). Một Undo ở cả 3 ứng dụng (Slides/Draw: `XUndoAction` riêng vì API không ghi Undo). Calc: không làm gì.
- Chính sách: chỉ sửa từ trông như công thức (ký hiệu nguyên tố thật, ≥2 nguyên tố hoặc có chỉ số/điện tích). "Năm 2024", "A4", "COVID-19", "v1.0.3" giữ nguyên trong cùng vùng chọn. Ghi ở `docs/EXTENSION_CONTRACT.md`.
- Test: `tests/unit/test_chem_formula.py` (9 test: H2SO4, Fe2(SO4)3, 2H2O, SO42-, Fe3+, Na+, Cl-, CuSO4.5H2O, Ca(OH)2, NH4+, [Fe(CN)6]4-, Cr2O72-, Hg22+, mũi tên, chữ thường…).
- HST 1.0.2 Linux thật (Xvfb): 19/19 kiểm PASS. Writer có vùng chọn và con trỏ; gõ phím không tự định dạng; Undo/Redo một bước; .docx lưu rồi mở lại vẫn giữ. Slides và Draw: hình chữ, Undo/Redo. Ảnh: `/data/hst-agents/features-103/shots/chem-{writer,simpress,sdraw,icon-preview}.png`.
- Quy tắc ngữ cảnh (chủ sở hữu duyệt 18/11): từ mơ hồ (một nguyên tố + số: F1, B2, C4) chỉ định dạng khi là cả mục tiêu, là phân tử thường gặp (H2, O2, O3, N2, Cl2, Br2, I2, S8, P4, C60) hoặc cùng dòng/đoạn có mũi tên, công thức khác hay "công thức + công thức". **F2 không nằm trong danh sách** vì test bắt buộc "Khí F2 rất độc" phải giữ nguyên, mâu thuẫn với danh sách ban đầu (F1–F12 là phím). 13 unit test; HST thật Writer + Draw 12/12, kiểm hồi quy 19/19. Ảnh `shots/chem-context-{writer,draw}.png`. Commit eb8d68da.

## Việc tiếp theo (pha 4b, sau ribbon)
- Nhóm "AI" ở thẻ Phần mở rộng (4 ứng dụng) gọi `org.hst.office.ai:*`; thẻ ngữ cảnh Bảng gọi 3 lệnh bảng; nút "Xuất PDF dạng sách" ở Tệp tin ▸ In/Xuất (FilterData `Booklet`); chọn cỡ banner theo `banner_sizes.fit_width` và tải ảnh `sizes`.
- Thử kho khóa trên HST5 (Windows) và Mac; thử với khóa API thật của chủ sở hữu.

Status: DONE_WITH_CONCERNS
Summary: Cả 4 phần máy và lệnh Định dạng công thức hoá học đã viết, commit và đẩy (d3799f9f, dfc64def, 9b0cbd99, bcaf27c8, cc2652f1, eb8d68da). Banner, Trợ lý AI và công thức hoá học đã kiểm trên HST thật (Linux). In sách PDF và Bảng Sheets chờ build `q261118-075101-86d0`.
Concerns/Blockers:
- F2 bị bỏ khỏi danh sách phân tử thường gặp để test “Khí F2 rất độc” giữ nguyên; chủ sở hữu xác nhận lại nếu muốn ngược lại.
- Nút ribbon công thức hoá học phải dùng `org.hst.office.vi:ChemFormula`, không dùng `.uno:HstChemicalFormula`.
- Cần chủ sở hữu quyết (1): khổ mặc định của sách PDF. Phương án a (đang dùng): giữ khổ giấy, A4 → A4 ngang, mỗi trang thu còn 71%. Phương án b: 2 trang 100%, A5 → A4.
- Cần chủ sở hữu quyết (2): booklet bỏ tag/PDF-UA/liên kết. Phương án a (đang dùng): bỏ âm thầm, có ghi ở chú thích. Phương án b: làm mờ các tùy chọn đó khi chọn Booklet.
- Cần chủ sở hữu quyết (3): đăng nhập ChatGPT 1 chạm chưa làm, theo quyết định dùng khóa API. Cần xem cách HST SEO làm nếu vẫn muốn.

## Đợt 2 (19/11)
Worktree `/home/wt-103-features`. Commit: dbdf6137 (gộp base), f9762361 (ci), 9594eedc (bản đồ ribbon), 03fadb6b (gộp unrepro, bỏ ai.xcs), 2993ed8d/80ed7b5e/6b2694bc (bảng), 8108d384 (hạn chót AI). Đã đẩy. **Train `train/1.0.3-010` PASS** (8108d384; 9/9 test; Linux `q261119-124630-406c` .deb/.rpm/AppImage, Windows `q261119-124631-ff96` .msi).

### A. Gộp base, build, test
- Gộp `origin/feat/lo-26.8.3.1` (không rebase); series: base → `hst-extension-settings-core.patch` (unrepro) → `hst-pdf-export-booklet.patch` → `hst-calc-table-auto-expand.patch`. Cả series áp **fuzz 0** trên cây pristine 26.8.3.1 + tarball translations/dictionaries (cây pristine thiếu `translations/`, `dictionaries/`: `--check` báo hst-start-center-banner/hst-version "does not apply" là do thiếu tệp, không do patch).
- Build đợt 1 `q261118-075101-86d0` thực ra đã xanh (3/3). Đợt 2: Linux `q261119-090414-4483` (dbdf6137, prio 40): `CppunitTest_filter_pdf`, `CppunitTest_sc_hst_table_input`, `CppunitTest_sc_subsequent_export_test6` **3/3 PASS**. Windows MSI `q261119-090415-c682` **xong**. GitHub Linux đủ gói: run 44444116988 (9594eedc), đang chạy.
- Theo S0: gộp `origin/fix/unrepro-reports-1.0.3`; bỏ `ai.xcs` và mục manifest (extension không còn .xcs). Lược đồ lõi `AI.xcs` trùng hoàn toàn với bản cũ (khác header MPL/DOCTYPE): Enabled=false, Provider="", ghi chú khóa quản trị; mã đọc `/org.hasontech.hstoffice.AI`.
- Unit: 2558 test OK (18 skip), `check-extensions.py` PASS.

### B. Trợ lý AI trên bản build thật
- **Linux** (gói 1.0.3 train-004 `q261119-061629-8244` giải nén + extension của nhánh này; Xvfb :147 riêng, hstbuild, AT-SPI, hồ sơ mới; mọi lần mở tài liệu `OnMainThread=True`). Công cụ: `/data/hst-agents/features-103/r2/ai_e2e.py` + `hst_ai_probe.py` (script người dùng chạy trong office, ghi đúng `system`/`prompt` mà hộp thoại giao cho client, đặt/đọc khóa GIẢ `hst-invalid-test-key-…`).
  - run4 36/38, run5 18/18 (gemini), run8 22/24: mặc định tắt (Enabled=false, Provider=""); 4 ứng dụng: lệnh xám, chỉ Cài đặt AI bật; trang Tùy chọn thật (AT-SPI): ô "Bật Trợ lý AI" bỏ chọn, nhà cung cấp "(Chưa chọn)" sẵn, ô khóa chỉ bật sau khi chọn; OK lưu Enabled/Provider và khóa vào kho; bật → đúng lệnh từng ứng dụng bật; 12 hộp thoại mở (Writer/Sheets/Slides/Draw × lệnh của nó); "Xem nội dung sẽ gửi" == đúng payload giao cho client (10.869 ký tự, cả 3 nhà cung cấp); gọi API thật với khóa giả: OpenAI, Gemini, Claude đều trả "Khóa API không hợp lệ…" trong 0,5–1,2 s; tắt lại → xám.
  - 2 FAIL còn lại: lần xem trước đầu tiên của phiên không tìm thấy cửa sổ "Nội dung sẽ gửi" trong 15 s (lỗi bộ thử AT-SPI, đã tăng 45 s; các lần sau cùng phiên đều PASS).
  - Kho khóa Linux: máy chủ không có dịch vụ Secret Service (không có gnome-keyring-daemon; libsecret có) → `Keystore` rơi về "bộ nhớ tạm (chỉ đến khi đóng HST Office)", persistent=false, đúng thiết kế, trang Tùy chọn báo rõ. Chưa thử được libsecret thật.
  - **Ngoại tuyến** (`unshare -n`, không DNS/không mạng, run6): bấm Gửi → "Không kết nối được tới nhà cung cấp…" sau 0,5 s, không treo; office vẫn dùng bình thường.
  - **Nhóm ribbon** (run7, 36/36): cây cài trên + 4 `notebookbar.ui` v3 và `sw/sc/sd.mo` dựng từ `feat/ribbon-1.0.3` (đủ bản dịch l10n): thẻ Phần mở rộng › Trợ lý AI có đủ nút (Sheets 5, còn lại 3); tắt: chỉ "Cài đặt AI" bật; sau OK ở Tùy chọn: mọi nút bật, cả 4 ứng dụng. Ảnh `run7/*-ai-group-{off,on}.png` (thiếu icon vì theme của gói base chưa có glyph AI; bản ribbon thật có).
- **Windows HST5**: kho khóa Windows Credential Manager (phiên console, Python của HST): set → get đúng, `cmdkey` thấy `HSTOffice/AI/e2etest` (Generic, User api-key, Local machine persistence), xóa → hết (`r2/hst5-keystore.json`). Chạy trong office bằng bản cài quản trị của MSI `c682` + Python extension hiện tại:
  - Lần 1 (11:37): 23/26. Gọi API trả "không kết nối" vì MSI c682 còn cách gọi trình trợ giúp HTTPS cũ (sai trình thông dịch; unrepro sửa ở 4db3631c, đã gộp).
  - Lần 2 (13:48–13:52, `winrun3`): **29/32**. Khóa giả → "Khóa API không hợp lệ…" kèm lỗi của nhà cung cấp: OpenAI 2,6 s, Gemini 1,1 s, Claude 2,6 s. Proxy tới cổng đóng → "Không kết nối được…" sau 3,6 s. Proxy tới 10.255.255.1 → "Không kết nối được…" sau 23,9 s: địa chỉ này không có đường đi trên HST5, nên không thử được nhánh hết giờ. Khóa xóa sạch. 3 FAIL đều do bộ thử: lệnh kiểm mong chữ "hết giờ", hàng "send" đầu tiên bị lỡ, và `doc.close` cuối lượt.
- **"Treo trước khi gửi"** (S0 yêu cầu coi là lỗi sản phẩm):
  - Đã soát ngoài console. Trình trợ giúp đúng: python.exe trong python-core, chạy `-I -S`, `CREATE_NO_WINDOW`, khóa truyền qua stdin bằng `communicate()` nên không kẹt ống; dò trình thông dịch mất 0,2 s. Lần treo cũ do bộ thử (`cmdkey /list` không có timeout).
  - Lỗ hổng thật: hạn chót của trình trợ giúp chỉ tính từ lúc tới lượt. Thời gian chờ sau trình trợ giúp banner/trích dẫn và lần dò đầu không bị chặn.
  - Sửa (8108d384, `ai_client.py`): mỗi yêu cầu có giới hạn cứng DEADLINE 120 s + GRACE 30 s, nên hộp thoại luôn nhận thông báo hết giờ.
  - Thêm 3 unit test: tiến trình trợ giúp treo thật → hết giờ; thoát không trả lời → lỗi mạng; không bao giờ tới lượt → hết giờ. Đỏ trước khi sửa, xanh sau.

### C. "Hỏi cách dùng" chỉ đúng chỗ trên ribbon
- Nguyên nhân: lời nhắc hệ thống cũ chỉ bảo mô hình "theo ribbon" nhưng không có dữ liệu ribbon nào → mô hình phải đoán tên thẻ/nhóm.
- Sửa (Python HST, không đụng LO): `ai_ribbon_ui.py` + `ai_ribbon_map.py` (thuần) đọc `notebookbar.ui`: thẻ (bỏ Tệp tin), thẻ ngữ cảnh gắn `[ngữ cảnh]`, nhóm = lưới có nhãn (cả hộp nhãn + nút mở hộp thoại), lệnh theo nhãn ribbon HST (`hst-ribbon-label`) → nhãn .ui (bỏ nhãn giữ chỗ = tên lệnh) → nhãn lệnh → tooltip/tên trợ năng; nút thả xuống kèm tối đa 12 mục. `ai_ribbon_map_uno.py`: lấy .ui mà office thật nạp (hồ sơ người dùng trước, rồi bộ cài), danh mục gettext `program/resource/<ngôn ngữ>/<sw|sc|sd>.mo`, nhãn lệnh từ `theUICommandDescription`; lưu đệm theo ứng dụng/ngôn ngữ/mtime. `ai_texts.help_system()` gắn bản đồ của ứng dụng đang mở vào lời nhắc ("Thẻ › Nhóm › Lệnh", chỉ dùng tên có trong bản đồ, thẻ ngữ cảnh nói cần chọn gì). Không có .ui → lời nhắc cũ. `docs/PRIVACY.md` thêm câu về bản đồ.
- Không viết tay: theo đúng ribbon của bản đang chạy (v3 sau khi gộp RC, bản cũ trước đó). Cỡ: Writer ~10 nghìn ký tự (~3–4 nghìn token).
- Test `tests/unit/test_ai_ribbon_map.py` (11): 8 offline (quy tắc đọc, định dạng, lời nhắc); 3 trên cây đã vá (`HST_LO_SRC`, .po đã merge-vi + apply-overrides): 4 ứng dụng có bản đồ tiếng Việt; **khớp `data/ribbon/ribbon-v3.json`**: mọi thẻ, nhãn nhóm và khóa lệnh đúng thẻ/nhóm/thứ tự (Writer 21 thẻ/88 nhóm, Sheets 19/84, Slides 22/81, Draw 20/81); nút `org.hst.office.ai:Help` nằm ở Phần mở rộng › Trợ lý AI cả 4 app. Đỏ/xanh: trên mã cũ test lỗi (không có `help_system`), mới 11/11.
- Thật: payload Writer chứa "Chèn › Trang: Trang bìa; Ngắt trang", với .ui v3 chứa "Phần mở rộng › Trợ lý AI: Hỗ trợ viết; Hỏi cách dùng; Cài đặt AI" (`r2/run8/payload-openai.txt`, ảnh `r2/run2/preview-openai-online.png`).
- Phát hiện cho ribbon-103: nhóm "Đóng" của thẻ Trang cái (Slides/Draw, `gdMasterClose`) có `lbMasterClose` không có chữ → trên ribbon nhóm không có tên (bản đồ ghi "Trang cái: Đóng ô xem chủ").

### D. Bảng có cột tính toán mở bằng Excel 2021
- Tạo trên HST5 bằng bản cài quản trị (`msiexec /a`, không đụng bản đã cài) của MSI `q261119-090415-c682`, gõ qua `.uno:GoToCell`+`.uno:EnterString` (cùng đường `EnterData` như gõ phím): D2 `=B2*C2` → D3:D4 tự điền; gõ ở A5 → bảng mở rộng A1:D5, D5 `=B5*C5`. .xlsx có `<calculatedColumnFormula>B2*C2</calculatedColumnFormula>`, ref A1:D5. Đỏ: cùng script trên bản base không có patch: chỉ D2, bảng không mở rộng.
- Excel 2021 (HST4, worker benchmark, COM chỉ đọc): không có hộp sửa tệp (không error*.xml mới, tên không "[Repaired]"); 1 bảng Table1 $A$1:$D$5, TableStyleMedium2, có lọc; D2:D5 đúng công thức và giá trị; ListRows.Add → D6 tự có `=B6*C6` ⇒ Excel nhận D là cột tính toán. Tệp `r2/d/hst-table-calculated-column.xlsx`.

### E. Hook / HST (quy tắc thin-hook)
- Đợt 2: **0 dòng trong tệp LibreOffice**; toàn bộ là Python HST: +354 dòng ở 3 tệp mới (`ai_ribbon_ui/map/map_uno.py`), +21 ở `ai_dialog.py`/`ai_texts.py`, test +259 dòng.
- Hai patch C++ cũ (viết 18/11 07:40, trước quy tắc 11:50; chỉ liệt kê, không tái cấu trúc):
  - `hst-pdf-export-booklet.patch`: toàn bộ +359/−4 nằm trong tệp LO, 0 tệp HST. Ứng viên tách: khoảng 140 dòng sắp trang trong `filter/source/pdf/pdfexport.cxx` (cùng 10 dòng ở `pdfexport.hxx`) đưa sang `filter/source/pdf/hst/booklet*.cxx`, để lại 1 lệnh gọi. Cũng có 160 dòng test trong `filter/qa/pdf.cxx`.
  - `hst-calc-table-auto-expand.patch`: hook +203/−4 ở 14 tệp LO; phần lớn là sdi/xcu/po. C++ trong tệp LO chỉ khoảng 33 dòng (viewfunc 9, xedbdata 16, tabvwsh 4, Library/Module 5). Logic nằm ở 9 tệp HST mới (+1.069). Ứng viên: 16 dòng ghi `calculatedColumnFormula` trong `xedbdata.cxx`.

### F. Bảng Sheets: dán, điền, cột bị sửa tay (yêu cầu S0 12:00)
- Commit: 2993ed8d (chỉ test, để đỏ), 80ed7b5e (dán/điền), 6b2694bc (ô ngoại lệ). Đã đẩy; `train add` 8108d384 (Linux + Windows, 3 test khai báo).
- **Dán và điền làm bảng lớn ra**: hàm `AfterRangeInput` mới (HST, `hsttableinput.cxx`) nhận vùng vừa ghi. Dán (`ScViewFunc::PostPasteFromClip`) hoặc điền (Fill Down/Right, kéo tay nắm: `FillSimple`, `FillAuto`) chạm hàng ngay dưới hoặc cột ngay phải bảng thì bảng nhận đủ số hàng/cột đó. Kèm theo: định dạng, công thức cột tính toán, tiêu đề ColumnN, vùng lọc, tham chiếu Table1[Cột]. Đây là một bước hoàn tác riêng: Ctrl+Z chỉ bỏ phần mở rộng, giữ dữ liệu đã dán. Hook LO: viewfun2 +5, viewfun3 +3 dòng.
- **Cột bị sửa tay một ô**: ô có giá trị hoặc công thức khác thành *ngoại lệ*, giống Excel. Khi hơn nửa số hàng dữ liệu còn giữ công thức cột thì hàng mới vẫn nhận công thức đó. .xlsx vẫn ghi `calculatedColumnFormula`, tính theo hàng dữ liệu đầu tiên kể cả khi chính hàng đó là ngoại lệ. Gõ công thức mới không ghi đè ngoại lệ.
- CppunitTest mới: `testAutoExpandPasteRows`, `testAutoExpandPasteColumns`, `testAutoExpandFillDown`, `testCalculatedColumnException`.
- Xanh: train 010 PASS (`CppunitTest_sc_hst_table_input`, cả 4 test mới). Đỏ: job `q261119-152109-cd32` (2993ed8d, chỉ có test, ưu tiên 0 theo S0) đang chờ VM103. Job trước đó `faaf` hỏng vì lỗi hạ tầng `--modules`, không phải do mã.
- **Chạy thật** (gói train 010 giải nén, Xvfb :147, hồ sơ mới, bản sao riêng của tệp mẫu; gõ bằng `.uno:GoToCell`+`.uno:EnterString`, Ctrl+Z = `.uno:Undo`): `r2/d/table_runtime.py` cho **26/26** (`r2/d/rt-green2/results.json`, ảnh `step-1…8.png`).
  - Gõ D2 → D3:D4 tự điền. Gõ A5 → bảng thành A1:D5, có công thức, định dạng, vùng lọc; `=SUM(Table1[Số lượng])` từ 35 thành 38.
  - Ctrl+Z ngay sau đó chỉ thu bảng lại, chữ vừa gõ còn nguyên. Gõ E2 → thêm cột "Cột5"; Ctrl+Z thì giá trị vẫn còn.
  - Lưu .xlsx: ref A1:D5 và `calculatedColumnFormula` B2*C2; mở lại vẫn tự lớn.
  - Dán 2 hàng hoặc Fill Down → A1:D7 có công thức; Ctrl+Z chỉ bỏ phần mở rộng. Ghi đè D3 = 99 rồi thêm hàng → hàng mới vẫn có công thức.
  - Đỏ: cùng script trên gói base 1.0.3 chỉ đạt 4/25 (`r2/d/rt-base`).
- Hạ tầng: `--modules sc,officecfg` từng build sc trước khi sinh header officecfg (job fe7a, faaf hỏng). S0 đã sửa ở ccf90e17 và triển khai lúc 15:28.
- Hook / HST đợt này: tệp LO +8 dòng C++ (viewfun2 +5, viewfun3 +3), `xedbdata.cxx` giữ nguyên số dòng; tệp HST +68 dòng (tổng patch: LO +188/−3, HST +1.137). Python: `ai_client.py` +25, test +68.

### Kết luận
Status: DONE_WITH_CONCERNS
Summary: Gộp base, train 010 PASS; Trợ lý AI chạy thật trên Linux và Windows (khóa giả cả 3 nhà cung cấp, ngoại tuyến, có hạn chót cứng); "Hỏi cách dùng" kèm bản đồ ribbon; bảng Sheets như Excel: gõ, dán, điền, ô ngoại lệ, .xlsx; đã chạy thật 26/26 và mở bằng Excel 2021.
Concerns: lượt build đỏ (`cd32`) vẫn đang chờ; chưa thử nhánh hết giờ thật trên Windows trong office (đã kiểm ngoài console và bằng unit test); chưa thử Secret Service trên Linux; patch booklet vẫn nằm trọn trong tệp LO (ứng viên tách khoảng 140 dòng).

## Đợt 3 (19/11 tối): Trợ lý AI với khóa Gemini thật
- Gói rc `q261119-134859-5888` (có 8108d384), Xvfb :147, hồ sơ mới. Khóa chỉ đi qua tệp bàn giao dùng một lần: office đọc vào kho khóa của chính nó (Linux: bộ nhớ phiên), rồi ghi đè và xóa tệp; cuối lượt xóa khóa. Quét 5.022 tệp (thư mục chạy, hồ sơ, log): không tệp nào chứa khóa. Kết quả + ảnh: `r2/live/run{1..4}`.
- "Ở đâu": 4/4 câu trả lời nêu đúng đường dẫn có trong bản đồ ribbon: Tham khảo › Mục lục › Mục lục; Chèn › Trang › Ngắt trang (và Bố cục › Thiết lập trang › Ngắt ▾); Thiết kế › Nền trang › Hình mờ; Sheets: Xem › Cửa sổ › Cố định ngăn.
- Viết: viết lại trang trọng theo Nghị định 30 và soạn thông báo hoàn chỉnh (tiêu đề, các mục, lời kết), tiếng Việt có dấu chuẩn. Sheets: giải thích IFERROR/VLOOKUP đúng; viết công thức đúng (`SUMIF` → 360) khi mô tả nêu cột.
- Độ trễ: gemini-3.6-flash 12–74 s (mô hình suy nghĩ), flash-lite 2–4 s. Hạn mức: lần gọi dồn thứ 16 bị 429; người dùng thấy "Nhà cung cấp từ chối vì vượt hạn mức…" kèm lời của Google và đường dẫn rate-limits.
- Sửa (e1774ffe, train 013; theo S0 và quyết định của chủ sản phẩm lúc 19:30): (1) Gemini mặc định gemini-3.6-flash (3.8-flash bị 503 "high demand" ở mọi lần gọi); khi máy chủ quá tải, gợi ý chọn mô hình khác trong Tùy chọn. (2) Trình trợ giúp hết thời gian chờ socket thì báo "không trả lời trong 2 phút", không còn báo "Không kết nối được". (3) Câu báo 429 thành "vượt hạn mức (giới hạn số lượt hoặc hết hạn mức của gói)". (4) Viết công thức gửi thêm địa chỉ vùng dữ liệu và tên cột (chỉ dòng đầu, không gửi số liệu); hộp thoại ghi "Sẽ gửi tên cột của bảng (không gửi số liệu)."; cập nhật PRIVACY.md. Thêm 8 unit test (đỏ trước, xanh sau); toàn bộ unit test OK. Train 013 PASS (8/8). Kiểm thật sau khi sửa (run5): "Tổng doanh thu của khu vực Hà Nội" nay cho `=SUMIF(A2:A6;"Hà Nội";C2:C6)` = 360 (trước đó 6). Lần Gemini treo hiện "không trả lời trong 2 phút" sau 112 s.
- Windows HST5 (19:49–20:06): khóa vào Windows Credential Manager (`HSTOffice/AI/gemini`, persistent), tệp bàn giao xóa ngay. Gemini đã hết hạn mức trong ngày nên chỉ thấy các câu báo mới: 429 "vượt hạn mức (…)" kèm lời Google; một câu báo hết giờ sau 112,5 s (ảnh `win/live5`). Không lấy được câu trả lời thật trên Windows. Lượt thứ hai với flash-lite không khởi động được office; đã dừng.
- **Đã xóa khóa:** xóa khỏi kho khóa trong office, `cmdkey /list` của người dùng console (hst-05\kiemtra) không còn mục `HSTOffice/AI` nào, tệp bàn giao đã ghi đè rồi xóa. Quét 1.064 tệp hồ sơ/kết quả Windows và 7.558 tệp Linux (run1–5, log, thư mục extension): không tệp nào chứa khóa.

## Đợt 4 (19/11 tối): kiểm tra menu Tùy chỉnh ribbon trên Windows (nhánh feat/ribbon-custom-1.0.3)
- 2 kiểm tra hỏng đều do lỗi kịch bản, đã sửa ở 3706ba25. (1) Dòng thẻ không có ô đánh dấu nên VCL báo là LABEL không SHOWING, còn các dòng nhóm/lệnh bị gập thì lại báo SHOWING, nên cách đọc "tên đang hiện" không bao giờ thấy "Trang đầu"; nay đọc dòng gốc của cây "Tùy chỉnh ribbon:" (thêm 2 unit test). (2) `[calc] off then on`: lệnh chỉ được ghi khi thẻ Sử dụng gần đây đang bật, mà phần Writer kết thúc với thẻ tắt; nay mỗi app bật thẻ trước khi dùng lệnh. Cả 2 nguyên nhân đã tái hiện trên Linux (rc 5888, VCL gen). Chưa chạy lại trên HST5 (ribbon-103 giữ khóa). Để sau theo S0: trạng thái SHOWING sai này của VCL cũng có thể làm trình đọc màn hình đọc sai.
- Sửa sản phẩm (acea6764, train 014): hộp thoại hiện 4 mã lệnh thô (.uno:LeftParaMargin, RightParaMargin, AboveSpacing, BelowSpacing; chỉ Writer, đã quét cả 4 app). Nay dùng chú giải sẵn có của các ô đó trong danh mục svx ("Thụt lề trước văn bản", "Thụt lề sau văn bản", "Giãn cách trên đoạn văn", "Giãn cách dưới đoạn văn"), không thêm chuỗi mới. Kiểm tra mới trong `check-ribbon-customize.py`: đỏ trên rc 5888 (Writer 4 mã thô, Calc 0), xanh trên gói train 014 (PASS 7/7, Linux q261119-205208-c99a, Windows fb9d): 0 mã thô ở cả Writer và Calc, 4 tên tiếng Việt hiện đúng; cả lượt kiểm 31/31.

## Đợt 5 (19–20/11 đêm): Trang chủ, banner vừa khít, bản sao khôi phục
- Kiểm tra Trang chủ mới (218f5be6, nhánh chỉ có test `test/start-center-checks-1.0.3`): viết lại `check-start-center-banner.py` (tĩnh + GUI vi/en: tiêu đề, banner, 6 nút + "Xem thêm…", bố cục, mở URL kèm UTM, Tab/Space, thu hẹp/mở rộng) và `check-unsaved-documents.py` (lệnh, Tệp tin › Thông tin, mục "Tài liệu chưa lưu" ở Trang chủ); cập nhật docs/BRAND.md. Tiêu đề Trang chủ dịch theo thiết kế (UILocale, không theo LANG).
- Banner vừa khít (nhánh `fix/banner-fit-1.0.3`, mã ở 03df5068, test đến 6708ef47): ô banner đúng bằng ảnh (không viền, không dải đệm), sát mép PHẢI ribbon (cách 8 px) và đứng yên trên mọi thẻ; Trang chủ cho ô cao theo ảnh. Sửa thêm 2 lỗi có sẵn trên gtk: (1) thân ribbon cạnh banner là nền của tab control (GetWindowColor của gtk là #f6f5f4, không phải nền trắng TabBody) → nay vẽ TabBody gốc; (2) dải tiêu đề thẻ chỉ dài bằng trang (~x=943), "Trợ giúp", "Phần mở rộng" nằm ngoài dải → dải chạy hết bề ngang (chỉ khi header vẽ native; Windows vốn đã liền).
- Bằng chứng Linux (Xvfb, env sạch, Writer/Sheets/Slides × 100/125 % × sáng/tối): đỏ trên rc 0bfc 0/36, xanh trên 0bfc + `q261120-014052-deef` 36/36 (ảnh `r2/bf/dgreen-shots`). Unit `test_banner_fit_geometry`, `test_banner_fit_header_row` OK.
- Windows HST5, tỉ lệ màn hình thật (đo bằng GetScaleFactorForMonitor), MSI 1782: 100 % 18/18 và 125 % 18/18 (banner 332×96 tràn ảnh, thân liền hai bên, dải tiêu đề liền tới mép phải, sát phải trên 10–11 thẻ; ảnh `r2/bf/win-100`, `win-125`). Kịch bản chụp màn hình nay DPI-aware (6708ef47). Ở 125 % LibreOffice giữ hệ số giao diện 1 (CountDPIScaleFactor: >120 DPI mới 1,5), chỉ chữ to lên; banner giữ 332×96. Nhánh giao tích hợp ở 6708ef47.
- Bản sao khôi phục đầu tiên (nhánh `fix/recovery-first-copy-1.0.3` @ 196dde44): lỗi sản phẩm có từ 1.0.2. Tài liệu đã sửa trước khi AutoRecovery đăng ký thì không được đặt lại hẹn giờ, nên bản sao đầu chờ cả chu kỳ (10 phút) thay vì ~30 s. Sửa 1 dòng (`implts_updateTimer()` khi đăng ký ở trạng thái Modified). Đỏ trên rc 0bfc 1/4, xanh trên overlay f022 4/4; `check-unsaved-documents.py` 13/13 × 3 lượt.
- Dọn: đã dừng Xvfb :147/:148, xóa cây và bản cài tạm; giữ worktree đến khi nhánh được gộp.
