# Mô hình vận hành bằng tác tử AI và phòng sạch

Quyết định chủ dự án 22/11/2026 13:22–13:25: nhân lực chủ yếu là tác tử AI, chủ dự án duyệt. Tệp này thay mọi giả định "đội 2–5 dev người" trong bản 18/11. Các pha khác dẫn chiếu tệp này cho vai, quy trình phòng sạch, rủi ro pháp lý và những bước bắt buộc có người thật.

## Vai và công cụ

Đã kiểm ngày 22/11/2026: `codex-cli 0.166.0` có `codex exec -m <model> -s read-only|workspace-write`. Danh mục model của Codex có `gpt-6.2-astra` (Astra mạnh nhất hiện có), `gpt-6.2-sol`, `gpt-6-astra` (mặc định trong cấu hình hiện tại). Sol chưa có bằng chứng trong dự án nên chưa giao vai chính.

| Vai | Ai đảm nhận (đề xuất) | Được làm | Không được làm |
|---|---|---|---|
| Chủ dự án | Người thật, duy nhất | Duyệt cổng G0, cổng phát hành từng app, đổi mặc định, bỏ LibreOffice. Ký hash gói đặc tả rủi ro cao. Duyệt mẫu ngẫu nhiên phòng sạch. Giữ token, chứng thư, tài khoản, quan hệ với đơn vị | Không cần đọc mã. Không ký thay luật sư |
| Điều phối (S0) | Phiên Claude chính, như thông lệ 1.0.x | Chia phiếu, cấp lease, chạy hàng đợi nhập mã, tổng hợp báo cáo cổng | Không viết mã sản phẩm, không làm vai B |
| Bên A (đặc tả) | Claude Opus 5.5. Codex Astra soát chéo | Đọc repo cũ `/home/office`, mã HST, phần mô tả patch, chạy HST/Office như hộp đen, đọc chuẩn. Viết đặc tả hành vi, vector vào/ra, fixture tổng hợp | Không chép mã hay định danh nội bộ LibreOffice vào đặc tả. Không làm vai B cho module mình đã viết đặc tả |
| Bên B (triển khai) | Codex `gpt-6.2-astra` làm chính, Claude Opus phiên sạch làm phụ | Chỉ trong container B: đọc gói đặc tả đã ký, fixture đã lọc, repo `hst-core`, mirror crate | Không truy cập repo cũ, cây build, `/data/hst-*`, bộ nhớ tác tử hay lịch sử phiên ngoài container |
| Soát mã | Họ mô hình khác với người viết (Astra viết thì Opus soát và ngược lại) | Chạy test hẹp, kiểm DoD, đọc báo cáo tương đồng | Không tự nhập trunk |
| Cố vấn | Fable (kongming) | Trả lời một quyết định thiết kế khó, kèm bằng chứng | Không viết mã, không làm A/B |
| Kiểm toán phòng sạch | Công cụ tự động ngoài container B, chủ dự án đọc kết quả | Quét tương đồng, quét chuỗi mồi, đối chiếu nhật ký | Không đưa nguồn LibreOffice vào container |

Tác tử bảo trì bộ 1.0.x (vá lỗi, bảo mật, A3) thuộc vùng cũ. Họ được làm bên A, không bao giờ làm bên B.

## Quy trình phòng sạch cho tác tử

**Ba vùng tách biệt.**

1. **Vùng cũ (L):** `/home/office`, `/data/hst-office-build`, `/data/hst-upstream`, `/data/hst-agents`, các worktree `/home/wt/**`, cây build trên HST4/HST5. Bên A và tác tử bảo trì 1.0.x làm việc ở đây.
2. **Vùng trao đổi (S):** repo riêng `hst-specs`. Bên A đẩy đặc tả vào đây. Bộ lọc tự động chạy trước khi ký: không có khối mã dài hơn 5 dòng trừ trích từ chuẩn hoặc mã HST đã có quyền, không có định danh nội bộ LibreOffice ngoài danh sách cho phép (tên lệnh `.uno:` chỉ làm alias), quét tương đồng với chỉ mục LibreOffice bằng 0 phát hiện chưa giải thích. Đầu ra là gói `tar` kèm SHA-256 và chữ ký. Gói thuộc module rủi ro cao (chữ ký số, VBA, bộ tính, phân trang, trộn thư) do chủ dự án ký hash. Gói khác do người soát khác họ ký.
3. **Vùng triển khai (B):** thư mục trên máy chủ ngoài mọi đường dẫn vùng L, ví dụ `/srv/hst-core-b/`. Mỗi phiên B chạy trong một container rootless riêng:
   - mount duy nhất: checkout `hst-core` (chỉ ghi đường lease), gói đặc tả (chỉ đọc), gói fixture đã lọc (chỉ đọc), mirror crate (chỉ đọc);
   - không mount `/home/office`, `/data`, `/root`, socket Docker hay thư mục home của máy chủ;
   - HOME mới, rỗng. Không có `~/.claude/projects/**/memory`, `~/.claude/agent-memory`, `~/.codex/*.sqlite`, lịch sử phiên hay CLAUDE.md của repo cũ. Chỉ có tệp chỉ dẫn vai B viết riêng;
   - mạng chỉ ra qua proxy allowlist tới API model và mirror crate. Không tìm kiếm web trong phiên B;
   - khóa API nạp qua secret mount lúc chạy, không ghi vào image, log hay transcript;
   - **danh tính tách theo vùng:** mỗi vùng (A, B, soát) dùng tài khoản/dự án API riêng, UID máy chủ riêng, không tiếp tục (resume) phiên từ vùng khác. Không dùng chung đăng nhập Codex/Claude của máy chủ;
   - checkout `hst-core` mới, không có remote hay git object nào của repo cũ; mirror crate và gói đầu vào ghim theo hash, container từ chối gói không có trong manifest phiên.

**Nhật ký truy cập.** Lưu vào kho chỉ-thêm (append-only, chuỗi hash), giữ suốt vòng đời sản phẩm cộng 5 năm [Đoán]:
- transcript phiên B (JSONL của Claude Code hoặc phiên Codex) và danh sách gói đặc tả/fixture theo hash;
- log proxy mạng;
- log auditd/fanotify trên máy chủ cho mọi lần tiến trình của UID container chạm vùng L. Kỳ vọng bằng 0;
- kết quả các lần thử bị từ chối.

**Cổng cách ly ở G0.** Chỉ đạt khi: (1) ca đối chứng chủ động chạm tệp mồi vùng L từ UID container và bộ ghi nhận bắt được đúng UID; (2) mọi phép thử chéo vùng (đọc đường dẫn, git object, resume phiên, mạng ngoài allowlist) bị chặn; (3) mọi phiên B truy được về manifest đầu vào đã duyệt. Thiếu log của bất kỳ phiên nào làm cổng thất bại.

**Kiểm tự động trên mỗi PR của B.**
- Quét tương đồng k-gram với chỉ mục mã LibreOffice: k=12 trên token thô, k=20 trên token chuẩn hóa, cộng chuỗi ký tự ≥ 40 ký tự. Tiền lệ là `token-similarity-scan.py` đã dùng cho mảng động 1.0.3 ở `/data/hst-agents/sheets-103/simscan/`. Công cụ chạy ngoài container và chỉ trả vị trí trong mã HST.
- Quét chuỗi mồi: vùng L chứa các chuỗi canary ngẫu nhiên. Xuất hiện trong mã, test hay transcript B nghĩa là có rò rỉ.
- CI thử container: đọc `/home/office` và một tệp mồi phải báo lỗi quyền hoặc không tồn tại.
- **Hiệu chuẩn bộ quét** trước G0: tập mẫu dương (đoạn chuyển ngữ C++ → Rust do bên kiểm toán tạo ngoài container) và mẫu âm (mã Rust độc lập). Ghi tỷ lệ bỏ sót và báo nhầm, chỉnh ngưỡng tới khi tỷ lệ bỏ sót đạt mức chủ dự án duyệt. Đo lại mỗi quý.
- Bất kỳ phát hiện nào chưa giải thích: cách ly PR, thu hồi phiên, giao một phiên B khác họ mô hình viết lại từ đặc tả.

**Giới hạn cần nói thẳng.** Phiên mới chỉ sạch về ngữ cảnh. Trọng số của cả hai họ mô hình **có khả năng** đã học mã LibreOffice vì mã này công khai nhiều năm (chưa có bằng chứng trực tiếp, nên coi là rủi ro có thể xảy ra). Container ngăn được việc *đọc*, không ngăn được việc *nhớ*. Vì vậy quét tương đồng là cổng bắt buộc, không phải bước phụ.

## Rủi ro pháp lý khi không có người độc lập

| Rủi ro | Hệ quả | Cách giảm |
|---|---|---|
| Không có hai nhóm người tách biệt. Bằng chứng phòng sạch chỉ còn là nhật ký kỹ thuật | Khi tranh chấp, HST không có lời khai độc lập. Giá trị chứng minh yếu hơn phòng sạch cổ điển | Nhật ký chỉ-thêm và đầy đủ. Luật sư duyệt giao thức trước T0. Chủ dự án duyệt mẫu ngẫu nhiên có biên bản |
| Mô hình tái tạo mã LibreOffice (MPL-2.0) từ trí nhớ | MPL-2.0 là copyleft theo tệp: tệp chứa mã bị phủ phải công bố theo MPL, kèm nguy cơ khiếu nại. Không lan sang toàn sản phẩm. Khắc phục bằng viết lại | Quét tương đồng mỗi PR, ngưỡng 0 phát hiện chưa giải thích. Viết lại bằng họ mô hình khác khi trùng |
| Mã do AI sinh có thể không được bảo hộ quyền tác giả (luật Việt Nam yêu cầu tác giả là cá nhân; cần luật sư xác nhận) | Đối thủ chép được mã bị lộ mà HST khó kiện theo quyền tác giả | Bảo vệ chính bằng bí mật kinh doanh và hợp đồng: mã đóng, phân quyền, strip binary. Lưu dấu vết đóng góp sáng tạo của người (quyết định, đặc tả, duyệt) |
| Một người duyệt tất cả | Không có kiểm soát chéo, dễ bỏ sót | Kiểm toán tự động chặn cứng. **Chuẩn duy nhất:** luật sư duyệt giao thức trước G0 (hoặc chủ dự án ghi chấp nhận rủi ro *quy trình* nếu chưa thuê được, kèm hạn) và **bắt buộc** kiểm 20 mẫu trước khi phát hành PDF v1 công khai. Thành phần MPL-2.0 phân phối: ghi nơi lấy mã nguồn và notices theo điều 3.2 của MPL |
| Gửi mã, đặc tả, mẫu tài liệu lên API của nhà cung cấp model | Lộ bí mật hoặc dữ liệu cá nhân trong mẫu của cơ quan | Chỉ dùng gói API có cam kết không huấn luyện trên dữ liệu; ghi thời hạn lưu và cách yêu cầu xóa của từng nhà cung cấp. Trước khi gửi: lọc dữ liệu cá nhân, metadata, nội dung nhúng khỏi fixture và transcript. Mẫu thật của cơ quan không đi vào bất kỳ phiên model nào; lab chạy mẫu thật cục bộ và chỉ chuyển kết quả sai khác đã lọc. Kho transcript chỉ điều phối và chủ dự án đọc được |
| Python HST hiện theo AGPL-3.0, module C++ 1.0.3 mang tiêu đề MPL | Chỉ port nguyên được khi HST là chủ quyền tác giả và tự cấp lại giấy phép | Lưu chứng từ quyền theo từng tệp: tác giả trong `git log`, hợp đồng với người đóng góp/nhà thầu nếu có, văn bản cấp lại `LicenseRef-HST-Proprietary` do chủ dự án ký. Luật sư xác nhận mẫu văn bản. Tệp thiếu chứng từ đi đường A đặc tả, B viết lại. Chấp nhận rủi ro không thay được quyền còn thiếu |

**Đề xuất duyệt mẫu ngẫu nhiên.** Mỗi tháng, hoặc tại mỗi cổng app nếu sớm hơn, chọn ngẫu nhiên 5% PR của B đã nhập (tối thiểu 10) cùng mọi PR có phát hiện tương đồng. Chủ dự án (hoặc luật sư) kiểm: truy vết tới đặc tả, nhật ký đủ, không có định danh LibreOffice, báo cáo quét sạch. Ký biên bản. Danh sách chọn sinh từ seed công bố trước để không chọn lọc có chủ đích.

## Bước bắt buộc phải có người thật

1. **Token ký số thật:** người giữ token cắm và nhập PIN trên máy Windows/macOS thật cho S3, PDF-05/06 và beta. Tác tử chuẩn bị kịch bản và đọc kết quả.
2. **Word, Excel, PowerPoint thật** có giấy phép trên máy Windows (và macOS khi tuyên bố hỗ trợ) làm oracle. Tác tử điều khiển bằng script, nhưng máy và giấy phép do người cấp. Ca chênh lệch còn tranh cãi do người phân xử.
3. **Máy thật:** HST4/HST5 (Windows), macOS arm64 và Intel, Linux X11/Wayland, GPU cũ, DPI 100–250%, ít nhất 3 mẫu máy in, bàn phím thật cho UniKey/EVKey/OpenKey. Mỗi bản toolkit cần ít nhất một phiên gõ tay có người.
4. **Thí điểm với đơn vị:** 3–5 đơn vị, 8 tuần cho mỗi app, có người chứng kiến tác vụ theo kịch bản và IT đơn vị đồng ý.
5. **Mẫu và đồng ý:** cơ quan cấp mẫu thật, giấy đồng ý sử dụng, holdout.
6. **Chứng thư và tài khoản:** Authenticode (EV/HSM), Apple Developer ID và notarization, khóa cập nhật, tài khoản cửa hàng nếu làm mobile.
7. **Pháp lý:** luật sư duyệt giao thức phòng sạch và mẫu ngẫu nhiên.

## Năng lực và cách ước lịch

Mọi con số dưới đây là [Đoán] cho tới khi đo lại ở G0.
- **Song song:** 4–8 phiên B, 1–2 phiên A, 1 điều phối, 1–2 phiên soát. Giới hạn thật không phải số tác tử mà là: thời gian duyệt của chủ dự án (giả định 1–2 giờ/ngày), máy lab dùng chung với bộ 1.0.x, runner CI macOS/Windows, dung lượng đĩa máy chủ (`/data` 93% ngày 20/11), hạn mức và chi phí API.
- **Chia sức:** giữ 25–35% năng lực tác tử và máy lab cho bộ 1.0.x (vá lỗi, bảo mật, nâng lõi LibreOffice với hơn 500 bản vá).
- **Đơn vị công:** một "ngày tác tử" trong danh mục phiếu ≈ 6–8 giờ chạy của một phiên, gồm CI và sửa sau soát. Một phiên B chạy 16–20 giờ/ngày, tức 2–3 ngày tác tử mỗi ngày lịch [Đoán].
- **Thông lượng:** 4–8 phiên × 2–3 = 8–24 ngày tác tử/ngày. Phiếu trung bình 2,5 ngày → **3–10 phiếu nhập trunk mỗi ngày** sau G0, trước khi trừ phần dành cho 1.0.x [Đoán]. Nhịp 1.0.x (ngày 15/11 nhập khoảng 20 nhánh vá nhỏ trong 14 giờ) không áp thẳng được vì mã Rust mới thêm vòng đặc tả, quét tương đồng và oracle.
- **Số phiếu ước tính [Đoán]:** PDF v1 200–300, Slides v1 250–400, Sheets v1 600–900 (có 530 hàm Excel), Writer v1 700–1.100.
- **Phần tác tử không nén được:** phiên token, beta (8 tuần với PDF theo kế hoạch PDF; 8 tuần là đề xuất [Đoán] cho app khác), chu kỳ ổn định, thời gian chờ mẫu và đơn vị, thời gian chủ dự án duyệt. Lịch ở [plan.md](plan.md) cộng các khoảng này một cách tường minh.
- **Hiệu chỉnh:** sau G0 và sau mỗi cổng app, đo phiếu/ngày, tỷ lệ bị trả lại, thời gian chờ lab, số phát hiện tương đồng. Lập lại lịch bằng số đo, không bằng ước lượng ban đầu.
