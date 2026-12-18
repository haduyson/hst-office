# Giao việc cho tác tử và nhập vào trunk

Mỗi phiếu dưới đây giao cho **một phiên tác tử bên B** (Codex `gpt-6.2-astra` chính, Claude Opus phiên sạch phụ) chạy trong container B, một chủ crate (tác tử điều phối giữ lease) và một người soát thuộc họ mô hình khác. Chủ dự án không duyệt từng phiếu, chỉ duyệt cổng và mẫu ngẫu nhiên theo [mô hình vận hành tác tử](agent-operating-model.md). Phiếu đặc tả (F-03, L10N nguồn) do bên A làm ngoài container. Thời lượng là công của tác tử cho **một lát được ghi rõ** [Đoán], tính bằng ngày làm việc có đầu vào sẵn. Thời gian xin quyền, đợi lab, pilot và review tính riêng theo [lịch](plan.md). Phát hành ứng dụng đòi tập hợp nhiều phiếu. Một phiếu xanh không chứng minh cả tính năng đã đạt.

## Cách lấy đúng một phiếu

- `C/<crate>` là phiếu hợp đồng, **1–3 ngày [Đoán] cho mỗi crate** có tên trong [bản đồ](phase-01-foundation.md). Chủ crate giữ riêng manifest crate, `src/lib.rs`, `src/main.rs` nếu có, `src/api/**`, các `mod.rs` đăng ký con, index của test target, catalog/registry hợp nhất. Đầu vào là bảng hợp đồng pha sở hữu, spec A đã ký và danh sách consumer. Giao kiểu/trait có phiên bản, miền lỗi và reason ID, một fixture có quyền và bộ test phía provider/consumer. Chạy `cargo check -p <crate>` và `cargo test -p <crate> --test contract`. Chỉ đạt khi reviewer bên dùng có thể biên dịch lời gọi thật với ví dụ đầu vào/đầu ra. Test hành vi trên backend thật là điều kiện nhập PR implementation sau đó. Không công bố capability cho bản chỉ có trait.
- Trong bảng, tên rút gọn `model`, `calc`, `slides-app`, v.v. chỉ package `hst-model`, `hst-calc`, `hst-slides-app`. Ký hiệu `crate:vùng/{a,b}` cấp **mỗi biến thể một ID con riêng**, ví dụ `PDF-05/csp` ghi `crates/hst-pdf/src/keystore/csp/**`. Đường thử riêng là `tests/cases/<ID-con>/**`, fixture tổng hợp là `tests/data/<ID-con>/**`. Nếu bảng ghi tên target, chủ crate giữ index `tests/<target>.rs` để kết nối các ca con. App PDF ở `apps/hst-pdf`. App desktop còn lại ở `crates/hst-<app>/desktop`. Vùng viết khác (profile/CI/spec/manifest gói) ghi trực tiếp trong bảng.
- Một dòng có `{...}` quy định cùng DoD, quy mô và phụ thuộc cho **từng** phiếu con. `[ID]` hoặc `[hàm]` lấy từ danh mục được chỉ rõ, có một khóa thực trên phiếu. Ví dụ `INV/S-016` chỉ dùng mẫu in Sheets tương ứng. `CAL-04/AGGREGATE` chỉ nhận một hàm. Không giao tên chứa ký tự đại diện cho worker. Chủ crate khai triển khóa, khóa đường ghi cụ thể, chọn oracle và commit đầu vào. Hai phiếu nối tiếp được chạm cùng hợp đồng **chỉ bởi chủ của hợp đồng**, qua một PR riêng.
- Mỗi phiếu **implementation** mặc nhiên phụ thuộc `F-01`, spec sạch cho hành vi, `C/<crate>` của chính nó và API bên dùng mà pha liệt kê. Ngoại lệ khởi động: F-01 nhận T0. F-02 và `C/qa` có thể chạy ngay sau F-01. Phiếu tạo spec không phụ thuộc spec do chính nó tạo. C/<crate> chỉ cần F-01, spec A sạch và hợp đồng crate thấp hơn thực sự dùng, không phụ thuộc chính nó. C/qa khởi động bằng brief và mẫu quyền của F-01. Người duyệt C tạo manifest test/điểm đăng ký để các gói con có thể thêm file mà không tranh mod.rs. Trong cột “Sau”, mã họ yêu cầu **các lát cấp dữ liệu cho phiếu đó**. Từ “toàn bộ” ở cổng nghiệm thu yêu cầu mọi lát trong mốc. Phiếu ghi “C” chỉ đòi hợp đồng và các mặc định trên. Mỗi phiếu cung cấp tên hàm test/fixture, argv, hash và trạng thái cho manifest nghiệm thu.
- **Quy tắc chia lát:** với cơ chế lớn (bộ phân trang, engine tính, VBA, giải mã ảnh, OS FFI), mỗi phiếu chỉ giải quyết một loại record/op/thuật toán và một tình huống nghiệp vụ đã ghi. Nếu ước lượng vượt 5 ngày, người điều phối tách trước khi giao thành các ID con theo *(lớp tính năng, ca đầu vào/đầu ra)* trong ma trận của pha, các thư mục con và test con duy nhất, liệt kê phụ thuộc giữa chúng. Ví dụ `WR-03/footnote/split-page` chỉ nhận chú thích dài qua trang. `VB-04/range/find-next` chỉ nhận lượt tìm tiếp. Giữ đủ toàn bộ ca trong phiếu cha. Cha chỉ đóng khi tổng hợp đạt. Hàng ngày phát hiện lát quá lớn thì trả lease chưa làm và chia lại, không hạ ngưỡng hay ghi mock là hoàn thành.
- **Phiếu song ngữ `L10N/<crate>/<ID-con>`** (1 ngày [Đoán], sau C/i18n và spec cùng ID) sở hữu riêng `<crate>/locales/{vi,en}/<ID-con>.ftl`, do dịch giả HST duyệt. Mô tả, phím tắt, tên trợ năng và lỗi có typed args. Kiểm 2 catalog và pseudo. Phiếu implementation giữ chỗ ID qua hợp đồng, nhập cùng catalog hoặc sau catalog. Nguồn dịch dùng glossary HST có quyền. Không cùng sửa tệp catalog tổng.
- **Phiếu kiểm kê `INV/<inventory_id>`** (1–3 ngày [Đoán] cho mỗi một trong [205 ID](inventory-mapping.csv) và mỗi ID của `inventory-addendum-1-0-4.csv` (P-10), sau implementation tương ứng). Với liên kết tệp (I-004..007): triển khai ở `hst-desktop` (PL-13/associations), INV ở `hst-migration` giữ riêng `<target_crate>/tests/cases/inventory/<inventory_id>/**` và một fixture theo ID. Input là mô tả, bài kiểm gốc, quyết định reuse/port/respec/new-core/drop và spec sạch. So hành vi qua API công khai **và** đường UI/CLI khi cần, hai locale, dấu hiệu hư hỏng, liên kết ID tới kết quả lab. Với drop, đòi quyết định của chủ và test chứng minh chuyển giao hoặc thiếu cơ chế đo đã loại. Với row “port/reuse”, đòi phiếu cấp quyền theo hash. Không đưa unit test đọc văn bản patch vào runner. Các app/binary có mã UI riêng để test qua executable. Thiếu chức năng tạo phiếu thực hiện riêng cho chủ module **trước** khi đóng INV. Mỗi thay đổi nghiệp vụ thuộc đúng vùng bên dưới.
- **Gói tính năng theo kiểm kê.** Khi triển khai một hàng chưa có lát tương ứng, sinh FEAT/<ID> (1–5 ngày [Đoán]) trong crate do CSV chỉ định. Input là spec A, dòng kiểm kê và test gốc đã lọc. Chọn một đường src/<module>/features/<ID-viết-thường>/** hoặc một lease con còn trống trong module có sẵn. Cấm sao chép logic đã có. Một reviewer ký hợp đồng, duyệt fixture hành vi và chạy test theo cùng oracle trước khi giao INV/<ID> cho người kiểm độc lập. Nếu một phiếu SL/SH/WR/PL đã cung cấp đủ hành vi thì ghi mã đó làm implementation của INV và bỏ phiếu FEAT trùng.
- **Trước T0** chỉ làm phiếu P-01..P-13 của [pha 00](phase-00-pre-t0-preparation.md): đặc tả, mẫu, thiết kế, phiếu. Không phiếu nào dưới đây được giao trước T0.
- Ví dụ vòng đầu sau T0: điều phối mở F-01, bên A hoàn tất F-03 còn thiếu, 2–3 phiên B làm F-02/F-04/F-05, các phiên B khác nhận hợp đồng lõi đã có đặc tả. Khi API sẵn, các phiên B chạy spike G0 song song (S3 đợi phiên token có người), PL-10/packer, PL-05. Tăng số phiên B chỉ khi hàng đợi soát và CI còn chỗ. Một phiên hay một tác tử không nhận cả phiếu A và phiếu B của cùng module.

## Nhập mã và xét hoàn tất

1. Trunk-based: nhánh ngắn `feat/<crate>-<slice>` từ trunk xanh, một phiếu/một PR, rebase trước hàng đợi. Không giữ nhánh theo ứng dụng qua nhiều tuần. Tác tử không tự push trunk, tự duyệt hoặc ký release. Chỉ hàng đợi nhập mã (do điều phối vận hành) ghi trunk.
2. Bảng lease trên hàng đợi ghi ID, SHA đặc tả, chủ crate, đường ghi cả test/catalog, phiên A/B (họ mô hình, ID transcript), người soát và SHA API. CI bác đường ngoài lease, sửa `Cargo.lock` ở PR worker hoặc trùng vùng với PR đang mở. Integrator đăng ký package/feature/lock và test index tập trung theo thứ tự sau khi đã duyệt yêu cầu. Không sửa cả workspace để dọn định dạng.
3. Thay shape contract phải có consumer duyệt, mẫu tương thích cũ/mới và một PR hợp đồng đi trước. Giữ reader cho profile/alias cũ. Thay đổi phá tương thích cần phiên bản mới và kế hoạch chuyển, chưa nhập implementation cho đến khi consumer cập nhật. Không để hai tác tử cùng thiết kế trait ở hai đầu.
4. Người soát khác họ mô hình và một phiên đại diện bên dùng chạy test hẹp, rồi merge queue tạo commit thử trên trunk hiện thời, chạy contract hai đầu, `cargo deny check`, kiểm đồ thị, quét tương đồng, vi/en, CI theo OS, WASM và iOS/Android. Phép đo giữ kín và máy thật ký kết quả trước khi bật capability stable. Với crypto/VBA/FFI, nguồn quyền và writer lưu tệp: bắt buộc hai người soát thuộc hai họ mô hình và PR đó luôn nằm trong tập duyệt mẫu của chủ dự án. Chỉ chủ dự án bật offer theo pha 08.
5. PR đỏ trả về chủ phiếu cùng fixture tối thiểu **đã lọc**: chỉ fixture tổng hợp hoặc kết quả sai khác do lab/bên A tạo, ký hash và gắn phiếu; không chuyển mẫu thật, mã cũ hay log của vùng cũ vào container B. Thay đổi đã nhập gây hỏng thì revert chính PR hoặc tắt capability bằng manifest, khôi phục bản tham chiếu và chạy lại consumer trước khi tiếp tục. Không cập nhật golden từ output lỗi. Thay đổi golden cần oracle độc lập mới (Office/Adobe thật) và được ghi vào biên bản cổng.

## Nền móng và phòng sạch · 01

| ID và ngày [Đoán] | Quyền ghi | Đầu vào | Bằng chứng hoàn tất | Phụ thuộc |
|---|---|---|---|---|
| F-01 · 2 | Gốc Cargo/toolchain/LICENSE, hồ sơ release | Tag 1.0.4, thiết kế P-08 | Checkout sạch build workspace riêng, license HST và CI nhận MSRV | T0 |
| F-02/{sandbox,readlog,similarity,rights} · 2–4 | `clean-room/<lát>/**` | Giao thức 01 | Kiểm deny qua symlink/git, log allow/deny, fingerprint có ca trùng dương, tài sản thiếu quyền bị chặn, tương ứng từng lát | F-01 |
| F-03/[nghiệp vụ] · 1–3 | `hst-specs/<nghiệp-vụ>/**`, chỉ bên A | Một module/vectơ từ nguồn cho phép | Reviewer ký hành vi, trường hợp âm và nguồn/hash. Cấp trước cho chữ ký, IME, ribbon, spill, Flash Fill, trộn thư và MTEF | F-02/rights |
| F-04/{layers,license,release} · 2–3 | `qa:policy/<lát>`. Deny.toml do F-04/license, profile release ở gốc do integrator | Crate map/allowlist | UI qua đường gián tiếp và giấy phép ngoài danh sách bị chặn. Binary đã strip không lộ path, symbol nội bộ tra được build ID | F-01 |
| F-05/{windows,linux,macos,wasm} · 1–3 | `.github/workflows/<lát>.yml` | Hợp đồng CI | Test thật vi/en đúng target, WASM chỉ chọn lõi, thiếu runner ghi fail | F-04/layers |
| F-06/{pdf,pptx,xlsx,docx,macro} · 2–4 | `qa/corpus/<lát>/**` | Tiếp nhận từng lô mẫu | Manifest schema/hash/đồng ý/tham chiếu/holdout hợp lệ, không có tệp riêng tư trong repo | F-02/rights |
| F-07/{visual,roundtrip,perf} · 2–4 | `qa:probe/<lát>` | Oracle có phiên bản | Ảnh lỗi có vùng diff, mất part/macro bị bắt, hoặc baseline lặp hai đợt đạt 01 | F-06 tương ứng |
| F-08/{windows,macos,x11,wayland} · 2–4 | `qa:ime/<lát>` | S1 + fixture từ khó | Có chuỗi commit/caret tại từng ô, bằng chứng phím thật, đối chứng lỗi gõ được phát hiện | F-03/ime |
| F-09/{golden,locales,ribbon,desktop,inventory} · 1–3 | `qa:runner/<lát>` | Ma trận 01/02 và CSV | CLI nhận đúng bằng chứng, trả lỗi cho ca bị bỏ qua, thiếu locale, ID trùng hoặc thiếu mẫu | F-04, F-06 |
| G0/{S1,S2,S3,S4,S5,S6} · 2–5 | `qa/spikes/<lát>/**` | Sáu spike gốc, lần lượt IME toolkit Rust, renderer, ký token thật, ribbon, gói cài, perf | Mỗi OS/backend/provider có phiếu con, số đo, bằng chứng và mã lỗi như pha 03. Gọi testbed của F-07/08 và API C thay vì phụ thuộc app thành phẩm | F-03, F-06..08 theo spike |
| G0/decision · 1 | `qa/decisions/g0.md` | Bằng chứng S1–S6 và quyền phân phối | Chủ ghi go/no-go và điểm phải đo lại. Chỉ sau go mới nhận PDF-01..14 sản xuất | toàn bộ G0/S1..S6 |

## Hợp đồng và nền tảng · 02

| ID và ngày [Đoán] | Quyền ghi | Đầu vào | Bằng chứng hoàn tất | Phụ thuộc |
|---|---|---|---|---|
| PL-01/{units,geometry,ids,theme} · 1–3 | `model:<lát>` | Đơn vị OOXML, X-038 | Đổi EMU/twip/pt không tràn, ID/revision và màu theme qua khứ hồi | C |
| PL-02/{package,relations,preserve,limits} · 2–4 | `ooxml:<lát>` | OPC + mẫu có extension/media | Reopen đủ part/quan hệ, chặn referent hỏng, giới hạn đầu vào có lỗi định kiểu | PL-01/ids |
| PL-03/{lookup,metrics,embedding} · 2–4 | `fonts:<lát>` | X-039 + font có/thiếu + quyền nhúng | Metric đúng sổ chuẩn, chọn glyph toán/Việt, cấm nhúng khi thiếu quyền | PL-01/units |
| PL-04/{shape,wrap,hit,spell} · 2–4 | `text:<lát>` | NFC/NFD, điểm dấu, X-036 | Glyph/cluster, line breaks, caret hoặc đánh vần khớp oracle, không đổi byte nguồn | PL-03 |
| PL-05/{scene,gpu,cpu,replay} · 2–4 | `render:<lát>` | Scene có text/alpha | Target, clip, z-order đúng. Mất GPU giữa khung hình phát lại cảnh trên CPU | PL-01, PL-04/shape |
| PL-06/{textmap,subset,vector,booklet} · 2–4 | `pdf-export:<lát>` | DisplayList + quyền font + BookletPlan | Trích đúng chữ, ít nhất một font subset, in vector và áp 8/5 trang đúng thứ tự | PL-03, PL-05/scene |
| PL-07/{alias,dispatch,undo,search} · 2–4 | `command:<lát>` | JSON v3 + 1.0.3 | alias không mơ hồ, disabled có lý do, một lần Undo, tìm không dấu ở vi/en | PL-01/ids |
| PL-08/{catalog,format,plural,pseudo} · 2–3 | `i18n:<lát>` | Glossary, extension vi/en, hạn chế license | Vi mặc định, câu đúng biến, en 1/2, định dạng tiền/ngày hai locale, lint tìm literal | C |
| PL-09/{profile,atomic,recovery,history,gpu-state} · 2–4 | `profile:<lát>` | X-009/040/042/043, E-016/017 | Hủy/mất điện/ghi đồng thời không hỏng, snapshot có thời hạn, cờ GPU qua khởi động | C |
| PL-10/{packer,banner,keytips,context,parity} · 2–4 | `ribbon:<lát>` (thuần, không I/O; `banner` chỉ đo bố cục) | v3 JSON, dump, và đặc tả luật v3 do bên A viết từ rule Python HST (B không nhận tệp Python) | Parity theo app, 0 vi phạm có áp dụng ở 9 rộng × 4 DPI, bàn phím đến đủ lệnh | PL-07/alias, PL-08 |
| PL-11/{custom,recent,qat} · 2–4 | `ribbon:<lát>` | 4g + profile mất/hỏng | Merge/reset/import/export, xếp hạng prune 30 ngày, <1 ms, tắt/xóa và QAT độc lập | PL-10/packer, PL-09/profile |
| PL-12/{tabs,backstage,help,templates,welcome,news} · 2–4 | `shell:<lát>` | X/E ở CSV | Đóng từng tài liệu, hủy giữ dirty, mỗi preview chỉ dựng một lần. F1/mẫu hợp lệ, welcome tự động hóa, `news` chỉ hiển thị feed đã kiểm của PL-15/feed | PL-07..11, PL-15/feed |
| PL-13/{print,clipboard,a11y,associations,ipc}/[OS] · 2–4 | `desktop:<lát>/<OS>` | Windows/macOS/Linux và hợp đồng 02 | Một loại thao tác/OS thực, keyboard/a11y, Unicode/HTML, in duplex hoặc handler trước/sau giữ đúng | PL-01, PL-05/scene |
| PL-14/{journal,redact,consent} · 2–3 | `desktop:crash/<lát>` | X-045/E-018 | Crash rồi từ chối không có POST. Xác nhận gửi đúng preview đã lọc, không installId | PL-08, PL-09 |
| PL-15/{manifest,channels,download,resume,policy,feed} · 2–4 | `update:<lát>` | I-012..016, E-020 và signed fixture | Từ chối hash/key/arch/namespace sai, không hạ cấp, hủy hoặc mở lại đúng tài liệu, máy admin khóa được. `feed` tải, kiểm chữ ký và cache banner, không đếm lượt | PL-09 |
| PL-16/{msi,dmg,deb,rpm,appimage} · 2–4 | `desktop/packaging/<OS>/<lát>/**` | Từng gói + fixture định danh cũ | Cài sạch, nâng cấp, gỡ. Giữ profile cũ, bundle/notices và hai catalog có trong gói | PL-08, PL-13/associations, PL-15 |
| PL-17/{assess,launch,ack,conflict} · 2–4 | `handoff:<lát>` | 08 + đích legacy trên máy | Xử lý dirty, đích vắng, Unicode, timeout và mở nhầm chính mình. Hash nguồn nguyên | PL-09/atomic, PL-13/ipc |
| PL-18/{shortcuts,options,focus,device} · 1–4 | `shell:<lát>` | X/I/E theo CSV, GPU và profile | Lệnh hoạt động theo trạng thái tài liệu, chọn locale, tạo tab/cửa sổ và fallback GPU qua hai lần mở | PL-07, PL-09, PL-13 |

## HST PDF · 03

Dùng `pdf_view`, `pdf_signatures`, `booklet`, `pdf_edit`, `pdf_draw`, `pdf_shell` hoặc `explorer_preview` theo tác vụ. Thông số token, máy, định dạng chữ ký và ngưỡng đối chiếu nằm trong [kế hoạch PDF](phase-03-pdf-draw.md).

| ID và ngày [Đoán] | Quyền ghi | Đầu vào | Bằng chứng hoàn tất | Phụ thuộc |
|---|---|---|---|---|
| PDF-01/{xref,revisions,permissions} · 2–4 | `pdf:model/<lát>` | Xref, cập nhật nối và AES | Đọc đúng revision, /P và mã lỗi, bản gốc còn nguyên | F-06/pdf |
| PDF-02/{page,alpha,cache,decoder} · 2–4 | `pdf:render/<lát>` | Trang oracle Adobe | Màu dấu đỏ, watermark 10% trước/sau chữ và hủy cache đạt ảnh chuẩn | PDF-01, PL-05/scene |
| PDF-03/{extract,find,selection} · 2–4 | `pdf:text/<lát>` | ToUnicode, nhiều cột, dấu tổ hợp | Tìm/chép đúng chữ và tọa độ qua đổi zoom | PDF-01, PL-04 |
| PDF-04/{byterange,cms,trust,revision,timestamp} · 2–5 | `pdf:verify/<lát>` | S001/S002 + mẫu dương + Adobe/công cụ VN | Mỗi chữ ký đúng revision/trạng thái, 0 sai mà báo hợp lệ | PDF-01/revisions |
| PDF-05/{pkcs11,cng,csp,keychain,pfx} · 3–5 | `pdf:keystore/<lát>` | Mỗi provider có vector SoftHSM2/OS thật tương ứng | Phân biệt ký/hủy/thiếu khóa, token thật có người chứng kiến, PIN không vào log | PDF-04/cms |
| PDF-06/{append,appearance,cades,tsa,aes} · 2–5 | `pdf:sign/<lát>` | ByteRange, dấu mẫu B hoặc vector B-B/B-T | Giữ tiền tố, Encrypt/DocMDP, kiểm độc lập chữ ký mới/cũ | PDF-04, PDF-05 tương ứng |
| PDF-07/{viewer,sign-dialog,print,legacy} · 2–4 | `pdf-app:<lát>` | F-001..018, D-003 | Xem/tìm/chọn ký, đóng khi in, cuộn, tìm kho chứng thư, chuyển/hủy đúng trong vi/en | PDF-02..06 theo tác vụ, PL-13, PL-17 |
| PDF-08/{thumbnail,preview} · 2–4 | `pdf-app:explorer/<lát>` | F-019 | Explorer thật xem trang, giải phóng handle khi đổi tệp, gỡ không giành handler khác | PDF-02/page, PL-13/associations |
| PDF-09/{source,placement} · 2–3 | `pdf:booklet/<lát>` | F-020 dùng BookletPlan của PL-06 | Mẫu 5/8 trang có blank đúng, giữ text/vector, hai cỡ trang qua export | PL-06/booklet, PDF-01 |
| PDF-10/{pages,password,objects,order} · 2–5 | `pdf:edit/<lát>` | v1.1/D-001..002 | Xoay/gộp/tách/quyền/di chuyển giữ lớp và vùng bất biến, Undo và lưu bản sao | PDF-01..03 |
| PDF-11/{text,annotations,forms,redact,pdfa,ltv} · 2–5 | `pdf:edit/<lát>` | v1.2 | Gõ Việt đúng hoặc chặn sửa trước khi mất glyph. Oracle riêng cho AcroForm, redaction, PDF/A và LTV | PDF-10, PDF-04 cho LTV |
| PDF-12/{shapes,connector,group,layers,reflow,roundtrip} · 2–5 | `pdf:draw/<lát>` | Mẫu cho từng tính chất đồ thị vẽ v2 | Sửa/lưu/mở lại giữ neo, ID, lớp và tọa độ | PDF-10/objects |
| PDF-13/{edit-ribbon,draw-ribbon} · 2–3 | `pdf-app:<lát>` | D-001/004 + registry | Hai thẻ đúng v3, tắt lệnh không hợp lệ, chọn đúng chế độ/đường lui | PDF-10 hoặc PDF-12, PL-10..11 |
| PDF-14/{text-canvas,object-selection,draw-canvas} · 2–4 | `pdf-app:canvas/<lát>` | D-001/002 và mẫu PDF tiếng Việt | preedit/caret/commit, chọn/kéo đối tượng hay neo connector qua canvas thật, Undo rồi lưu/mở lại khớp nội dung và ảnh | PDF-10/objects, PDF-11/text hoặc PDF-12/connector, F-08 |

## HST Slides · 04

| ID và ngày [Đoán] | Quyền ghi | Đầu vào | Bằng chứng hoàn tất | Phụ thuộc |
|---|---|---|---|---|
| SL-01/{slide,shape,master,notes} · 2–4 | `slides:model/<lát>` | EMU, layout/master, theme | ID còn đúng sau đổi thứ tự, xóa/nhân bản | PL-01 |
| SL-02/{read,write,opaque,media,chart} · 2–5 | `slides:pptx/<lát>` | PPTX vàng và OPC | Sửa tiêu đề rồi mở trong PowerPoint, chart còn dữ liệu, part lạ/media giữ hash | PL-02, SL-01 |
| SL-03/{placeholder,text,picture,chart,table} · 2–5 | `slides:layout/<lát>` | Ảnh PowerPoint, font, ảnh crop | Kế thừa master đúng, không mất dấu, biểu đồ v1 xem được | SL-01, PL-03..05 |
| SL-04/{clock,transition,animation,sequence} · 2–4 | `slides:show/<lát>` | P-003/004/007 | So khung hình từng hiệu ứng ở mốc cố định, next/prev đúng thứ tự, giữ XML lạ | SL-02, SL-03 |
| SL-05/{windows,macos,linux} · 2–4 | `slides-app:media/<OS>` | P-008, deck nhúng/liên kết | Play/close/đổi slide không modal, treo, crash hoặc callback tới phiên cũ | SL-04/clock |
| SL-06/{presenter,deck-editor,templates,ribbon} · 2–4 | `slides-app:ui/<lát>` | P rows và mẫu HST | Gõ/undo, sidebar, KeyTips, rút màn hình giữa buổi, ghi chú riêng không lên máy chiếu | SL-01..04, PL-10..13 |
| SL-07/{pdf,print} · 2–3 | `slides:export/<lát>` | Slide nhiều font/chart | PDF tìm được chữ Việt và có vector, số slide/trang đúng | SL-03, PL-06 |
| SL-08/{chart-edit,advanced-motion} · 2–5 | `slides:layout/chart-edit` hoặc `slides:show/advanced-motion` | Theo từng loại chart/đường chuyển động hậu v1 | PowerPoint sửa/phát được, loại chưa đạt tiếp tục chuyển giao | SL-02..04 |

## HST Sheets · 05

| ID và ngày [Đoán] | Quyền ghi | Đầu vào | Bằng chứng hoàn tất | Phụ thuộc |
|---|---|---|---|---|
| CAL-01/{ironcalc,own,verdict} · 2–5 | `calc:engine/<lát>` | Cùng corpus, API tính, manifest/CLDR | So hai spike theo cổng pha 05, ghi chi phí fork. Verdict sau khi hai spike có bằng chứng | F-07, C/calc |
| CAL-02/{parse,refs,coercion,errors} · 2–5 | `calc:formula/<lát>` | Excel oracle + 23 sai khác | Parser, chuỗi TRUE/FALSE, lỗi kiểu và phân cách đúng ở vi/en | CAL-01/verdict |
| CAL-03/{graph,recalc,cycle,volatile} · 2–5 | `calc:engine/<lát>` | Mạng ô, đồng hồ xác định, sửa nguồn | Full/incremental cho cùng kết quả, hủy không commit cache dở | CAL-02 |
| CAL-04/[hàm] · 1–4 | `calc:functions/<tên-hàm-chuẩn>` | Mỗi tên trong [bảng 530 hàm](../261118-1734-excel-function-gap/excel-functions.csv) có phân hạng | Hàm hỗ trợ có vector value/type/error trên Excel thật. Hàm ngoài scope thử nhận diện/bảo toàn/chuyển | CAL-02..03 |
| CAL-05/{anchor,block,hash,at,resize} · 2–4 | `calc:spill/<lát>` | Spec HST 1.0.3 | Chủ spill, vật chắn, A1#, @, thu/phình, undo và Excel tính lại đúng | CAL-03 |
| SH-01/{cell,style,name,table} · 2–4 | `sheets:workbook/<lát>` | Kiểu ô, style/name/table bền | Sửa một ô, undo, structured refs trỏ đúng bảng | PL-01, CAL-02/refs |
| SH-02/{read,write,opaque,addin-alias,macro,spill-xml} · 2–5 | `sheets:xlsx/<lát>` | XLSX/XLSM có shared strings/name/add-in/spill | Excel mở sạch, giữ part lạ và chỉ đổi đúng lời gọi | SH-01, PL-02. VN-02 cho alias, VB-01 cho macro |
| SH-03/{edit,clipboard,format,filter,undo} · 2–4 | `sheets:grid/<lát>` | S/E tương ứng | Giữ loại ô, hoàn tác một lần khi dán, định dạng, xóa hàng trống hoặc lọc | SH-01, PL-07 |
| SH-04/{examples,infer,preview,apply} · 2–4 | `sheets:fill/<lát>` | Hộp đen Ctrl+E/Flash Fill 1.0.3 | Mẫu đúng, mơ hồ, ô công thức, hủy và redo đều khớp | SH-03/edit |
| SH-05/{series,axes,chart-xml} · 2–4 | `sheets:charts/<lát>` | Một loại biểu đồ theo pha 05 | data range và bản in đúng sau sửa nguồn, Excel chỉnh lại được | SH-02, CAL-03 |
| SH-06/{area,scale,breaks,repeat} · 2–4 | `sheets:print/<lát>` | A4, vùng in và bảng lương | Số trang, tiêu đề lặp, số tiền, ngắt đúng Excel với font đã khóa | PL-03..06, SH-01 |
| SH-07/{formula-bar,ribbon,import-export,viet,print} · 2–4 | `sheets-app:ui/<lát>` | S/E, VND/USD, E-012, host Excel | UI vi/en, CSV/IME, chỉ đổi hàm thành giá trị trên bản sao, ca capability VBA | SH-02..06 theo lệnh, VN-01..02. C/vba + API workbook cho macro-host |
| SH-08/{vn-registry,vn-args} · 2–4 | `calc:functions/hst-vietnamese/<lát>` | Spec 4i và E-009 | Đăng ký VND, USD, DOCSO, DOCTIEN, BODAU, TACHHO, TACHTEN trong evaluator, ánh xạ tham số/xử lý lỗi. XLSX có cache sai phải cho giá trị đúng sau recalc headless và mở lại khi VBA tắt | VN-01..02, CAL-02..03, SH-02/addin-alias cho nghiệm thu xuyên app |

## HST Writer · 06

| ID và ngày [Đoán] | Quyền ghi | Đầu vào | Bằng chứng hoàn tất | Phụ thuộc |
|---|---|---|---|---|
| WR-01/{paragraph,run,section,style} · 2–4 | `writer:document/<lát>` | DOCX mẫu | Style kế thừa, section break, ID và thứ tự văn bản qua Undo | PL-01 |
| WR-02/{read,write,styles,relations,preserve} · 2–5 | `writer:docx/<lát>` | OPC + VML/OLE/fields | Sửa đoạn rồi Word mở sạch, quan hệ lạ và macro còn nguyên | WR-01, PL-02 |
| WR-03/{paginate,paragraph,header,footnote,endnote} · 2–5 | `writer:layout/<lát>` | Trang Word có dấu/dòng ký/chú thích | Khớp ngắt dòng/trang, marker, dàn trang kết thúc | WR-01, PL-03..05 |
| WR-04/{measure,autofit,row-break,repeat-head} · 2–5 | `writer:tables/<lát>` | s001 và bảng lồng | Đúng 5 trang và điểm ngắt hàng của s001, bề rộng/đầu bảng qua trang không lệch | WR-03/paginate |
| WR-05/{anchor,wrap,z-order,vml} · 2–5 | `writer:objects/<lát>` | Ảnh neo/VML và chữ bên cạnh | wrap/overlap cùng dòng chuẩn Word, part lạ còn nguyên | WR-02..03 |
| WR-06/{citation,library,style,field-tree} · 2–4 | `writer:fields/<lát>` | E-013/014 + 12 kiểu | Mỗi kiểu/định dạng có oracle, ID trường còn sau DOCX/Undo, thư mục đúng | WR-02 |
| WR-07/{records,rules,switches,empty,output} · 2–5 | `writer:merge/<lát>` | E-015/W-026 | IF lồng, ngày thiếu switch, dấu số, đoạn rỗng và từng đầu ra khớp Word | WR-06/field-tree, WR-03 |
| WR-08/{omml,inline,ole} · 2–4 | `writer:equation/<lát>` | M-006..008 + AST | Đúng baseline, Word sửa OMML mới, OLE lỗi giữ binary/preview | EQ-01..03, WR-02 |
| WR-09/{insert-delete,format,accept,reject} · 2–4 | `writer:revisions/<lát>` | DOCX hai tác giả | Chấp nhận/từ chối đúng text, ID/tác giả/relations, Word sửa tiếp được | WR-01..02 |
| WR-10/{nd30,encoding,merge-ui,records-adapter,ribbon,editor} · 2–4 | `writer-app:ui/<lát>` | E/W, mẫu NĐ30, Excel/CSV/sổ địa chỉ | Thao tác UI đúng một transaction, adapter chuyển records cho Writer, không kéo model Sheets vào Writer | WR-03..09 theo lệnh, VN-01 cho encoding, C/vba + API document cho word-host |

## Công cụ liên ứng dụng · 07

| ID và ngày [Đoán] | Quyền ghi | Đầu vào | Bằng chứng hoàn tất | Phụ thuộc |
|---|---|---|---|---|
| VN-01/{tcvn3,vni,names,strip,docso,doctien} · 1–4 | `viet-tools:<lát>` | E-004/005/008/009/010 + bảng có quyền | Chữ/tiền đúng cả âm, rỗng, dấu tổ hợp, có ca tiếng Anh | F-02/rights |
| VN-02/{vnd,usd,argument-layout} · 2–3 | `viet-tools:money/<lát>` | Vector 4i | Hai họ xla/xll, 15 chữ số, Unicode/đơn vị/hệ số đúng khi macro tắt | VN-01/docso, F-03/4i |
| EQ-01/{ast,omml-read,omml-write} · 2–4 | `equation:<lát>` | M-005/009..011 | Khứ hồi cây phân số, chỉ số và ma trận, cỡ kế thừa đúng | PL-01 |
| EQ-02/{record,template,matrix,accent,symbol} · 2–5 | `equation:mtef/<lát>` | Đặc tả sạch MathType 4–7 do bên A viết từ module HST đã tách (P-04) và chuẩn MTEF; B không nhận mã C++ | Từng họ record thành AST hoặc giữ OLE. Đối chiếu biểu thức | EQ-01/ast |
| EQ-03/{mathfont,baseline,vector,chemistry} · 2–4 | `equation:layout/<lát>` | M-001..005/011 + mẫu thiếu Symbol/Cambria | Glyph đúng, in/PDF còn text, không nhúng font trái quyền | EQ-01, PL-03..06 |
| VB-01/{container,source,streams,signatures} · 2–4 | `ovba:<lát>` (crate `hst-ovba`) | V0/V-002..005, CFB/OVBA/Forms | Không sửa macro giữ byte và chữ ký, từ chối ghi định dạng làm mất project | PL-02 |
| VB-02/{tokens,parser,types,calls,errors,arrays,classes} · 2–5 | `vba:language/<lát>` | MS-VBAL + một cấu trúc mỗi phiếu | AST, Variant/ByRef/On Error, kết quả và thay đổi đối chiếu Excel | VB-01/source |
| VB-03/{policy,broker,cancel,limits} · 2–4 | `vba:runtime/<lát>` | Tệp tải ngoài, worker treo | Không tự chạy, khôi phục giao dịch, broker giới hạn quyền và nút Dừng có tác dụng | VB-01, C/command |
| VB-04/{workbook,worksheet,range,table,events,udf} · 2–5 | `crates/hst-sheets/desktop/src/macro_host/excel/<lát>/**` | Một method/property Excel và corpus | Fixture đầu ra thật, ma trận năng lực, adapter Sheets xác nhận | VB-02..03, SH-01, CAL-03 |
| VB-05/{document,range,selection,find,fields,events} · 2–5 | `crates/hst-writer/desktop/src/macro_host/word/<lát>/**` | Một method/property Word | Chữ/trạng thái/tệp giống Word, thao tác lạ trả Unsupported | Cổng V1, WR-01, WR-06 |
| VB-06/{read,write,control,event,ime} · 2–5 | `vba:forms/<lát>` | MS-OFORMS và form thật | Từng control/stream chạy, mở, sửa, lưu trong Excel và Word, IME không mất dấu | Cổng V2 |
| VB-07/{editor,diagnostics,odf} · 2–4 | `vba:project/<lát>` | V-001/006/007/013 | Codepage/lỗi cú pháp, bảo toàn project, ODF chưa đạt có đường cũ | VB-01..03 |
| AD-01/{xlam,dotm,callbacks,registry} · 2–5 | `addins:packages/<lát>` | Add-in thật | Cài/gỡ, xung đột UDF/callback và policy đúng. .xlam rồi .dotm sau khi VBA qua cả ba tầng | Cổng V3, PL-07 |
| AD-02/{abi,process,marshal,timeout} · 2–5 | `addins:xll/<lát>` | ABI có quyền + XLL UDF Windows | Kết quả đúng, sai arch/treo/crash không ảnh hưởng host, sandbox thử thật | AD-01, VB-03 |
| AD-03/{legacy-oxt,ai-consent,ai-provider} · 1–4 | `addins:optional/<lát>` | X-006/E-023 + quyết định chủ | OXT qua legacy nếu bỏ runtime. Thử riêng từng nhà cung cấp AI, kho khóa OS và hủy không gửi dữ liệu | PL-17, câu hỏi 5/6 |

| OCR-01/{bridge,writer-insert,sheets-insert,limits} · 2–4 | `ocr:<lát>` (crate `hst-ocr`); chèn vào app qua API chủ app | Giao tiếp JSON của lõi OCR 1.0.4, ID OCR trong bảng bổ sung | Ảnh mẫu ra cùng JSON như bản 1.0.4, chèn chữ/công thức/bảng đúng, hủy được, vi/en | PL-09, EQ-01 cho công thức, quyền theo P-03 |

## Cài cạnh, triển khai từng app và ngừng lõi cũ · 08

| ID và ngày [Đoán] | Quyền ghi | Đầu vào | Bằng chứng hoàn tất | Phụ thuộc |
|---|---|---|---|---|
| MG-01/{format,intent,default} · 1–3 | `migration:policy/<lát>` | CapabilityReport đã ký + OS | Định tuyến Pass/ReadOnly/Legacy, không đề nghị mặc định trước khi đạt | PL-17, C của app liên quan |
| MG-02/{import,backup,restore} · 2–3 | `migration:profile_import/<lát>` | Profile cũ/hỏng/alias lạ | Nhập lặp không nhân đôi, backup khôi phục được, profile cũ nguyên | PL-09, PL-11/custom |
| MG-03/{install,upgrade,uninstall,rollback}/[OS] · 2–4 | `migration:rollout/<OS>/<lát>` | Hai bộ cùng cài | Thử thiếu app, người dùng đổi handler, lỗi chuyển giao, gỡ đúng gói và mở lại sau nâng cấp | PL-16, PL-17, MG-01 |
| MG-04/[app]/[OS]/[đợt] · 1–3 | `crates/hst-migration/release/<app>/<OS>/<đợt>/**` | Ma trận và chứng cứ từng đợt nội bộ/beta/stable | Có biên bản cổng, số đạt/tổng từ tác vụ định trước, không hỏng file, người nhận rollback | MG-03, các phiếu app trong đợt, đợt liền trước. Stable cần stable v1 của app tiền nhiệm |
| MG-05/{defaults,archive,sunset} · 2–4 | `migration:retire/<lát>` | Ma trận ID và tác vụ legacy còn lại | Chặn rút nếu còn ca bắt buộc, mở được bản lưu trữ trước khi chủ ký | MG-04 cả bốn app cho sunset |

## Việc phía bộ cũ · 08 (repo HST Office, phát hành trong 1.0.x)

Làm bởi tác tử bảo trì 1.0.x trong vùng cũ. Điều phối khóa đường tệp cụ thể theo OS của từng lát LG trước khi giao để LG-01 và LG-04 không chạm cùng tệp, build qua hàng đợi build hiện hành, kiểm trên HST4/HST5. Không phải phiếu của container B. Nội dung và điều kiện ở [pha 08](phase-08-migration.md#việc-phía-bộ-cũ-trong-các-bản-10x).

| ID và ngày [Đoán] | Vùng ghi trong repo cũ | Phụ thuộc |
|---|---|---|
| LG-01/{windows,macos,linux} · 2–4 | Đăng ký liên kết/preview handler của bộ cũ | PL-13/associations (định danh app Rust) |
| LG-02 · 1–3 | Bộ cập nhật cũ | LG-01 |
| LG-03/{receive,send} · 2–4 | Lối vào mở tệp và lệnh "Mở trong HST PDF" | PL-17 |
| LG-04/[app] · 1–3 | Start Center, menu Mới, liên kết đuôi của module bị thay | Cổng stable của app tương ứng |
| LG-05 · 2–3 | Xuất profile cũ | MG-02 |
| LG-06 · 2–4 | Bản 1.0.x cuối, bộ cài lưu trữ | MG-05 |

**Lệnh tối thiểu cho mỗi phiếu.** Bên giao đính kèm `cargo test --locked -p <package> --test <target> <tên_ca>` theo bảng ca của pha. Reviewer kiểm đầu ra **có ít nhất một ca chạy**, tiếp đó chạy lại toàn target bỏ filter và contract phía consumer. Với package QA, chạy thêm subcommand ghi trong pha 01/02. Bằng chứng phần cứng lưu với ID máy kiểm. C, F, G0, FEAT, INV và MG làm theo DoD tương ứng kể cả khi đầu ra là biên bản thay vì Rust.

**Chốt host và cổng ứng dụng.** V1 cần VB-04 (host Excel trong gói desktop Sheets) chạy trên giao dịch Sheets. V2 cần VB-05 (host Word trong gói desktop Writer) chạy trên mô hình Writer. Sheets/Writer chỉ phụ thuộc `hst-ovba` và trait `MacroHost`, không có vòng crate. V3 cần form mở/sửa/chạy được trên cả hai host. Mỗi phía được làm song song sau PR trait, chỉ bật sau test hai phía. Stable Slides cần stable PDF v1, Sheets cần Slides, Writer cần Sheets. Các bản Sửa/Vẽ giữ thứ tự riêng trong PDF. MG-04 nội bộ/beta cần các lát đúng phạm vi, mỗi stable cần QA và chủ release ký.

**Điều kiện đóng một mốc.** Truy từ biên bản MG-04 đến tag, chủ sở hữu, contract, ca INV và holdout. VBA hoặc Draw về sau có thể đang mở khi giao v1 nếu ma trận ghi đúng phạm vi và đường xử lý đã thử. Mọi ca bắt buộc trong phạm vi v1 phải đạt. Pilot PDF dài 8 tuần. Phiếu MG-04 chỉ tính công chuẩn bị và thu kết quả của từng đợt.
