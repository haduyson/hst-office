# 01 · Nền móng, phòng sạch và phép đo

## Bối cảnh và đầu ra

T0 là ngày có bản phát hành HST Office **1.0.4** cho người dùng (quyết định 22/11/2026). Điều phối ghi tag, SHA và bộ cài đã ký làm mốc chuẩn trước khi mở kho riêng tư `hst-core`. Trước T0 chỉ làm [việc chuẩn bị pha 00](phase-00-pre-t0-preparation.md). Vai và quy trình phòng sạch cho tác tử theo [mô hình vận hành](agent-operating-model.md). Tham chiếu [tổng hợp quyết định](../261118-1615-office-core-replacement-research/synthesis.md), [báo cáo Opus](../261118-1615-office-core-replacement-research/report-claude-opus.md), [báo cáo Astra](../261118-1615-office-core-replacement-research/report-codex-astra.md) và [kiểm thử CHITUP](../261118-1615-office-core-replacement-research/report-chitup-analysis.md).

## Phạm vi sở hữu và giao diện

Pha 01 sở hữu `Cargo.toml`, `Cargo.lock`, `rust-toolchain.toml`, `.cargo/**`, `.github/**`, `deny.toml`, `LICENSE*`, `THIRD_PARTY_NOTICES*`, `clean-room/**`, `specs/**`, `crates/hst-qa/**` và `qa/**` ở gốc. Chỉ quản trị tích hợp sửa manifest gốc và lockfile. Pha ứng dụng sở hữu manifest, mã, bản dịch, vector thử và test trong cây của chính nó. Kho mẫu thật do QA giữ ở ngoài Git. HST viết mã sản phẩm bằng Rust theo `LicenseRef-HST-Proprietary`. Tệp dữ liệu, tài nguyên, bộ cài và cấu hình CI có định dạng riêng.

| Tầng trong một Cargo workspace | Crate/gói và chiều phụ thuộc cho phép |
|---|---|
| Giá trị | `hst-model` chứa ID, đơn vị, hình học và kiểu lỗi cơ sở. Không kéo OS, giao diện, XML hay crate ứng dụng. |
| Năng lực thuần | `hst-ooxml, hst-ovba, hst-command, hst-ribbon, hst-i18n, hst-fonts, hst-text, hst-render, hst-pdf-export` cung cấp hợp đồng. `hst-ovba` đọc/ghi CFB và dự án VBA (OVBA), dùng chung cho Sheets/Writer mà không kéo interpreter. Mô hình → không phụ thuộc ngược. `hst-text` dùng bộ phân giải font, `hst-render` tiêu thụ hình học và glyph, `hst-pdf-export` tiêu thụ danh sách vẽ. Phần lựa chọn thiết bị GPU/CPU thuộc desktop. |
| Nghiệp vụ | `hst-pdf, hst-slides, hst-sheets, hst-calc, hst-writer, hst-equation, hst-viet-tools, hst-vba`. Chỉ phụ thuộc năng lực thấp hơn theo danh sách cạnh duyệt. Sheets dùng calc. Các app dùng hàm Việt/phương trình khi cần. `hst-vba` chỉ giữ ngôn ngữ, runtime và trait `MacroHost`, không phụ thuộc crate app. Host Excel/Word nằm trong gói desktop của Sheets/Writer. Các lõi ứng dụng không phụ thuộc chéo. |
| Dịch vụ native | `hst-profile, hst-desktop, hst-update, hst-handoff, hst-addins, hst-ocr`. `hst-ocr` bọc lõi OCR trung lập mang từ 1.0.4. `hst-update` giữ cả tải và kiểm feed banner. Triển khai OS, khóa hồ sơ, cài đặt, dịch vụ ngoài tiến trình. Phần keystore PDF dùng feature native hoặc adapter của app PDF, tách khỏi đích WASM. |
| Lắp ghép | `hst-shell` nối dịch vụ và UI dùng chung. `hst-pdf-app` ở `apps/hst-pdf`, ba gói `hst-{slides,sheets,writer}-app` ở `crates/hst-*/desktop`. Toolkit vẽ UI chỉ nằm ở shell/app. Adapter trợ năng của hst-desktop được phép dùng AccessKit theo target native. `hst-migration` điều phối chuyển mặc định bằng API desktop và hand-off. |
| Kiểm định | `hst-qa` là runner có quyền đọc hiện vật thử. Không crate đưa vào bộ cài nào phụ thuộc runner. Fixture thử tổng hợp có nguồn, khác với dữ liệu dùng khi chạy sản phẩm. |

Học cách CHITUP chia theo định dạng và năng lực qua 73 crate đã quan sát. Mỗi ranh giới ở đây có bên dùng, chủ sở hữu và test. Bắt đầu bằng lát cắt PDF, chỉ tạo crate còn lại khi giao hợp đồng đầu tiên. `cargo metadata --locked --format-version 1` cấp đồ thị cho `hst-qa layers`. Kiểm cả đường bắc cầu theo từng target/feature sản xuất, phát hiện chu trình, dependency OS/UI lọt vào lõi, và dev-dependency bị kéo vào binary. `cargo deny check` bổ sung kiểm nguồn, giấy phép, advisory và crate cấm.

## Yêu cầu phòng sạch và quyền sử dụng

Quy trình chi tiết, vai của từng tác tử, container B và rủi ro pháp lý nằm ở [mô hình vận hành tác tử](agent-operating-model.md#quy-trình-phòng-sạch-cho-tác-tử). Pha 01 biến quy trình đó thành công cụ có test.

1. **Bên A** (Claude Opus, vùng cũ) được đọc repo cũ, mã HST, phần mô tả patch, chạy HST/Office như hộp đen và đọc chuẩn (ECMA-376, ISO 32000-2, ETSI EN 319 142, MS-VBAL/OVBA/OFORMS). Đặc tả chỉ chứa hành vi, vector vào/ra và phản ví dụ, có dẫn nguồn. Bộ lọc của vùng trao đổi chặn khối mã dài hơn 5 dòng và định danh nội bộ LibreOffice trước khi ký gói.
2. **Bên B** (Codex Astra chính, Claude Opus phiên sạch phụ) chỉ chạy trong container không mount `/home/office`, `/data` hay home của máy chủ, HOME rỗng không có bộ nhớ tác tử, mạng qua proxy allowlist. Chỉ thấy gói đặc tả đã ký, fixture đã lọc, checkout `hst-core` và mirror crate. Tác tử từng bảo trì 1.0.x hoặc viết đặc tả của module không làm B cho module đó. Không dùng chỉ dẫn trong prompt làm rào truy cập.
3. **Nhật ký** chỉ-thêm gồm transcript phiên B, log proxy, log auditd/fanotify cho vùng cũ (kỳ vọng 0) và các lần bị từ chối. CI thử container bằng tệp mồi và đòi nhận "từ chối".
4. **Tài sản HST.** Python HST hiện theo AGPL, module C++ 1.0.3 mang tiêu đề MPL. Chỉ port nguyên sau khi chủ dự án ký cấp lại `LicenseRef-HST-Proprietary` theo hồ sơ tác giả (P-03). Module chỉ nằm trong patch được tác giả gốc tách ra tệp độc lập có SPDX, lịch sử và quét tương đồng (P-04). Tệp tách ra vẫn là đầu vào của bên A, không đưa thẳng vào container B. Phần móc LibreOffice, mã MPL và tệp thiếu chứng cứ đi đường A đặc tả, B viết lại. Áp dụng cho cả test, bản dịch, biểu tượng, mẫu và nhị phân. Ghi quyết định theo ID kiểm kê.
5. **Quét tương đồng** ngoài container trên mỗi PR của B: k-gram k=12 token thô và k=20 token chuẩn hóa, chuỗi ≥ 40 ký tự, chuỗi mồi. 0 phát hiện chưa giải thích. Phát hiện thì cách ly PR, thu hồi phiên, giao phiên B họ mô hình khác viết lại. Thiếu chỉ mục hoặc nhật ký là chưa đạt. [Quy định kiểm trước phát hành PDF](../261118-1700-hst-pdf-standalone/phase-07-beta-hardening-release.md)
6. **Giấy phép** (quyết định 18/11 18:37): cho phép MIT, Apache-2.0, BSD-2-Clause/3-Clause, ISC, Zlib, Unicode-3.0, OFL-1.1 (chỉ cho phông) và MPL-2.0 chỉ khi crate bên thứ ba dùng nguyên, không sửa. Cấm GPL/LGPL/AGPL và mọi mã chép từ LibreOffice. `deny.toml` ghi danh sách này, kèm danh sách crate MPL được duyệt theo tên và phiên bản. Duyệt cả phông, dữ liệu CLDR, theme, thư viện native và tệp nhúng. Sinh SBOM từ lock và từ cây bộ cài giải nén, sinh `THIRD_PARTY_NOTICES` bằng cargo-about và kiểm notices có trong gói thật (CHITUP hỏng ở điểm này). Công cụ đối chiếu chỉ chạy trên máy QA.

## Thực hiện và tiêu chuẩn kỹ thuật

1. Khóa toolchain, edition, MSRV và dependency theo commit/lock sau thử nghiệm. PR nhỏ, rustfmt, Clippy với cảnh báo là lỗi. Giao diện công khai có đơn vị, ví dụ lỗi và giới hạn tài nguyên. Cấm `unsafe` mặc định. Adapter FFI biệt lập ghi bất biến, quyền sở hữu bộ nhớ, luồng và test vòng đời. Không `unwrap/expect` dữ liệu người dùng. Parser giới hạn kích thước giải nén, số phần/tầng, thời gian và hủy thao tác được.
2. Dùng `Result<T, DomainError>` phân biệt dữ liệu lỗi, thiếu quyền, phiên bản không hỗ trợ, lỗi I/O, hủy và mất năng lực bảo toàn. Biên UI ánh xạ sang MessageId vi/en + tham số kiểu hóa. Ghi sự kiện cục bộ có mức, mã lỗi, phiên bản build và thời lượng trên máy thử. Bộ lọc bỏ tên người, đường dẫn, khóa, PIN, nội dung, tên tệp/chứng thư trước ghi. Log xoay 2 × 1 MB. Phiên người dùng chỉ gửi báo cáo sập khi đã xem trước và bấm Gửi.
3. CI PR Linux x64, Windows x64, macOS arm64/x86_64 (chạy trên runner phù hợp trước phát hành). Mỗi OS chạy unit, contract, mở/lưu/hủy và bộ ca vi/en. WASM `wasm32-unknown-unknown`, `aarch64-apple-ios` và `aarch64-linux-android` kiểm từng lõi khả chuyển, tắt adapter native. Đây là CI bắt buộc để giữ đường mobile mở. Nightly chạy fuzz parser, sanitizer ở biên FFI, khôi phục sau hết đĩa/mất điện, GPU hỏng và mẫu vàng trên máy riêng. Máy thật chạy DPI, IME, in và ký trước stable.
4. Profile release dùng LTO, strip symbol/debug sau khi lưu symbol riêng kèm build ID, giảm codegen units, `--remap-path-prefix` cho repo, Cargo registry và home. Dùng `panic=abort` cho exe đã kiểm đường khôi phục. Test/unwind và tiến trình cần biên ABI dùng profile thích hợp, không unwind qua FFI. So manifest binary/debug/installer, quét đường dẫn riêng, secret, tài liệu thử và symbol ngoài danh sách export. Chỉ public key nằm trong binary, khóa ký và symbol server phân quyền ngoài runner build. Đây là biện pháp giảm thông tin lộ, không cam kết chống dịch ngược tuyệt đối.
5. QA đánh mã mẫu đã được đồng ý, giữ nguồn gốc, SHA, lớp quyền, ứng dụng/phiên bản tham chiếu, locale, bộ font, DPI, đơn vị, tính năng, kết quả mong đợi và người duyệt. Hướng tới bộ nền 120 XLSX, 100 DOCX, 40 PPTX theo nghiên cứu. Riêng PDF giữ đủ 40 tệp ký + 60 tệp xem theo kế hoạch gốc. Bổ sung DOCM/XLSM, add-in, Draw/ODG, lỗi cũ, macro cơ quan và bộ đối chứng âm/dương. Giữ riêng 20% theo họ tài liệu/nguồn để tránh rò biến thể sang tập huấn luyện. Mẫu ký nguyên byte trên máy kín. Khử danh tính chỉ trên bản dành cho hình ảnh. CI công khai nội bộ chỉ chạy fixture tổng hợp được cấp quyền.
6. Runner chụp trang 150 dpi, so vùng và trang bằng SSIM, ΔE, hộp chữ, số dòng/trang và thứ tự lớp. So OOXML đã chuẩn hóa tên/ID quan hệ có ánh xạ, các phần lạ yêu cầu giữ nguyên byte, macro và media. Đối chiếu mở → sửa một vùng → lưu bản sao → mở lại bằng Office thật và HST. Dùng kết quả tính lại của Excel, phân trang Word, khung hình PowerPoint, trạng thái Adobe/công cụ VN. Khác biệt ứng dụng tham chiếu phải có người giải thích. Mỗi phép đo trả JSON, diff, exit code và ID ca. Thiếu runner/mẫu là chưa đạt.
7. Đo cold/warm startup tới trang có nội dung, p50/p95 mở/lưu/in/tính lại/đổi trang, RSS toàn cây tiến trình, frame time, kích thước gói. Ghi số lượt, cache, phiên bản font/driver, máy và hash tệp, không dùng mốc khởi tạo cửa sổ thay mốc có trang. So bộ HST hiện hành (mốc 1.0.4) và phần mềm tham chiếu trên cùng máy. Hai đợt baseline lệch trung vị ≤10%. Ký ngưỡng theo fixture trước khi mở holdout. Số PDF lấy từ [sáu phép thử G0](../261118-1700-hst-pdf-standalone/phase-02-g0b-spikes-go-no-go.md).
8. IME hiện thiếu phép thử. Đây là **điều kiện chặn toolkit**. Dùng ma trận S1 của PDF: UniKey/EVKey/OpenKey và IME hệ thống theo OS, Telex và VNI, preedit và chế độ gõ phím xóa. Thêm IBus/Fcitx, X11/Wayland. Scancode thật, Wayland theo kịch bản quay màn hình khi không tiêm phím được. 60 từ khó × 3 lượt, sửa giữa từ, chọn/dán, gõ nhanh, hoàn tác, mất focus. So chuỗi commit NFC, caret/preedit và dấu. Không tự chuẩn hóa toàn bộ văn bản đọc từ tệp. G0 chạy S1 trên ô tìm/lý do ký, mật khẩu, số trang và ô soạn nhiều dòng của nguyên mẫu. Tại cổng riêng từng app, chạy lại trên canvas chữ Slides/PDF, ô Sheets và thân Writer bằng control thực, ở cả hai locale. Toolkit native Rust chỉ được chọn nếu không mất/lặp/sai ký tự. WebView trong thử nghiệm gốc chỉ dùng đối chứng. Nếu native trượt, sửa adapter hoặc thử toolkit Rust khác rồi chạy lại.

## Kiểm thử, quyết định và quay lui

Các lệnh trong bộ kế hoạch là **hợp đồng cho kho tương lai**. `hst-qa` phải có exit khác 0 khi thiếu fixture, ca bị bỏ qua hoặc thiếu bằng chứng thủ công bắt buộc.

```sh
cargo fmt --all -- --check
cargo clippy --workspace --all-targets --locked -- -D warnings
cargo test -p hst-qa --locked
cargo run -p hst-qa -- layers
cargo deny check
cargo run -p hst-qa -- clean-room
cargo run -p hst-qa -- corpus
cargo run -p hst-qa -- ime
cargo run -p hst-qa -- perf
for t in wasm32-unknown-unknown aarch64-apple-ios aarch64-linux-android; do
  cargo check --target "$t" --no-default-features --locked \
    -p hst-model -p hst-ooxml -p hst-ovba -p hst-command -p hst-i18n -p hst-text \
    -p hst-calc -p hst-viet-tools -p hst-equation -p hst-vba
done
```

Cho mở gói triển khai khi có T0 (1.0.4 đã phát hành), container B và nhật ký đạt, spec ký, CI đồ thị và nguồn quyền đạt, bộ tham chiếu chạy được. G0 không thông qua UI nếu một ca IME bắt buộc trượt hoặc thiếu máy. Có thể làm độc lập đặc tả và phép đo khác. Rủi ro lớn là mẫu thật ít, font không có quyền, runner macOS thiếu, rò rỉ qua container hoặc mô hình nhớ mã LibreOffice. Giữ nhánh thử ngoài phát hành, cách ly golden sai nguồn, thay bộ font/runner và tái lập baseline có phê duyệt. Suite cũ tiếp tục xử lý tài liệu.
