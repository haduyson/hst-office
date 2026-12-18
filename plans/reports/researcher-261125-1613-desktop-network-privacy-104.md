# HST Office desktop 1.0.4: dữ liệu gửi ra mạng (đối chiếu trang quyền riêng tư)

Phạm vi: chỉ đọc mã ở tag `v1.0.4` (`af721b12`) bằng `git show` và `git grep`, cùng tài liệu và báo cáo trong repo. Không SSH vào máy chủ, không chạy ứng dụng.
Viết tắt: `PY/` = `extensions/hst-vietnamese-tools/python/hst_office/`; `PATCH/` = `patches/libreoffice/`.
Trang được đối chiếu: `website/office.hasontech.vn/quyen-rieng-tu/index.html`. Tệp này giống nhau ở tag và ở `main` (commit `fb89ac3a`, 22/11). Trang có các mục 1–6. Báo cáo coi "Phần 3.1–3.5" là các mục 1–5 của trang.

Cách khoanh vùng: ở tag chỉ có 6 mô-đun Python thực sự mở kết nối mạng: `ai_http.py`, `banner_http.py`, `citation_lookup_http.py`, `error_report_http.py`, `update_fetch.py` và `update_download.py`. Các mô-đun khác import `urllib` chỉ để dùng `urllib.parse`. `scripts/check-extensions.py` chặn import mạng ở mọi mô-đun khác. Các patch `hst-*` không thêm mã HTTP C++ nào; URL trong patch chỉ là liên kết mở khi người dùng bấm.

---

## A. Trợ lý AI (từ 1.0.3)

| Câu hỏi | Kết quả | Bằng chứng |
|---|---|---|
| Nhà cung cấp | Có 3 nhà cung cấp: OpenAI (`api.openai.com/v1/responses`), Google Gemini (`generativelanguage.googleapis.com/v1beta/models/<model>:generateContent`) và Anthropic Claude (`api.anthropic.com/v1/messages`, `anthropic-version: 2023-06-01`). Không có nhà cung cấp mặc định. | `PY/ai_providers.py` `PROVIDERS`, `chat_request`; `PATCH/hst-extension-settings-core.patch` (schema `AI.xcs`: `Provider` mặc định rỗng) |
| Bật/tắt | Mặc định tắt: `/org.hasontech.hstoffice.AI/Enabled = false`. Khi tắt hoặc chưa chọn nhà cung cấp, các lệnh bị làm mờ. Quản trị viên khoá được (giá trị finalized được đọc là locked). | `AI.xcs` trong `hst-extension-settings-core.patch`; `PY/ai_config.py` `active_provider`, `load`; `PY/ai_handler.py` `command_enabled` |
| Khoá API lưu ở đâu | Khoá **không** nằm trong tệp cấu hình. Thứ tự: (1) kho khoá của hệ điều hành; (2) nếu không có, kho mật khẩu của HST Office, nhưng **chỉ khi** người dùng đã đặt mật khẩu chính riêng (mật khẩu chính mặc định không được dùng); (3) nếu không, khoá chỉ giữ trong bộ nhớ tới khi đóng ứng dụng. | `PY/ai_keystore.py` `Keystore._store`, `ContainerStore` (`isDefaultMasterPasswordUsed`), `SessionStore` |
| — Windows | Credential Manager, generic credential, target `HSTOffice/AI/<provider>`, `CRED_PERSIST_LOCAL_MACHINE` (bảo vệ bằng đăng nhập Windows, không roaming). | `PY/ai_keystore_windows.py` |
| — macOS | Login Keychain, service `HST Office AI`, account = `<provider>`. | `PY/ai_keystore_macos.py` |
| — Linux | Secret Service qua libsecret: schema `vn.hasontech.hstoffice.AI`, thuộc tính `application=hst-office-ai`, `provider=<provider>`, nằm trong collection mặc định (keyring tự mã hoá). | `PY/ai_keystore_linux.py` |
| — Kho mật khẩu HST | URL `vnd.hasontech.hstoffice.ai://<provider>`, user `api-key`, mã hoá bằng mật khẩu chính của người dùng. | `PY/ai_keystore.py` `URL`, `ContainerStore.set` |
| Cấu hình không bí mật | `/org.hasontech.hstoffice.AI`: `Enabled`, `Provider`, `OpenAIModel`, `GeminiModel`, `ClaudeModel`. Các giá trị này nằm trong hồ sơ người dùng (registrymodifications), không mã hoá, và không chứa khoá. | `PY/ai_config.py` `DEFAULTS` |
| Khi nào gửi | (1) Khi bấm **Gửi** trong hộp thoại Trợ lý AI. (2) Trong Tùy chọn, khi bấm **Tải danh sách** (GET danh sách mô hình) hoặc **Kiểm tra khóa** (gửi system "Trả lời đúng một từ.", user "Xin chào"). Không có yêu cầu chạy nền. | `PY/ai_dialog.py` `on_send`; `PY/ai_options_requests.py` `load_models`, `test_key`; docstring `PY/ai_client.py` |
| Gửi những gì | **System prompt** cố định tiếng Việt theo hành động (`COMMON` + `FORMULA_WRITE` / `FORMULA_EXPLAIN` / `HELP` / `WRITING`). Với **Hỏi cách dùng**, system kèm bản đồ ribbon (thẻ › nhóm › lệnh) của ứng dụng đang mở, đọc từ chính bộ cài. **User text** là nội dung ô nhập, người dùng sửa được trước khi gửi, gồm: câu hỏi; hoặc **văn bản đang chọn** (Hỗ trợ viết: điền sẵn từ vùng chọn, ô bảng tính hoặc shape); hoặc **công thức của ô hiện tại** (Giải thích công thức); hoặc mô tả công thức kèm địa chỉ ô đích, địa chỉ vùng dữ liệu và **tên cột ở dòng đầu** (tối đa 40 cột, mỗi tên 60 ký tự, không gửi số liệu). Ngoài ra gửi tên mô hình, khoá API (header `Authorization: Bearer` / `x-goog-api-key` / `x-api-key`) và `User-Agent: HSTOffice/<release>`. OpenAI có thêm `store: false`. | `PY/ai_texts.py` (`COMMON`, `help_system`, `writing_system`, `formula_request`); `PY/ai_dialog.py` `prefill`, `request`; `PY/ai_document.py` `selected_text`, `data_region`; `PY/ai_http.py` `send` |
| Toàn bộ tài liệu? | Không tự gửi. Chỉ gửi vùng chọn mà người dùng điền sẵn hoặc tự gõ, tối đa 60.000 ký tự (`MAX_PROMPT`). Nếu người dùng chọn cả tài liệu thì phần chọn đó được gửi. Không gửi tên tệp, tài khoản hay mã máy. Nút **Xem nội dung sẽ gửi** hiện đúng system và user text. | `PY/ai_providers.py` `MAX_PROMPT`; `PY/ai_dialog.py` `show_preview` |
| Gửi thẳng hay qua HASONTECH | **Gửi thẳng tới nhà cung cấp.** Helper chỉ cho phép HTTPS tới đúng 3 host, cổng 443, không theo chuyển hướng (để khoá không lộ sang URL khác) và không cookie. Helper chạy trong tiến trình riêng; khoá đi qua stdin. Proxy theo Tùy chọn ▸ Internet. | `PY/ai_http.py` `allowed`, `_NoRedirect`; `PY/ai_client.py` `http_transport` |
| Lịch sử trò chuyện | Không có. Mỗi lần gửi là một lượt đơn (một system và một user message, không kèm lượt trước). Câu trả lời chỉ nằm trong bộ nhớ của hộp thoại. Trong `ai_*.py` không có mã nào ghi tệp, ngoài việc đọc `notebookbar.ui`. Nhật ký cục bộ chỉ ghi exception (`diag_log.exception`), không ghi prompt. Việc nhà cung cấp lưu dữ liệu ra sao do chính sách của họ quyết định. | `PY/ai_dialog.py` `finished`; `git grep open(\|write` trên `ai_*.py` |
| Chưa nhập khoá | Không gửi gì. `Settings.check()` báo lỗi `nokey` trước khi gọi transport; hai nút trong Tùy chọn cũng đi qua `check()`. Khi trợ lý tắt, lệnh bị làm mờ và chỉ hiện thông báo. | `PY/ai_client.py` `Settings.check`, `complete`, `list_models`; `PY/ai_handler.py` `dispatch` |
| Thời hạn | Yêu cầu trò chuyện: 120 s cộng 30 s dự phòng. Danh sách mô hình: 20 s. | `PY/ai_client.py` `DEADLINE`, `MODELS_DEADLINE`, `GRACE` |

## B. Banner từ system.hasontech.vn

Ở tag này banner **có gọi mạng thật**, vì khoá công khai đã được nhúng: `PY/banner_verify.py` `PUBLIC_KEY = e6da7d4b…70e6`. Nếu `PUBLIC_KEY` rỗng thì ứng dụng chỉ dùng bộ banner đóng sẵn.

### B1. Tải về

- **Thứ được tải:**
  - `GET https://system.hasontech.vn/hst-office/banners.json`, tối đa 65.536 byte;
  - `GET …/banners.json.sig`, tối đa 128 byte;
  - ảnh của từng banner mà manifest liệt kê (`image` 1x/2x/3x và `sizes` 360/640/960 ×96 @1x/@2x), mỗi ảnh ≤ 300 KiB.
  - Ảnh chỉ được tải khi chưa có trong bộ đệm `$(user)/hst-banners/images/`, rồi kiểm SHA-256 và kích thước.
  - Host ảnh và đích bấm được phép: `hasontech.vn` và các subdomain, cùng đúng ba host `echatbot.vn`, `espace.vn`, `aidelam.com`.
  - Bằng chứng: `PY/banner_feed.py` `BannerFeed._refresh`; `PY/banner_schema.py` `client_specs`; `PY/banner_urls.py` `FEED_URL`, `allowed_url`; `docs/BANNERS.md` mục Manifest contract.
- **Tần suất:**
  - Tối đa một lần mỗi 86.400 giây (`INTERVAL`), tính cả lần thất bại, chung cho mọi ứng dụng và tiến trình dùng cùng hồ sơ. Lần thử được "giữ chỗ" bằng tệp `last-attempt` trước khi gửi yêu cầu.
  - Lần đầu chạy từ job `onFirstVisibleTask` (`org.hst.office.BannerStartup`), sau khi giao diện rảnh (`ui_idle`).
  - Phiên chạy lâu sẽ kiểm tra lại khi widget gọi feed.
  - Thời hạn 5 giây mỗi yêu cầu.
  - Bằng chứng: `PY/banner_schema.py` `INTERVAL = 86400`; `PY/banner_feed.py` `refresh_async`, `_refresh` (`cache.claim_attempt`); `PY/banner_fetch.py` `TIMEOUT = 5`.
- **Tham số chính xác:**
  - URL cố định, không query string.
  - Header gồm `User-Agent: HSTOffice/<release>` (ví dụ `HSTOffice/1.0.4`, **không kèm hệ điều hành**) và `Accept: */*`.
  - Không gửi ngôn ngữ, hệ điều hành, mã máy, cookie hay Referer.
  - Chỉ theo chuyển hướng cùng origin.
  - Proxy theo cấu hình office.
  - Bằng chứng: `PY/banner_http.py` `request`; `PY/banner_uno.py` (truyền `release["release"]` từ `data/hst/release.json` = `1.0.4`).
- **Ghi đè cho thử nghiệm:** khoá chuyên gia `/org.hasontech.hstoffice.Banners/FeedURL` chỉ nhận URL HTTPS không có query. Khi URL feed khác `FEED_URL`, báo cáo lượt hiển thị không được gửi (`production = False`). Đây không phải tuỳ chọn tắt chính thức. Bằng chứng: `PY/banner_urls.py` `feed_url`; `PY/banner_feed.py` `_report_impressions`.

### B2. Báo lượt hiển thị (impressions)

- **Đếm:**
  - Một lượt = một thẻ banner đứng hiển thị ít nhất 1 giây trong cửa sổ đang thấy.
  - Số đếm cộng trong bộ nhớ, rồi ghi vào `$(user)/hst-banners/impressions.json` tối đa 60 giây một lần. Tệp có dạng `{"schemaVersion":1,"days":{"<ngày máy>":{"<id>":n}}}` và giữ tối đa 7 ngày.
  - Bằng chứng: `docs/BANNERS.md` mục Display counting; `PY/banner_impressions.py`; `PATCH/hst-ribbon-banner-impressions.patch`.
- **Khi gửi:** trong cùng lần thử hằng ngày của feed, sau khi giữ chỗ và **trước** yêu cầu manifest, nếu có số đếm.
  - Không gửi khi `PUBLIC_KEY` không hợp lệ, khi chạy gói thử, khi có `FeedURL` ghi đè, hoặc khi không có gì để gửi.
  - Bằng chứng: `PY/banner_feed.py` `_refresh` → `_report_impressions`; `PY/banner_impressions_report.py` `may_send`, `report`.
- **Yêu cầu chính xác:**
  - `POST https://system.hasontech.vn/hst-office/impressions`;
  - header `Content-Type: application/json`, `User-Agent: HSTOffice/1.0.4`, `Accept: */*`;
  - không theo chuyển hướng.
- **Thân yêu cầu:** `{"schemaVersion":1,"release":"1.0.4","days":[{"day":"YYYY-MM-DD","counts":{"<id>":n,…}}]}`, tối đa 8 KiB, bỏ ngày cũ nhất trước nếu vượt.
  - Bằng chứng: `PY/banner_impressions_report.py` `body`; `PY/banner_http.py` `post_status`.
- **Định danh máy:** không có mã máy, install ID hay ID ẩn danh nào. Máy chủ vẫn thấy IP của kết nối như mọi yêu cầu.
- **Tắt được không:** **Không.** Không có tuỳ chọn người dùng, không có khoá quản trị, và không phụ thuộc `SendInstallId` (quyết định của chủ dự án ngày 14/11/2026).
  - Bằng chứng: `docs/BANNERS.md` mục "No opt-out"; docstring `PY/banner_feed.py` `BannerFeed.__init__`.
  - Banner cũng không ẩn được: `docs/BANNERS.md` mục Ribbon widget; `PATCH/hst-banner-always-visible.patch`.
- **Kết quả theo mã trả về:** 2xx/400 thì xoá số đã gửi; 413 thì bỏ ngày cũ nhất; trường hợp khác thì giữ lại để thử ngày sau (tối đa 7 ngày). Bằng chứng: `PY/banner_impressions_report.py` `after_response`.

### B3. Báo lượt bấm (clicks)

- Mọi `url` của banner (cả bộ đóng sẵn) là `https://system.hasontech.vn/hst-office/go/<id>`. Ứng dụng xoá query cũ và thêm `utm_source=hst-office&utm_medium=banner&utm_campaign=hst-office-1-0`.
- Khi người dùng bấm:
  - (1) Ứng dụng gửi một `HEAD https://system.hasontech.vn/hst-office/banners.json` để kiểm tra máy chủ còn sống, thời hạn 1,5 giây, cùng `User-Agent` và proxy, không có định danh.
  - (2) Nếu mã trả về < 500, **trình duyệt hệ thống** mở `/go/<id>?utm_…`; máy chủ đếm lượt bấm rồi trả 302 tới trang giải pháp. Nếu không, trình duyệt mở `https://hasontech.vn?utm_…`.
  - Yêu cầu tới `/go/` do trình duyệt gửi, nên mang User-Agent và cookie của trình duyệt (nếu có). Ứng dụng không gửi định danh nào.
- Không tắt được (theo B2).
- Bằng chứng: `PY/banner_click.py` `destination`; `PY/banner_urls.py` `click_url`; `PY/banner_http.py` `head_status`; `docs/BANNERS.md` mục Click counting.

### B4. Phía máy chủ (chỉ theo tài liệu và báo cáo trong repo)

- **Lượt hiển thị:**
  - Bảng `banner_impression_daily` có khoá `integration, slug, day, release` và các cột `impressions`, `reports`.
  - Theo báo cáo: "No IP, machine id or User-Agent is stored". nginx đặt `access_log off` và `error_log /dev/null crit` cho `/hst-office/impressions`. IP chỉ giữ trong bộ nhớ của bộ giới hạn tần suất.
  - Bằng chứng: `plans/reports/fullstack-developer-261112-1042-banner-impressions-server.md`.
- **Lượt bấm:**
  - Có bảng `banner_click_daily` và `banner_click_platform_daily`.
  - `/go/` để `access_log off`; `docs/BANNERS.md` ghi "stores no IP address".
  - Cột "platform" lấy từ đâu (có thể là User-Agent của trình duyệt): **chưa xác minh**.
  - Bằng chứng: `plans/261117-2258-hst-office-1-0-3/reports/internal-traffic-filter.md` mục 3.
- **Tải feed (GET banners.json):** có ghi vào nhật ký truy cập nginx kèm IP và User-Agent. Báo cáo lọc IP nội bộ đã đếm được 888/2269 lượt tải feed theo IP từ log này.
  - Thời gian giữ log nginx trên `system.hasontech.vn`: **chưa xác minh**, repo không ghi.
  - Bằng chứng: `internal-traffic-filter.md` mục 3.
- **Thời gian giữ số liệu tổng hợp** (impressions, clicks): **chưa xác minh**, repo không ghi.
- **Máy nội bộ:** từ 20/11, máy chủ .158 bỏ qua lượt hiển thị, lượt bấm và báo lỗi đến từ IP nội bộ (`HST_INTERNAL_IPS`). Bằng chứng: `internal-traffic-filter.md` mục 2a.

## C. Các kết nối mạng khác của 1.0.x

### C1. Kết nối của chính HST Office

| Kết nối | Khi nào | Gửi gì | Tắt | Trang hiện tại |
|---|---|---|---|---|
| **Kiểm tra cập nhật** (office.hasontech.vn) | Lúc khởi động, nếu `AutoCheck` bật và lần thành công gần nhất đã quá `CheckIntervalHours` (24 giờ). Nếu lỗi: thử lại sau 120 s và 600 s, rồi chờ lần mở sau. Thời điểm chỉ được ghi khi thành công. Lệnh **Kiểm tra cập nhật** chạy bất kỳ lúc nào (`ManualCheck`). | `GET /update/latest-3.json?i=<UUID4>` và `GET /update/latest-3.json.sig`. Khi lỗi đường truyền, chuyển sang `latest-2.json?i=<UUID4>` và `latest-2.json.sig`. Header `User-Agent: HSTOffice/1.0.4 (Windows\|macOS\|Linux\|Other)`, `Accept: */*`, `Cache-Control: no-cache`. Thời hạn 5 s, tối đa 64 KiB. Chỉ theo chuyển hướng cùng origin. | `AutoCheck` (ô "Tự động kiểm tra cập nhật khi khởi động" trong hộp thoại kết quả kiểm tra); `SendInstallId` (Tùy chọn ▸ HST Office ▸ Cập nhật); quản trị viên khoá được. | Có (mục 1–2), nhưng thiếu chi tiết, xem phần D |
| **Tải bộ cài** "Cập nhật ngay" | Chỉ khi người dùng bấm. | Tải lại manifest và chữ ký (**không** kèm `?i=`; `update_install.py` dùng `release_info_for`, không dùng `add_to`). Sau đó `GET` URL bộ cài ghi trong manifest đã ký: hiện là `https://office.hasontech.vn/tai/<bản>/<tệp>`. Mã cũng chấp nhận `github.com/haduyson/hst-office/releases/download/…` và CDN của GitHub. User-Agent giống kiểm tra cập nhật. | `AllowInstall` (quản trị viên). | Có một câu ở mục 1 |
| **Báo lỗi** | Chỉ khi bấm **Gửi** (menu, hoặc lời hỏi một lần sau khi ứng dụng bị đóng đột ngột). | `POST https://system.hasontech.vn/hst-office/api/error-reports`, thời hạn 15 s, không theo chuyển hướng, `User-Agent: HSTOffice/1.0.4`. Thân: `reportId` (UUID ngẫu nhiên mỗi báo cáo), `kind`, `createdAt`, `product.version`, `os.family/version/arch`, `locale`, `app`/`appName`, `description`, `contactEmail` (tuỳ chọn), `installId` (nếu `SendInstallId` bật và đã có mã), `diagnostics` (systemInfo, log đã lọc, crash). Ô **Gửi kèm thông tin chẩn đoán được chọn sẵn**. Nếu thất bại: đề nghị gửi bằng thư điện tử tới lienhe@hasontech.vn. | Không gửi nếu không bấm; lời hỏi sau sự cố có lựa chọn "Không hỏi lại" (`AskAfterCrash`). | Có (mục 3), nhưng thiếu trường |
| **Tra cứu tài liệu tham khảo** | Chỉ khi bấm **Tra cứu** hoặc **Tìm theo dòng đã dán**. | Mã DOI/PMID/arXiv/ISBN hoặc dòng đã dán (≤ 500 ký tự) tới doi.org, api.crossref.org, eutils.ncbi.nlm.nih.gov (`tool=HSTOffice`), export.arxiv.org, openlibrary.org; DataCite qua chuyển hướng của doi.org. `User-Agent: HSTOffice/<release>`. Mặc định không gửi địa chỉ liên hệ; quản trị viên có thể đặt `LookupContact`. | `/org.hasontech.hstoffice.Citations/OnlineLookup` (quản trị viên). | Có (mục 4) |
| **Trợ lý AI** | Xem phần A. | | | **Thiếu** |
| **Banner**: tải feed, báo lượt hiển thị, HEAD khi bấm, `/go/` | Xem phần B. | | Không tắt được | **Thiếu** |
| **Hướng dẫn / Trợ giúp (F1)** | Không gọi mạng. HST build `--without-help`; `HelpRootURL` trỏ tới hướng dẫn offline trong extension. Nút "Thêm" của Mẹo trong ngày cũng mở trang này. Các trang "Lệnh quen thuộc ở đâu?" và "Phím tắt" là tệp cục bộ. | — | — | Không cần nêu |
| **OCR** | Không có OCR trong mã HST ở tag này (không có mô-đun hay patch OCR nào). | — | — | — |
| **Phông** | Mã HST không tải phông: `PY/fonts.py` chỉ liệt kê phông đã cài. Xem thêm mục PackageKit ở C2. | — | — | — |
| **Liên kết trong menu, trình cài, Trang bắt đầu** | Chỉ mở trình duyệt khi người dùng bấm. Đích là `hasontech.vn?utm_source=hst-office&utm_medium=menu\|help\|installer…` hoặc `office.hasontech.vn/quyen-rieng-tu/`. | — | — | Có (mục 6) |

Bằng chứng C1:
- Kiểm tra cập nhật: `PY/update_fetch.py` `fetch_channels`, `_get`; `PY/update_logic.py` `MANIFEST_URL`, `LEGACY_MANIFEST_URL`, `CHECK_INTERVAL`, `TIMEOUT`, `MAX_BYTES`, `user_agent`; `PY/update_job.py` `RETRY_DELAYS = (120, 600)`; `PY/update_config.py` `DEFAULTS`; `PY/update_result.py` (ô `autocheck`); `dialogs/Update.xdl`.
- Tải bộ cài: `PY/update_download.py` `download`; `PY/update_installer.py` `_GITHUB_PATH`, `_REDIRECT_HOSTS`; `website/office.hasontech.vn/update/latest-3.json` (trường `installers.*.url`); `website/office.hasontech.vn/.htaccess` (ghi chú "không qua GitHub").
- Báo lỗi: `PY/error_report_payload.py` `ENDPOINT`; `PY/error_report_http.py` `post`; `PY/error_report_dialog.py` dòng 69 (`check("diagnostics", …, state=True)`); `PY/update_install_id.py` `for_report`; `plans/261106-0144-error-report/api-contract.md`.
- Tra cứu: `PY/citation_lookup.py` `requests_for`, `lookup_reference`, `DEFAULT_CONTACT = ""`; `PY/citation_lookup_http.py`; `PY/citation_lookup_action.py`.
- Trợ giúp: `PATCH/hst-offline-help.patch`; `PATCH/hst-debrand.patch` (tipofthedaydlg); `build-config/*.conf` (`--without-help`, `--without-helppack-integration`); `PY/help_pages.py`.
- Liên kết: `PATCH/hst-defaults.patch` (Common.xcu `Menus/*URL`); `PATCH/hst-about-privacy-link.patch`; `PY/privacy_link.py`.
- Proxy chung cho mọi yêu cầu HST: `PY/office_proxy.py`.

### C2. Dịch vụ mặc định của LibreOffice

| Dịch vụ | Trạng thái trong HST 1.0.4 | Bằng chứng |
|---|---|---|
| Kiểm tra và tải cập nhật của LibreOffice | **Tắt** (không build). | `build-config/{linux-x86_64,windows-x86_64,macos-arm64,macos-x86_64}.conf`: `--disable-online-update` |
| Crash reporter (Breakpad, gửi crashdump) | **Tắt** (không build). HST chỉ ghi nhật ký cục bộ và gửi báo lỗi theo C1. | các `build-config/*.conf`: `--disable-breakpad` |
| Kho extension (extensions.libreoffice.org), "Get more extensions online" | **Tắt.** Liên kết bị ẩn. `ExtensionRepositories/WebsiteLink` và `Menus/ExtensionsURL` rỗng. | `PATCH/hst-extensions.patch`; `PATCH/hst-defaults.patch` |
| Kiểm tra cập nhật extension | **Tắt.** Nút và lệnh bị ẩn, không bao giờ xếp hàng; `ExtensionUpdateURL` rỗng. | `PATCH/hst-extensions.patch` (dp_gui_*); `PATCH/hst-no-libreoffice-runtime-names.patch` (versionrc) |
| Hộp thoại Additions (thêm mẫu, từ điển, chủ đề, biểu tượng, bảng màu, gallery trực tuyến) | **Tắt.** Không mở `AdditionsDialogHelper`; các nút đã bị ẩn. | `PATCH/hst-extensions.patch` (AdditionsDialogHelper.cxx, templatedlg.cxx, sidebargallery.ui, optlingupage.ui, appearance.ui, colorpage.ui) |
| Mẫu (template) | Chỉ có mẫu đóng sẵn, không có kho trực tuyến. | `PATCH/hst-templates-hst-only.patch`; `PATCH/hst-extensions.patch` |
| Trợ giúp trực tuyến (help.libreoffice.org) | **Tắt.** Dùng hướng dẫn offline (C1). | `PATCH/hst-offline-help.patch`; `PATCH/hst-debrand.patch` |
| Mẹo trong ngày | Nội dung cục bộ (20 mẹo HST). Liên kết tới libreoffice.org bị ẩn; liên kết help mở `HelpRootURL` (offline). Chỉ mở khi bấm. | `PATCH/hst-tipoftheday-hst-tips.patch`; `PATCH/hst-debrand.patch` |
| What's New (infobar và hộp thoại) | **Tắt** (`Setup/Product/WhatsNew*` = false). | `PATCH/hst-defaults.patch` (Setup.xcs) |
| Menu Get Involved, Donate, Send Feedback | **Gỡ khỏi menu.** `GetInvolvedURL` và `SendFeedbackURL` rỗng; `DonationURL` = `https://hasontech.vn`. | `PATCH/hst-remove-donation.patch`; `PATCH/hst-defaults.patch`; `PATCH/hst-debrand.patch` (SID_DONATION, SID_GETINVOLVED bỏ tham số ngôn ngữ) |
| Infobar Get Involved / Donate (upstream hiện xen kẽ khoảng 90 ngày) | **Chưa xác minh.** Không patch nào sửa đoạn này trong `sfx2/source/view/viewfrm.cxx` (upstream 26.8.3.1, dòng 1769–1825, chỉ tắt bởi `ENABLE_WASM_STRIP_PINGUSER`). Có thể vẫn hiện. Dù hiện, infobar cũng không tự gọi mạng: nút Donate mở `https://hasontech.vn`, nút Get Involved mở URL rỗng. | `/data/hst-upstream/libreoffice-26.8.3.1-pristine/sfx2/source/view/viewfrm.cxx`; `git grep viewfrm.cxx` trên patch (chỉ `hst-read-only-toggle`, `hst-ribbon-feature-search`) |
| LanguageTool (kiểm ngữ pháp từ xa) | **Có trong bản build** (khi build có curl) nhưng **tắt mặc định** (`Linguistic/GrammarChecking/LanguageTool/IsEnabled = false`, `BaseURL` rỗng). HST không đổi giá trị này. Nếu người dùng tự bật, văn bản đang kiểm tra sẽ được gửi tới máy chủ LanguageTool; User-Agent mang phiên bản engine. Giao diện tuỳ chọn của HST còn hiện mục này hay không: **chưa xác minh**. | `Repository.mk` upstream (`$(if $(ENABLE_CURL),LanguageTool)`); `officecfg/.../Linguistic.xcs` upstream; `PATCH/hst-hide-engine-version.patch` (ghi chú User-Agent) |
| Cài phông còn thiếu qua PackageKit (Linux) | Upstream `PackageKit/EnableFontInstallation = true`; HST không đổi. Khi tài liệu cần phông chưa có, LibreOffice có thể nhờ PackageKit của hệ điều hành tìm gói (có thể truy cập kho gói của bản phân phối). Bản Linux có bật DBus/PackageKit không: **chưa xác minh**. | `officecfg/.../Common.xcs` upstream; `vcl/unx/generic/fontmanager/fontconfig.cxx:1262` upstream |
| Kiểm tra chữ ký số (OCSP/CRL qua NSS hoặc CryptoAPI), dấu thời gian TSA | Tuỳ hệ điều hành và chứng thư. TSA chỉ dùng khi người dùng cấu hình. **Chưa xác minh.** | — |
| Kết nối do tài liệu kích hoạt (ảnh hoặc liên kết ngoài, hàm `WEBSERVICE()` của Calc, mở tệp WebDAV/CMIS) | Hành vi upstream, không có patch HST nào thay đổi. **Chưa xác minh** mặc định cụ thể. | — |
| Cập nhật trên Linux .deb (`apt-get` qua pkexec, hoặc PackageKit) | Sau khi người dùng đồng ý cài; công cụ gói của hệ điều hành có thể truy cập kho gói. **Chưa xác minh.** | `PY/update_helper_scripts.py` dòng 70 |

---

## D. Điểm lệch giữa trang quyền riêng tư hiện tại và hành vi thật

1. **Banner hoàn toàn không được nhắc**, cả trên trang lẫn trong `docs/PRIVACY.md`. Thực tế, mỗi ngày ứng dụng:
   - tải `banners.json`, `.sig` và ảnh từ system.hasontech.vn;
   - **luôn gửi số lượt hiển thị** (POST /hst-office/impressions), không tắt được;
   - khi bấm thì gửi HEAD và qua `/go/<id>` để đếm lượt bấm.
   Câu mở đầu "Không theo dõi bạn dùng ứng dụng thế nào" cần ghi rõ ngoại lệ này: đây là số đếm tổng hợp theo banner và ngày, không có mã máy.
2. **Trợ lý AI (1.0.3+) không được nhắc trên trang**, dù dòng đầu trang ghi "Áp dụng cho HST Office 1.0.2 trở lên". `docs/PRIVACY.md` đã có mục này.
3. **Mục 2 sai:** "Mã chỉ đi kèm yêu cầu kiểm tra cập nhật, không kèm bất kỳ thứ gì khác". Từ 1.0.2, báo cáo lỗi cũng kèm `installId` (`update_install_id.for_report`), và nhãn ô tuỳ chọn trong ứng dụng ghi "…khi kiểm tra cập nhật và báo lỗi".
4. **Mục 1:** "Yêu cầu chỉ mang phiên bản HST Office và tên hệ điều hành" cần ghi thêm `?i=<mã>` (mục 2 có nhắc, nhưng mục 1 dùng chữ "chỉ"). Về tần suất "tối đa một lần mỗi ngày": thời điểm chỉ được ghi khi thành công, nên nếu lỗi thì mỗi lần mở ứng dụng thử lại, cộng 2 lần thử lại sau 2 và 10 phút; lệnh thủ công chạy không giới hạn. Nên nêu máy chủ (office.hasontech.vn) thấy IP và ghi nhật ký truy cập.
5. **Mục 3 thiếu trường gửi đi:** thư liên hệ (tuỳ chọn), ngôn ngữ giao diện, phiên bản hệ điều hành và kiến trúc, mã máy ẩn danh, `reportId` và thời điểm. Cũng thiếu thông tin rằng ô "Gửi kèm thông tin chẩn đoán" **được chọn sẵn**, và rằng báo cáo được giữ 180 ngày (trừ báo cáo đang ở trạng thái Mới hoặc Đang xử lý, theo `api-contract.md`).
6. **Tải bộ cài:** `docs/PRIVACY.md` ghi "tải bộ cài từ trang phát hành GitHub". Manifest 1.0.4 thật trỏ `office.hasontech.vn/tai/…` (`.htaccess`: "không qua GitHub"). Trang web không nêu nguồn tải; nếu bổ sung thì ghi office.hasontech.vn.
7. **User-Agent tới bên thứ ba:** các yêu cầu AI và tra cứu trích dẫn gửi `HSTOffice/<release>` tới nhà cung cấp hoặc dịch vụ nước ngoài. Trang không nêu (chi tiết nhỏ).
8. **LanguageTool của LibreOffice** (tắt mặc định, người dùng tự bật được, gửi văn bản ra ngoài) không được nhắc. Nên có một dòng nếu mục này còn hiện trong Tùy chọn.
9. **Không thuộc ứng dụng nhưng liên quan:** chính trang quyền riêng tư (và website) nạp Google Analytics (`G-LRLQZ0R9QJ`) khi người dùng cuộn, bấm hoặc gõ phím, hoặc sau 4 giây. Các liên kết UTM trong ứng dụng dẫn tới các trang này. Trang hiện không nói về việc website dùng GA.
10. **Tài liệu nội bộ lệch nhau:** `api-contract.md` ghi diagnostics "off by default", nhưng mã (`state=True`) và `docs/PRIVACY.md` là "chọn sẵn".

## Câu hỏi còn mở

1. Thời gian giữ nhật ký truy cập nginx (IP, User-Agent, `?i=`) trên office.hasontech.vn (.239) và system.hasontech.vn (.158): repo không ghi.
2. Bảng impressions, clicks và các bảng thống kê cập nhật được giữ bao lâu? Có xoá định kỳ không?
3. `banner_click_platform_daily` lấy "platform" từ đâu (User-Agent trình duyệt?), và có lưu gì khác ngoài số đếm không?
4. Bộ đếm .239 có cửa sổ `ip`, `install` và `noid` (`telemetry-test-leak.md`), tức là máy chủ cũng đếm máy theo IP khi không có `?i=`? Script `/usr/local/lib/hst/hst-office-downloads.py` không có bản sao trong repo nên chưa đọc được. Trang có cần nói rằng IP được dùng để đếm máy không?
5. Infobar Get Involved / Donate của upstream có thực sự hiện trong HST 1.0.4 không (cần thử trên hồ sơ có `LastTime*Shown` cũ)?
6. Trang LanguageTool trong Tùy chọn ▸ Thiết lập ngôn ngữ còn hiện không? Bản Linux có bật PackageKit (cài phông tự động) không?
7. Chủ dự án có muốn trang nói rõ rằng báo lượt hiển thị banner **không tắt được**, hay muốn thêm tuỳ chọn tắt trước khi công bố?

Status: DONE_WITH_CONCERNS
Summary: Đã xác minh từ mã ở tag v1.0.4: AI (gửi thẳng tới 3 nhà cung cấp, khoá nằm trong kho khoá hệ điều hành, không có lịch sử), banner (tải hằng ngày, báo lượt hiển thị luôn bật, không mã máy, không tắt được) và 6 điểm mạng HST cùng các dịch vụ LibreOffice đã tắt. Trang quyền riêng tư thiếu hẳn banner và AI, và sai ở câu "mã máy chỉ đi kèm kiểm tra cập nhật".
Concerns/Blockers: thời gian giữ log và số liệu trên máy chủ, script đếm trên .239, infobar upstream, LanguageTool/PackageKit: chưa xác minh.
