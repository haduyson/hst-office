# Pha 01 — G0-A: nền móng, clean-room, bộ mẫu, khung đo (tuần 1–2 sau T0)

## Bối cảnh
- Đây là ứng dụng đầu tiên trên lõi mới, theo quyết định ngày 18/11/2026: mô hình sở hữu (a) và làm HST PDF trước.
- HST PDF hiện có là khoảng 4.000 dòng C++ chạy trên VCL, PDFium-qua-LibreOffice và `svl::crypto`, mang tiêu đề MPL. Phần đó **không mang sang được**. Chỉ dùng hành vi, UX, test và báo cáo lỗi làm đặc tả (`synthesis.md` mục "HST PDF hiện có").
- Tiền lệ clean-room của HST:
  - đặc tả ở `/data/hst-agents/sheets-103/cleanroom/spec-dynamic-arrays.md`;
  - quét k-gram ở `/data/hst-agents/sheets-103/simscan/`, với k=12 cho token thô và k=20 sau chuẩn hóa (`plans/261117-2258-hst-office-1-0-3/reports/phase-4e-sheets.md` §5).

## Yêu cầu
1. Repo riêng, mã đóng, tách khỏi `/home/office`. Tên đề xuất: `hasontech/hst-core`, repo GitHub private. Việc chọn tên và quyền truy cập là câu hỏi cho chủ sở hữu.
2. Quy trình clean-room có vai trò, quyền đọc, nhật ký và cổng kiểm tra.
3. Kho mẫu vàng có kiểm soát quyền, cộng với bộ mẫu tổng hợp chạy được trên CI công cộng.
4. Khung đo hiệu năng và khung so ảnh dùng chung cho mọi phép thử ở pha 02.
5. Số nền đo trên HST PDF 1.0.3 và Adobe Reader.

## Bố cục workspace Rust
Cố định ngay từ đầu. Các crate `hst-*` lõi **cấm** phụ thuộc egui, Tauri, winit hay wry. `cargo deny` (mục `bans` theo từng crate) và một bài test đồ thị phụ thuộc trên CI bảo đảm điều này.

```
hst-core/
  crates/
    hst-pdf-model/     đọc PDF, bản sửa, xref, mã hóa, ghi gia tăng      (lõi, không UI)
    hst-pdf-render/    trait PageRenderer + backend pdfium | hayro       (lõi)
    hst-pdf-text/      trích chữ, tìm có dấu (NFC, bỏ phân biệt hoa thường), vùng chọn (lõi)
    hst-pdf-verify/    kiểm chữ ký, phân loại kết quả, kho gốc tin cậy    (lõi)
    hst-pdf-sign/      CMS/PAdES, TSA, hình chữ ký, chuẩn bị ByteRange    (lõi)
    hst-keystore/      KeySource: pkcs11 | win-cng | win-capi | macos-keychain | pfx (lõi, có mã theo hệ điều hành)
    hst-print/         in theo hệ điều hành                                (lõi + nền tảng)
    hst-platform/      gắn kiểu tệp, một phiên bản chạy, chuyển giao HST Office (nền tảng)
    hst-update/        manifest schema 2 + Ed25519, Bảng tin HST         (lõi)
    hst-i18n/          chuỗi tiếng Việt (bảng khóa→chuỗi), định dạng ngày dd/mm/yyyy
    hst-ui-ribbon/     bộ dàn ribbon v3: hàm thuần (dữ liệu + đo chữ → hình chữ nhật), không toolkit
    hst-ui-kit/        lớp vẽ ribbon/banner/KeyTips cho toolkit đã chọn, theme HST
  apps/hst-pdf/        ứng dụng: cửa sổ, bảng ký, thanh trạng thái
  tools/               visual-diff, perf-probe, simscan, corpus-gen (sinh PDF tiếng Việt bằng krilla)
  specs/               đặc tả clean-room (đầu vào duy nhất cho người cài đặt)
  clean-room/          nhật ký đọc, cam kết của người cài đặt, kết quả quét
  deny.toml, THIRD_PARTY_NOTICES.md (sinh tự động), xtask/
```

## Quy trình clean-room (bắt buộc)
| Vai trò | Được đọc | Không được đọc | Đầu ra |
|---|---|---|---|
| **Người viết đặc tả (nhóm A)** | ISO 32000-2; ETSI EN 319 142-1/-2; ETSI EN 319 122; RFC 5652, 5035, 3161, 5280, 6960; PKCS#11 3.x; tài liệu Microsoft về CNG/CryptoAPI; tài liệu Apple về Keychain/CryptoTokenKit; báo cáo lỗi trong `plans/reports/*pdf*\|*signature*\|*token*\|*stamp*`; trợ giúp `lam-viec-voi-pdf.html` và `ky-so-usb-token.html`; `check-pdf-viewer.py`, `check-pdf-signature-box.py`; `hstpdfviewer.ui`; quan sát hộp đen HST PDF 1.0.3 và Adobe | thân mã C++ của LibreOffice và của các tệp `xmlsecurity/source/hstpdf/*` | `specs/*.md`, chỉ mô tả hành vi, định dạng byte, thông báo tiếng Việt và ca kiểm thử |
| **Người cài đặt (nhóm B; người và AI agent)** | `specs/`, chuẩn công khai, tài liệu crate, mã trong repo `hst-core` | toàn bộ `/home/office/upstream`, `/home/office/patches`, các worktree `/home/wt-*`, `/data/hst-build-queue`, `/data/hst-upstream`; mọi báo cáo trong `plans/reports` (vì chúng có tên hàm và `file:dòng` của LibreOffice) | mã Rust và test |
| **Người kiểm clean-room** (chủ sở hữu chỉ định) | cả hai phía | — | duyệt đặc tả (không chứa định danh, đường dẫn hay mã LibreOffice) và duyệt kết quả quét |

Cơ chế:
- **AI agent nhóm B** chạy trong một checkout riêng, đề xuất `/data/hst-core/`. Thiết lập quyền deny `Read`/`Bash` tới các đường dẫn cấm (qua `.claude/settings.json` của repo mới).
- **Kiểm tra truy cập:** mỗi phiên agent ghi danh sách tệp đã mở vào `clean-room/journal/`. Cổng CI so danh sách này với các đường dẫn cấm.
- **Người nhóm B** ký bản cam kết chưa từng đọc mã `xmlsecurity`, `svl/source/crypto`, `vcl/source/pdf`, `vcl/source/filter/ipdf`, `sdext/source/pdfimport`, `comphelper` (phần NSS). Ai đã đọc thì chỉ được làm nhóm A.
- **Ghi nhận về người lập kế hoạch:** khi lập kế hoạch này, tôi đã vô tình thấy khoảng 10 dòng thân diff `comphelper` (khởi tạo NSS) ở đầu `hst-digital-signature.patch`. Vì vậy người lập kế hoạch thuộc nhóm A và không viết mã ký. Phần ký mới không dùng NSS.
- **Định dạng đặc tả:** mỗi đặc tả có các mục mục tiêu, nguồn (chuẩn kèm số mục), hành vi, thông báo tiếng Việt, ca kiểm thử và câu hỏi mở. Ví dụ: `specs/sign-pades.md`, `specs/keystore-windows.md`, `specs/verify-status.md`, `specs/viewer-ux.md`, `specs/signature-appearance.md`.

## Kho mẫu vàng
- **Đường dẫn:** `/data/hst-samples/pdf/`. Chủ là `root:hst-samples`, quyền thư mục `0750` và tệp `0640`. Chỉ người có tên trong nhóm được đọc. Không nằm trong git và không đưa lên runner GitHub.
- **Thư mục con:**
  - `incoming/` (`0700`, chỉ chủ sở hữu): tệp gốc từ cơ quan.
  - `golden/`: bản đã duyệt cho kiểm thử nội bộ.
  - `redacted/`: bản đã che nội dung, chỉ dùng cho kiểm thử render; việc che làm mất chữ ký.
  - `refs/`: ảnh trang Adobe 150 dpi, kết quả của các công cụ kiểm.
  - `holdout/`: 20 % số mẫu, không dùng khi phát triển, chỉ dùng để nghiệm thu.
- **Tệp mẫu sẵn có:** chép 3 tệp `/home/img/filekyso.pdf`, `/home/img/7667…signed.signed.signed.pdf` và `/home/img/api-gopy.pdf` vào `golden/` với tên mã `S001`–`S003`.
- **`manifest.json`**, mỗi mẫu một bản ghi:
  - `id`, `sha256`;
  - nhóm nguồn đã mã hóa (ví dụ "UBND-cấp-tỉnh"), không ghi tên cơ quan;
  - số hồ sơ đồng ý;
  - dữ kiện cấu trúc: số trang, phiên bản, mã hóa, số chữ ký, SubFilter, quét hay có chữ;
  - kết luận kỳ vọng cho mỗi chữ ký.
- **Thu thập:**
  - Chủ sở hữu xin văn bản đồng ý của cơ quan, theo mẫu ở pha 07.
  - Mục tiêu tối thiểu 40 tệp ký thật: ít nhất 5 nhà CA, ít nhất 10 tệp nhiều chữ ký, ít nhất 5 tệp có TSA, ít nhất 5 tệp bị sửa sau khi ký, ít nhất 5 tệp mã hóa AES chỉ có mật khẩu chủ.
  - Thêm 60 tệp chỉ để xem: tệp quét, JBIG2/JPX, biểu mẫu, phông TCVN3 nhúng, A3 ngang, khoảng 1.000 trang.
- **Ẩn danh:** tệp có chữ ký không ẩn danh được nếu không làm hỏng chữ ký. Vì vậy chỉ giữ ở `golden/` (quyền hạn chế). Mọi đầu ra của test chỉ in CN đã che (4 ký tự đầu + "…") và thumbprint rút gọn, như các báo cáo HST4 đã làm.
- **Bộ mẫu tổng hợp cho CI:**
  - `tools/corpus-gen` sinh PDF tiếng Việt (giống nội dung `pdf_samples.py`, viết lại) ở các khổ, mã hóa, số trang 6/50/300/1.000;
  - ký sẵn bằng PKI thử nghiệm và SoftHSM2;
  - thêm bộ mẫu công khai có giấy phép rõ ràng (xem câu hỏi mở về nguồn).

## Khung đo (dùng cho pha 02 và 07)
- **`tools/perf-probe`** khởi chạy ứng dụng với một tệp và đo từ bên ngoài, để mọi ứng dụng (mới, HST Office, Adobe) được đo cùng một cách.
  - Bắt đầu tính giờ lúc tạo tiến trình.
  - Chụp vùng cửa sổ 60 lần/giây cho tới khi vùng trang có mực khớp ảnh tham chiếu (ngưỡng SSIM ≥ 0,9).
  - Bộ nhớ là tổng của cả cây tiến trình:
    - Windows: `PeakWorkingSetSize` và `PrivateUsage`;
    - Linux: `VmHWM` và tổng `Pss` của `smaps_rollup`;
    - macOS: `phys_footprint` từ `footprint`.
  - Ứng dụng mới có thêm mốc nội bộ khi đặt `HST_PDF_TIMING=1`, ghi JSON Lines. Mốc này chỉ để đối chiếu.
- **`tools/visual-diff`:** ảnh 150 dpi, so theo từng trang bằng SSIM, kèm phần trăm điểm ảnh lệch quá ΔE 10. Xuất HTML gồm ảnh lệch.
- **Số nền:** chạy ngay ở tuần 2, khi 1.0.3 đã phát hành.
  - Ứng dụng: HST Office 1.0.2 và 1.0.3 (HST PDF) và Adobe Acrobat Reader bản hiện hành.
  - Máy: HST4, HST5, máy Linux đo (VM103 hoặc máy chủ phát triển), máy macOS.
  - Lưu kết quả ở `/data/hst-samples/perf/baseline-<ngày>.json`.

## Các bước
1. Tạo repo và workspace rỗng, gồm `deny.toml` (cho phép MIT, Apache-2.0, BSD-2/3, ISC, Zlib, Unicode-3.0, OFL-1.1 cho phông, MPL-2.0 chỉ khi dùng crate nguyên vẹn, xem pha 07) và CI ba hệ điều hành (build + `cargo deny` + bài test cấm phụ thuộc UI).
2. Viết `clean-room/PROTOCOL.md`, mẫu cam kết, cấu hình deny cho agent, cổng nhật ký.
3. Người viết đặc tả lập `specs/viewer-ux.md` từ trợ giúp, `.ui`, test và báo cáo lỗi. Bắt đầu `specs/verify-status.md` và `specs/sign-pades.md`.
4. Dựng kho mẫu và `manifest.json`, `corpus-gen`, `perf-probe`, `visual-diff`.
5. Đo số nền trên các máy, khi chủ sở hữu cho phép dùng máy.

## Kiểm tra
- CI xanh ba hệ điều hành.
- `cargo deny check` sạch.
- Bài test đồ thị phụ thuộc chứng minh crate lõi không kéo theo UI.
- Agent nhóm B thử đọc `/home/office/patches/...` và bị từ chối; lần thử được ghi lại.
- `manifest.json` hợp lệ theo schema; quyền thư mục đúng (`stat`).
- Chạy số nền 2 lần, độ lệch trung vị không quá 10 %.

## Rủi ro
| Rủi ro | Khả năng × tác động | Giảm thiểu |
|---|---|---|
| Không đủ người chưa từng đọc mã LibreOffice | Cao × Cao | Tuyển dev mới cho nhóm B; AI agent chạy với deny rule. Người cũ của HST làm nhóm A |
| Cơ quan không cho dùng tệp | Trung bình × Cao | Bắt đầu bằng 3 tệp sẵn có và bộ tổng hợp; xin đồng ý qua khách hàng hiện có |
| Rò tài liệu thật | Thấp × Cao | Quyền `0750`, không lên CI công cộng, che danh tính trong mọi đầu ra |

## Quay lui
Pha này chỉ tạo repo, tài liệu và kho mẫu. Khi hủy dự án: lưu trữ repo, giữ kho mẫu theo thỏa thuận với cơ quan hoặc xóa theo hồ sơ đồng ý. Không có gì ảnh hưởng HST Office.
