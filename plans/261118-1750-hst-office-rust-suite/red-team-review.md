# Red-team và thẩm định kế hoạch “HST Office trên lõi Rust”

Người rà: planner (Opus), 18/11/2026. Đối chiếu brief.md, synthesis.md (ba mục “Quyết định”), feature-inventory.csv, report-chitup-analysis.md, báo cáo hàm Excel và kế hoạch HST PDF. Không đọc mã LibreOffice, thân patch hay /data/hst-upstream. Chỉ liệt kê tên tệp trong các nhánh feat/*-1.0.3 để biết module HST nằm ở đâu.

## Kết luận: **dùng được sau khi sửa**

Thứ tự app, vi/en, mã đóng, gộp PDF+Draw, các nấc VBA, VND/USD ở Sheets v1, không telemetry, ribbon v3 và mốc T0 đều khớp quyết định của chủ dự án. Bảng ánh xạ đủ 205 ID, không trùng và SHA-256 khớp với CSV gốc. Mọi liên kết nội bộ đều phân giải được. Số liệu ribbon (82 tab, 329 nhóm, 1.615 items, 620 `k`) đã kiểm lại đúng trên `2c42d8e`. Có 5 lỗi chặn, nhưng đều sửa được trong văn bản kế hoạch. Không cần làm lại từ đầu.

## Lỗi chặn

1. **Danh sách giấy phép cho phép không dựng được và mâu thuẫn ngay trong kế hoạch.**
   - Vị trí: phase-01-foundation.md:29, phase-02-platform.md:33 và :49, phase-03-pdf-draw.md:17, phase-05-sheets.md:17.
   - Vấn đề: kế hoạch chỉ cho MIT/Apache/BSD/ISC/Zlib và cấm Unicode-3.0, OFL cùng mọi MPL. Thế nhưng phase-02:46 chọn parley 0.13.0, mà bản này phụ thuộc `icu_properties` và `icu_segmenter` (Unicode-3.0, đã kiểm trên crates.io hôm nay). `unicode-ident`, phụ thuộc bắc cầu của serde_derive/thiserror, có giấy phép `(MIT OR Apache-2.0) AND Unicode-3.0`. `dirs-sys` kéo `option-ext` (MPL-2.0). Như vậy `cargo deny check` sẽ đỏ ngay ở F-01.
   - Hệ quả về phông: Carlito, Caladea và Liberation đều theo OFL-1.1. Cấm OFL nghĩa là không đóng gói được phông tương thích metric, tức lặp lại đúng lỗi CHITUP (report-chitup-analysis.md:18, :144).
   - Kế hoạch PDF gốc đã cho phép Unicode-3.0, OFL-1.1 (chỉ phông) và MPL-2.0 dùng nguyên vẹn (261118-1700…/phase-01-g0a…:97). Bản tổng âm thầm thu hồi các ngoại lệ đó.
   - Sửa: đưa vào câu hỏi chủ dự án một danh sách đề xuất gồm Unicode-3.0, OFL-1.1 cho phông, MPL-2.0 dùng nguyên vẹn không sửa, BSL-1.0, CC0-1.0 và CDLA-Permissive-2.0. Brief chỉ cấm *sao chép* mã MPL của LibreOffice, không cấm dùng thư viện MPL. Nếu chủ dự án giữ danh sách hẹp thì phải bỏ parley và tự viết phần phân đoạn chữ, đồng thời ghi rõ rằng phông metric không có cách nào khác ngoài đặt hàng phông riêng.
   - Viết lại các nhánh IronCalc/CLDR theo đúng lựa chọn đó.

2. **Chu trình phụ thuộc giữa các crate VBA và crate ứng dụng.**
   - Vị trí: work-packages.md:143–144 cùng :108 và :129, phase-07-cross-app.md:13, phase-01-foundation.md:15.
   - Vấn đề:
     - VB-04 ghi vào `hst-vba/src/hosts/excel` và phụ thuộc SH-01/CAL-03, nên hst-vba sẽ phụ thuộc hst-sheets.
     - SH-02/macro phụ thuộc VB-01 (bộ đọc vbaProject), nên hst-sheets phụ thuộc hst-vba.
     - Hai cạnh này tạo vòng mà Cargo không cho phép. Writer gặp đúng vòng đó qua VB-05 và WR-02/WR-10.
     - Phase-07:13 lại nói adapter phải nằm trong ứng dụng, nên trùng quyền sở hữu với SH-07/macro-host và WR-10/word-host.
   - Sửa:
     - Tách bộ đọc CFB/OVBA (VB-01) thành crate thấp `hst-ovba`, để Sheets/Writer chỉ phụ thuộc phần lưu trữ.
     - `hst-vba` chỉ giữ ngôn ngữ, runtime và trait `MacroHost`.
     - Chuyển VB-04 vào `crates/hst-sheets/desktop/src/macro_host/excel/**` và VB-05 vào `writer-app/src/macro_host/word/**`, rồi bỏ SH-07/macro-host và WR-10/word-host để không trùng.
     - Thêm cạnh `hst-ovba` vào bảng tầng của phase-01.

3. **Các hàng “port” dựa trên mã HST chỉ tồn tại trong thân patch.**
   - Vị trí: inventory-mapping.csv:54 (X-053), :102 (W-026), :166–167 (M-009, M-010), phase-06-writer.md:87, phase-07:40.
   - Vấn đề: theo tên tệp trong `origin/feat/{mailmerge,hst-equation,ribbon-custom}-1.0.3`, mã `hstwordmerge`, bộ đọc MTEF5 và lõi ribbon-custom chỉ nằm trong `patches/libreoffice/hst-*.patch`. Thế nhưng phase-01:24 cấm mọi người đọc thân diff, và phase-01:27 quy định tệp chỉ lấy được qua diff phải đi đường A viết đặc tả, B viết lại. Cũng không có phiếu nào tạo ra “bản xuất module HST độc lập”.
   - Sửa:
     - Thêm phiếu `F-02/export`. Người xuất là tác giả gốc, không thuộc nhóm A/B. Người đó xuất tệp HST mới ra dạng độc lập, kèm SPDX và lịch sử, có người kiểm ký hash. Cách làm này cần chủ dự án duyệt.
     - Đổi action của các hàng trên thành `port-if-export-else-respec` và nêu rõ trong CSV.
     - Dù có bản xuất, C++ chuyển sang Rust vẫn là viết lại theo đặc tả sống. Ghi rằng Python tham chiếu (`scripts/equation/*`) là đặc tả.

4. **Thiếu phần việc phía bộ cũ cho việc cùng tồn tại và chuyển giao.**
   - Vị trí: phase-08-migration.md:95 (“Không sửa … repo cũ”), phase-03-pdf-draw.md:34, plan.md:32.
   - Vấn đề:
     - Bộ 1.0.3 đang đăng ký trình xem PDF và preview handler Explorer riêng (F-019). Trên Windows mỗi đuôi chỉ có một khóa preview handler, nên khi cài cạnh, hai bên giành nhau. Kế hoạch chỉ thử với handler của Edge/Adobe.
     - Lệnh “Mở trong HST PDF”, “Sửa trong HST Draw”, việc gắn đuôi của I-007 và bộ cập nhật cũ đều cần thay đổi ở 1.0.4 trở đi, nếu không bộ cũ sẽ giành lại liên kết sau mỗi lần cập nhật.
     - Không có pha nào sở hữu phần sửa ở repo cũ, và 1/4 sức người cũng không được giao thành phiếu.
   - Sửa:
     - Thêm pha 09 (hoặc mục 08-L) “Thay đổi bộ cũ”, có chủ riêng và các phiếu: nhận biết app Rust, nhường liên kết `.pdf`/preview, giao thức chuyển giao ngược, cấu hình updater cũ.
     - Thêm ca thử “HST 1.0.x đã cài sẵn preview handler” vào PDF-08 và MG-03.

5. **Kế hoạch PDF được dẫn chiếu nhưng thiếu bảng chuyển đổi tên crate và chính sách.**
   - Vị trí: phase-03-pdf-draw.md:5–17 và :31.
   - Vấn đề:
     - Tám pha PDF dùng các crate `hst-pdf-model`, `hst-pdf-sign`, `hst-keystore`, `hst-ui-ribbon`, `hst-ui-kit`, `hst-print`. Bản tổng dùng một crate `hst-pdf` có module cùng `hst-ribbon`/`hst-desktop`.
     - Bản tổng còn bỏ PDFium khỏi sản phẩm. S2 gốc (phase-02-g0b:44–45) chọn PDFium nếu hayro trượt, và synthesis cũng ghi PDFium là “tận dụng được”.
     - Tác tử đọc phase gốc sẽ tạo crate sai hoặc chọn sai renderer.
   - Sửa: thêm bảng ánh xạ crate cũ sang crate/module mới, kèm danh sách quyết định bị thay thế (giấy phép, PDFium, crate). Nêu PDFium là câu hỏi chủ dự án, vì PDFium kéo theo FreeType (FTL), libjpeg (IJG) và ICU (Unicode).

## Vấn đề lớn

- **Lịch.**
  - Kế hoạch ghi Writer v1 ở tháng 66–108 và XLL ở tháng 108–156 (plan.md:42–44), tức 9–13 năm với 2–3 người, trong khi 1/4 sức người phải gánh bộ cũ. Bộ cũ phải rebase 438 patch theo mỗi bản LibreOffice, nên phần này gần như chắc chắn cần hơn 1 người.
  - Kế hoạch nói thật về con số, nhưng không đặt điểm quyết định nhân sự hay phạm vi sau PDF v1. Cần thêm cổng “xét lại đầu tư” sau PDF v1 và Slides v1.
- **PDF v1 rộng hơn kế hoạch gốc nhưng giữ nguyên lịch 8–10 tháng.** Phạm vi mới có thêm UI tiếng Anh, tùy chỉnh 4g và tab Sử dụng gần đây, F-019, F-020, gói RPM/AppImage, cùng các hợp đồng hst-ooxml và trang in cho app sau. Cần cộng công hoặc chuyển bớt sang v1.1 [Đoán].
- **GPU/CPU fallback** (phase-02:15) chỉ xử lý mất device lúc vẽ.
  - Thiếu: driver sập hoặc treo ngay lúc khởi tạo, trước khi kịp ghi cờ. Cần cờ sentinel “đang khởi tạo GPU” ghi trước và xóa sau khung hình đầu.
  - Vello cần compute shader, nên máy HST4/iGPU cũ có thể luôn chạy CPU. Ngưỡng hiệu năng ở phase-03:55 phải đo cả trên đường CPU.
- **macOS notarization và token.** Hardened runtime chặn nạp dylib PKCS#11 của nhà cung cấp (VNPT-CA, SafeNet…) nếu không có `disable-library-validation`. Cần quyết định entitlement hay tách tiến trình ký, và thêm vào G0/S3 cùng PDF-05/keychain.
- **Toolkit.** phase-01:40 loại WebView (Tauri) khỏi sản phẩm, trong khi synthesis S0 đề nghị thử cả egui lẫn Tauri. Chưa có quyết định của chủ dự án. Nếu IME native trượt thì không có phương án dự phòng đã duyệt.
- **DoD trỏ tới test target không tồn tại.**
  - SL-01/03 (`model`, `layout`), SH-01/03 (`workbook`, `grid`), WR-01/04/05 (`document`, `tables`, `objects`) và VB-03/07 không có target trong lệnh của phase 04–07.
  - phase-04:114–117 và phase-05/06 thiếu `--locked`.
  - Sửa: mỗi lát khai một target, và thống nhất `--locked`.
- **Phiếu quá lớn so với nhãn 1–5 ngày.** CAL-01/own (lát engine tự viết cộng 585 ca), PL-05/gpu, PDF-02/decoder (JBIG2/JPX), WR-03/paginate, VB-02/parser, PL-16/msi (có ký) và G0/S3 thực chất là epic nhiều tuần. Có quy tắc tự tách, nhưng nên tách sẵn các phiếu này và ghi tổng số phiếu ước tính cho mỗi app. Riêng CAL-04 có 530 hàm × 1–4 ngày và INV có 205 × 1–3 ngày.
- **Rủi ro chưa có trong bảng rủi ro của plan.md:**
  - Bus factor của đội 2–3 người.
  - Nguồn người B sạch: dev HST đã sửa LibreOffice nhiều năm nên gần như bị loại khỏi vai B ở mọi module, kéo theo việc tuyển người.
  - Bản quyền mã do AI sinh: mô hình đã học mã LibreOffice, và mã thuần AI có thể không được bảo hộ. Cần ý kiến pháp lý.
  - Chứng thư Authenticode trên HSM và uy tín SmartScreen cho định danh mới.
  - Tài khoản Apple Developer ID.
  - Danh sách distro Linux và glibc tối thiểu.
  - Chuẩn trợ năng cần đạt (WCAG/EN 301 549 hoặc yêu cầu của cơ quan).
- **Lớp crate.**
  - E-020 (tải và kiểm feed banner qua mạng) gán cho `hst-ribbon` (CSV:201), trong khi phase-02:18 định nghĩa crate này thuần, không I/O. Nên chuyển sang `hst-update` hoặc shell.
  - Lệnh WASM ở phase-01:56 chỉ kiểm `hst-model`. Cần liệt kê đủ crate lõi (ooxml, text, calc, viet-tools, equation, vba-language) và tách feature cho fontique/hệ phông OS.

## Vấn đề nhỏ

- plan.md:1–5 thiếu `description`, `priority`, `effort`, `branch`, `tags` (template của plan index cần các trường này). Các phase dưới 200 dòng nhưng mỗi “dòng” là một đoạn dài (~30 KB/tệp), nên khó review và khó diff.
- plan.md:106 viết X-016/I-015 “đã bị loại”, còn CSV:17/:73 ghi “owner to confirm”. Cần thống nhất.
- Một số ngưỡng chép từ kế hoạch PDF chưa gắn [Đoán]: phase-03:55 (MSI ≤30 MB, lạnh ≤1 s, RAM ≤250 MB).
- PDF-11/ltv nằm ở `pdf:edit` nhưng sửa logic ký/kiểm (work-packages.md:80). Nên chuyển sang `pdf:sign/ltv`.
- PDF-11/text và EQ-03 cần TCVN3/VNI nhưng không ghi phụ thuộc VN-01, nên có nguy cơ viết lại bảng mã (vi phạm DRY).
- Hardening: nên thêm `strip="symbols"`, `debug=0`, `codegen-units=1`, remap cả `/rustc/<hash>`, và ghi rằng tên kiểu trong `Debug`/panic vẫn lộ.
- X-036: crate chính tả Rust phổ biến (spellbook) theo MPL-2.0. Câu hỏi giấy phép ở lỗi chặn 1 sẽ quyết luôn điểm này.

## Chồng quyền sở hữu tìm thấy

| Vùng | Hai bên cùng ghi | Đề xuất |
|---|---|---|
| Host Excel/Word cho VBA | VB-04/05 (`hst-vba/hosts`) và SH-07/macro-host, WR-10/word-host, phase-07:13 | Như lỗi chặn 2 |
| OMML | EQ-01/{omml-read,omml-write} và WR-08/omml | WR-08 đổi thành `omml-anchor`, chỉ lo neo/kích thước |
| Banner | PL-10/banner (ribbon), PL-12/news (shell), E-020 → ribbon | Feed/cache thuộc một crate I/O, ribbon chỉ đo bố cục |
| LTV | PDF-11/ltv (`pdf:edit`) và PDF-04/06 (`verify`/`sign`) | Chuyển sang `pdf:sign/ltv` |
| CI ký bộ cài | PL-16 cần workflow ký nhưng `.github/**` thuộc F-05 | Thêm F-05/signing, PL-16 phụ thuộc phiếu này |
| Hàm Việt trong calc | SH-08 (`calc:functions/hst-vietnamese`) và CAL-04/[hàm] có thể sinh `CAL-04/DOCSO` | Loại 7 hàm Việt khỏi danh mục CAL-04 |

Thứ tự phụ thuộc trong mermaid và danh mục phiếu không có vòng, trừ vòng crate ở lỗi chặn 2. Mọi phiếu triển khai đều có phiếu hợp đồng `C/<crate>` đi trước.

## Mâu thuẫn với quyết định của chủ dự án

1. **Giấy phép.** Kế hoạch cấm mọi MPL, Unicode-3.0 và OFL. Brief chỉ cấm mã MPL *sao chép* từ LibreOffice, và kế hoạch PDF đã cho phép ba loại này. Đây là siết thêm khi chủ dự án chưa duyệt.
2. **PDFium.** Synthesis (mục HST PDF) xếp PDFium vào phần “tận dụng được”, và kế hoạch PDF dùng nó làm phương án dự phòng. Bản tổng hạ PDFium xuống chỉ làm đối chứng, không nêu lý do và không hỏi chủ dự án.
3. **Banner.** Bỏ bộ đếm click/impression (E-020, X-016) là cách hiểu hợp lý của “không telemetry”, nhưng ảnh hưởng tới số liệu cho nhà quảng cáo (docs/BANNER_ADVERTISING). Cần chủ dự án xác nhận rõ, không ghi là “đã chốt”.
4. **Module HST riêng.** Synthesis khuyến nghị tính năng mới của 1.0.x tiếp tục viết thành module HST riêng (móc nối mỏng). Kế hoạch không nêu chính sách phát triển bộ cũ trong suốt thời gian chuyển tiếp nhiều năm.

Các quyết định còn lại (thứ tự app, vi/en, PDF+Draw, VBA Excel→Word→UserForm, VND/USD, ribbon v3, T0) đều khớp.

## Lỗi ánh xạ kiểm kê

Đã kiểm khoảng 45 hàng thuộc đủ các họ F/D/P/S/W/M/V/X/I/E. Phần lớn hợp lý: 112 hàng “sửa hành vi LO” chuyển thành respec-rewrite, và các hàng inventory ghi “bỏ” được giữ làm ca hồi quy `new-core`.

| ID (dòng CSV) | Ánh xạ hiện tại | Vấn đề | Sửa |
|---|---|---|---|
| X-028 (:29) | reuse, hst-ribbon | Bộ Cổ điển mặc định dựa trên Colibre của upstream. Chỉ glyph HST mới “dùng lại” được, còn bộ nền phải vẽ lại cho khoảng 2.000 lệnh | Tách: reuse cho glyph HST, new-core cho bộ nền. Thêm phiếu vẽ icon và câu hỏi cho chủ dự án |
| X-033 (:34) | reuse, hst-i18n | Nguồn gồm các patch dịch PO của LibreOffice (MPL). Chuỗi UI mới cũng khác hẳn | Chỉ reuse glossary/quy tắc, chuỗi dịch mới thì `new-core` |
| X-053, W-026, M-009, M-010 (:54, :102, :166–167) | port | Mã chỉ có trong thân patch | Xem lỗi chặn 3 |
| E-020 (:201) | port, hst-ribbon | Có I/O mạng trong crate thuần | Chuyển sang hst-update hoặc shell |
| E-016 (:197) | port, hst-profile | Bản sao tài liệu không phải dữ liệu profile | Đưa vào hst-shell (khôi phục) hoặc mỗi app, dùng chung API lưu |
| E-023 (:204) | port, hst-addins | Trợ lý AI không phải add-in, và hst-addins mở sau V3 (tháng 96+) | Đưa vào crate riêng hoặc shell, chờ chủ dự án duyệt Q6 |
| X-030 (:31) | hst-profile | Mặc định của tài liệu mới (phông, A4, lề) là việc của từng app | Đặt ở app, profile chỉ lưu tùy chọn |
| M-008 (:165) | hst-writer-app | OLE thiếu ứng dụng cũng gặp ở Sheets/Slides | Đưa thông báo dùng chung vào shell, mỗi app một ca INV |
| X-006 (CSV), X-010, X-027 | drop | Inventory khuyên viết lại X-006. X-010/X-027 là chế độ UI hiện có | Đã gắn “owner to confirm”, đúng thủ tục. Giữ trong câu hỏi |

## Câu hỏi chỉ chủ dự án trả lời được (đã gộp với 7 câu của plan.md)

1. Ai xác nhận ngày T0, nhân sự 2–3 hay 5 người, người A, người B sạch (có tuyển mới không) và người duyệt độc lập? Ai cấp máy, token và giấy phép Office? Bộ cũ được bao nhiêu người, khi riêng rebase 438 patch đã có thể cần hơn 1/4 sức?
2. Đơn vị nào cấp mẫu tài liệu/macro, bản đã ký, holdout và công cụ kiểm của nhà nước/CA? Dùng TSA và SubFilter nào?
3. Hồ sơ quyền cho Python AGPL, module C++ 1.0.3, mẫu, phông và icon (gồm Colibre) đã có chưa? Có cho tác giả gốc xuất module HST từ patch ra dạng độc lập không?
4. Danh sách giấy phép: có cho Unicode-3.0, OFL-1.1 (chỉ phông), MPL-2.0 dùng nguyên vẹn, BSL-1.0, CC0 và CDLA-Permissive-2.0 không? Có cho PDFium làm renderer dự phòng không?
5. Có chấp nhận WebView (Tauri) làm phương án dự phòng nếu IME trên toolkit native trượt không?
6. Updater: khóa Ed25519 mới hay giữ khóa cũ với namespace riêng? Ai duyệt xoay khóa? Chứng thư Authenticode (EV/HSM) và Apple Developer ID do ai giữ?
7. Có xác nhận bỏ X-006, X-010, X-027, I-017, I-018, X-016, I-015 và bộ đếm click banner không? Hệ quả với nhà quảng cáo, OXT, chế độ thanh công cụ cũ và SharePoint xử lý thế nào?
8. E-023: duyệt nhà cung cấp AI, nội dung gửi đi, consent và nơi lưu khóa, hay giữ chức năng này ở bộ cũ?
9. Có chấp nhận lịch Writer ở tháng 66–108 với 2–3 người không, hay đặt cổng xét lại nhân sự/phạm vi sau PDF v1 và Slides v1?
10. Chính sách cho bộ 1.0.x trong thời gian chuyển tiếp: tính năng mới viết dạng module HST mỏng, và ai làm phần sửa phía bộ cũ cho chuyển giao/liên kết?
11. Ngưỡng thí điểm, phạm vi chart/hiệu ứng v1, đơn vị thí điểm, hai chu kỳ ổn định, thời hạn hỗ trợ bộ cũ, chuẩn trợ năng cần đạt và danh sách distro Linux được hỗ trợ?
12. Có xin ý kiến pháp lý về mã do AI sinh (khả năng bảo hộ, nguy cơ nhiễm mã LibreOffice) trước khi dùng tác tử làm vai B không?
