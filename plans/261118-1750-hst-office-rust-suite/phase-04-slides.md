# Pha 04 · HST Slides

## Bối cảnh và kết quả

HST Slides là ứng dụng thứ hai được phát hành. Đầu ra là trình tạo, sửa và chiếu PPTX, kèm bản PDF có lớp chữ tiếng Việt. CHITUP giữ đủ số slide, part và media ở bộ mẫu nhưng PDF trình chiếu chỉ gồm ảnh JPEG. Vì vậy kiểm kê part, so hình và trích chữ là ba phép thử riêng. Bộ mẫu phải có bản tham chiếu do PowerPoint xuất. [Phép đo CHITUP, mục 4.2–4.3](../261118-1615-office-core-replacement-research/report-chitup-analysis.md) · [Cấu trúc PresentationML](https://learn.microsoft.com/en-us/office/open-xml/presentation/structure-of-a-presentationml-document)

## Yêu cầu và nấc hỗ trợ

| Nấc | Hành vi được phép bật |
|---|---|
| Đọc và xuất | Nhập thứ tự slide, master, layout, theme, placeholder, nhóm hình, nền, nét, ảnh cắt, bảng, chữ và ghi chú. Vẽ biểu đồ cột, đường, tròn từ chuỗi và cache, cho xem ở chế độ chỉ đọc. Giữ quan hệ tới sổ dữ liệu và biểu đồ gốc. Xuất khung hình tĩnh sang PDF với chữ chọn được. |
| Sửa và chiếu v1 | Tạo từ 5 mẫu HST, thêm/nhân bản/xóa/đổi thứ tự slide, đổi layout, sửa chữ, hình, ảnh, bảng và ghi chú. Sửa thuộc tính ở master và kiểm cả slide dùng giá trị kế thừa lẫn slide đã ghi đè. Trình chiếu toàn màn hình, màn hình người trình bày, ảnh/video/âm thanh nhúng, chế độ lặp và bản lưu PPTX mở lại được trong PowerPoint. |
| Hiệu ứng v1 | Cắt, mờ dần, đẩy và quét theo hướng. Với đối tượng, triển khai xuất hiện/mờ dần, nhấn mạnh và thoát, thứ tự bấm, cùng/sau hiệu ứng trước, độ trễ, thời lượng và xem trước. Giữ XML của hiệu ứng PowerPoint mới mà HST chỉ phát bằng mờ dần theo P-007. |
| Mở rộng sau v1 | Tăng dần loại biểu đồ có thể sửa và chuỗi hoạt hình phức tạp (đường chuyển động, trigger). Mỗi loại cần cặp PPTX nguồn/kết quả, ảnh theo mốc thời gian và kiểm trong PowerPoint. Khi chưa bảo toàn được đối tượng hoặc người dùng cần phát hiệu ứng gốc, đưa tệp sang bản HST hiện hành. |

Tại v1, công bố khả năng **xem / sửa / phát / lưu lại** riêng cho từng lớp đối tượng. Một biểu đồ chỉ đọc vẫn phải giữ được dữ liệu và mở trình sửa biểu đồ của PowerPoint sau khi người dùng sửa tiêu đề ở slide khác. Phát hiệu ứng thay thế phải có mô tả trong kết quả kiểm tra tệp. [P-001…P-009](../261118-1615-office-core-replacement-research/feature-inventory.md) · [Danh mục mẫu HST](../../docs/TEMPLATES.md)

## Phạm vi sở hữu và giao diện

- Sở hữu duy nhất `crates/hst-slides/**`. Người tích hợp sở hữu manifest, `src/lib.rs` và hợp đồng công khai. Lõi thuần ở `src/{model,pptx,layout,show,export}/`. Gói `hst-slides-app` ở `desktop/` sở hữu `desktop/src/main.rs`, `desktop/src/{media,ui}/`, bộ phát theo OS và giao diện người trình bày. Mỗi gói giữ bài kiểm cùng tên module dưới `tests/` và bộ mẫu riêng. Các gói công việc ghi đường dẫn cụ thể trong [danh mục](work-packages.md).
- Nhận ID và đơn vị từ `hst-model`, đồ thị part/relationship từ `hst-ooxml`, dòng chữ và font thay thế từ `hst-text`/`hst-fonts`, danh sách lệnh vẽ từ `hst-render`, đích in hệ điều hành do adapter desktop cấp qua `hst-desktop` và đích PDF từ `hst-pdf-export`. Bộ hiển thị, trình chiếu, in và PDF nhận cùng một bố cục đã giải tọa độ.
- Adapter ứng dụng gắn ID từ `hst-command`, ribbon từ `hst-ribbon`, chuỗi từ `hst-i18n`, tùy chọn từ `hst-profile`, phiên tài liệu từ `hst-shell` và chuyển giao từ `hst-handoff`. Phần công thức dùng hợp đồng `hst-equation` ở [pha 07](phase-07-cross-app.md) khi đã nghiệm thu. Bàn giao cho shell trình điều khiển phiên Slides, trạng thái lệnh theo lựa chọn, danh sách khả năng còn thiếu và yêu cầu chuyển giao.
- Chỉ nhận đặc tả đã ký duyệt ở pha 01, dữ liệu được cấp quyền và kết quả hộp đen. Tác tử viết Rust không đọc cây LibreOffice hoặc thân bản vá. Lịch nghiệm thu theo [chỉ mục](plan.md).

## Trình tự thực hiện

1. Chốt ID slide/shape ổn định qua sắp xếp, tọa độ EMU và phép biến đổi nhóm. Dựng một bộ mẫu có hai layout trên cùng master, theme có font/màu, slide ẩn, note, shape cùng vị trí khác z-order, ảnh dùng chung và quan hệ ngoài. Ghi lại bản PowerPoint, bộ font, DPI, kích thước trang.
2. Đọc và ghi theo đồ thị quan hệ OPC. Chỉ sửa các part liên quan, giữ thứ tự trình chiếu độc lập với tên part. Nhân bản slide phải cấp ID và liên kết đúng cho note/ảnh mới. Khi gặp extension chưa biết tham chiếu đối tượng sắp bị xóa hoặc đổi ID, chặn lưu thay đổi đó và chuyển giao. [ECMA-376, phần 1–3](https://ecma-international.org/publications-and-standards/standards/ecma-376/)
3. Dàn chữ theo placeholder, theme và thuộc tính cục bộ. Kiểm ngắt dòng, dấu dựng sẵn/tổ hợp, dòng nhiều font, canh trong hộp, đoạn có bullet và ảnh crop/rotate. Thử đổi master rồi đổi riêng một slide, lưu, mở lại. Dựng slide mới từ các nguồn mẫu đã duyệt quyền, giữ tỉ lệ 16:9, thumbnail và ghi nhận tác giả.
4. Chuẩn hóa đồng hồ trình chiếu để kiểm hiệu ứng bằng mốc thời gian xác định. Điều hướng tới/lùi, bỏ qua slide ẩn, thoát rồi vào lại. Màn hình người trình bày có ghi chú, slide kế và thời gian. Thử rút màn hình ngoài giữa buổi, quay về chế độ một màn hình và xác nhận ghi chú riêng không lên máy chiếu.
5. Mỗi phiên chiếu sở hữu bộ phát của nó. Khi đóng hoặc đổi slide, hủy lịch phát và đăng ký sự kiện, chờ giải phóng tài nguyên của phiên rồi đóng cửa sổ. Sự kiện tới muộn có ID phiên cũ phải bị bỏ qua. Lỗi codec/thiếu tệp cho phép tiếp tục chiếu với cảnh báo không chặn. Phải chạy trên Windows thật, có âm thanh. Báo cáo 1.0.2 ghi nhận các vụ sập MFPlay khi chiếu, nhóm kiểm thử chưa tái hiện được chính xác lỗi của người dùng. [Báo lỗi và bài thử media, mục 2](../261117-2258-hst-office-1-0-3/reports/user-reports-triage-fix.md)
6. Gắn các lệnh theo ribbon v3 và trạng thái đối tượng, kiểm KeyTips, tùy chỉnh, tab Sử dụng gần đây và banner 360–960 px. Hai danh mục dịch bao phủ toàn bộ chuỗi, kể cả lỗi media. Dùng đầu ra glyph/Unicode khi xuất PDF, giữ font subset nếu quyền nhúng cho phép và ánh xạ Unicode đúng khi thay font.

## Đối chiếu kiểm kê

| ID | Kịch bản kiểm khi tạo ứng dụng |
|---|---|
| P-001, P-002 | Kiểm hộp định dạng nền, cài đặt chiếu, thẻ chuyển tiếp/hoạt hình, kích thước/hướng trong Thuộc tính slide. Mở thanh bên ở hai slide có định dạng khác nhau, đổi lựa chọn rồi mở lại. Kiểm giá trị hiển thị đổi theo slide. |
| P-003, P-004 | Lật trang gallery có thumbnail. Áp dụng chuyển tiếp cho nhiều slide hoặc thay hoạt hình của đối tượng đang chọn, mỗi thao tác hoàn tác đúng một lần. Chiều cao ribbon giữ chuẩn v3. |
| P-005, P-009 | Kiểm nút Áp dụng cho tất cả, Xem trước, thời gian và thứ tự thẻ theo dữ liệu v3. Gallery chủ đề đổi 6/4/3 cột tại các bề rộng quy định trên Windows, macOS và Linux. |
| P-006 | Sao/dán định dạng bằng Ctrl+Shift+C/V giữ nguyên nội dung đích và có thể hoàn tác. |
| P-007 | Mở, sửa một slide khác, lưu PPTX. PowerPoint vẫn nhận chuyển tiếp gốc và thuộc tính lặp video. Kiểm riêng hình mờ dần khi HST phát thay. |
| P-008 | Mở đồng thời hai bài, đóng một bài khi đang phát rồi tiếp tục bài kia. Lặp với video có/không có tiếng, tự chuyển trang, codec lỗi, chuyển nhanh và thoát ứng dụng. Ghi crash/hang, số bộ phát còn sống và khóa tệp. |

## Kiểm thử và lệnh nghiệm thu

Các lệnh sau là mục tiêu cần xây trong workspace `hst-core` sau T0. Chạy nhóm hẹp trước, sau đó toàn crate.

```sh
cargo test -p hst-slides --test pptx --test export
cargo test -p hst-slides --test show
cargo test -p hst-slides-app --test media --test ui
cargo test -p hst-slides -p hst-slides-app --all-targets
```

- Với mỗi PPTX v1, mở → sửa → lưu sang tệp mới → mở bằng PowerPoint → sửa tiếp → đọc lại. Yêu cầu không có cảnh báo sửa tệp, không đứt quan hệ hoặc mất nội dung. So ảnh, thứ tự lớp, bounds của hộp chữ, font thay thế và thời gian chuyển tiếp với manifest mẫu đã chốt tại pha 01.
- Trích PDF bằng công cụ độc lập, so văn bản NFC theo trang và thứ tự đọc, tìm/copy cụm nhiều dấu, kiểm trang chứa ảnh vẫn có chữ và ảnh crop đúng. So số trang, hình và font với bản in. Trên bộ gõ thật, thử gõ/sửa/hoàn tác tiếng Việt trong placeholder và ghi chú bằng cả hai ngôn ngữ UI.
- Chạy màn hình đơn/kép thật, GPU/CPU, trình đọc màn hình trên danh sách slide/ghi chú, vi/en và ba hệ điều hành. Đo mở, chuyển slide và RSS trước/sau vòng mở–chiếu–đóng theo chuẩn pha 01, lưu bằng chứng cục bộ.

## Điều kiện phát hành, rủi ro và quay lui

**Cho phát hành** sau cổng PDF khi mọi mẫu bắt buộc và P-001…P-009 đạt trên phạm vi đã công bố, PowerPoint mở lại không sửa chữa, PDF tìm được chữ Việt chính xác, bài media kết thúc không sập/treo/khóa tệp và mọi trường hợp ngoài phạm vi có đường chuyển giao đã thử. Kết quả thiếu máy PowerPoint, máy Windows có media hay IME thật được ghi là chưa đạt.

**Giữ bản hiện hành** cho PPT/PPTM, deck có tính năng chưa thể phát hoặc lưu an toàn, hoặc toàn bộ lớp PPTX khi có mất dữ liệu/đổi bố cục vượt ngưỡng. Trước khi đổi ứng dụng, giữ tệp gốc và đề nghị lưu một bản riêng cho các sửa đổi hỗ trợ. Pha 08 khôi phục định tuyến mở tệp, kiểm mở lại cả bản gốc và bản vừa lưu trên HST hiện hành. [Quy trình cùng tồn tại](phase-08-migration.md)
