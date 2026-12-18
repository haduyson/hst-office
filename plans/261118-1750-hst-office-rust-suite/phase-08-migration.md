# 08 · Hai bộ cùng tồn tại, thay từng ứng dụng và bỏ LibreOffice

## Bối cảnh và kết quả

Quyết định 22/11/2026: chuyển hẳn sang Rust, mục tiêu cuối là không còn phụ thuộc LibreOffice. HST Office nền LibreOffice vẫn phát hành, nhận bản vá lỗi và bảo mật, và mở tệp trong suốt quá trình chuyển. Mỗi app Rust đạt cổng thì thay phần tương ứng: PDF v1 thay trình xem PDF, Slides thay Impress, PDF v2 thay Draw, Sheets thay Calc, Writer thay Writer. Khi Writer Rust đạt cổng thì bỏ hẳn LibreOffice theo mục cuối. Người dùng có thể thử HST PDF trước và tiếp tục soạn DOCX, XLSX, PPTX bằng suite cũ. OS đặt handler theo định dạng. Bên trong handler, quyết định theo thao tác cần làm. Ma trận nghiệm thu tách **ứng dụng × định dạng × thao tác × hệ điều hành**. .xlsx không kéo theo .xlsm. Mở PDF không đồng nghĩa cho sửa mọi PDF.

## Quyền sở hữu và hợp đồng

Sở hữu duy nhất `crates/hst-migration/**`, gồm `src/{policy,rollout,profile_import,retire}`, `tests/**`, `release/**` (ma trận khả năng, hướng dẫn triển khai, biên bản phục hồi và kết quả thí điểm). Người tích hợp pha 08 giữ manifest crate. Không sửa MSI, shell, command ID hay mã app Rust. Yêu cầu thay đổi giao bên sở hữu. Thay đổi phía repo cũ chỉ đi qua danh sách LG-* dưới đây và phát hành trong các bản 1.0.x. [Ranh giới adapter](phase-02-platform.md)

- **Nhận** từ từng app một `CapabilityReport` có phiên bản, phạm vi hỗ trợ, mã lý do, tập fixture/gate đã ký và quyết định hỗ trợ đọc/sửa/lưu/in/chạy macro. Nhận `HandoffResult` từ `hst-handoff` và khả năng đăng ký/khôi phục từ `hst-desktop`.
- **Cấp** `RouteDecision(app, format, intent, OS, installed, policy)` và chính sách phân phối có phiên bản cho shell/installer qua dữ liệu ký. Thành phần này kiểm tra gate và sở thích trước khi đề nghị đổi. Thiếu dữ liệu, sai chữ ký hoặc gate hết hiệu lực thì giữ tuyến đã biết an toàn. Không gọi shell mở tệp qua association mặc định để chuyển giao vì có thể mở lại chính mình.
- **Dữ liệu di trú** gồm phiên bản catalog, cài đặt hợp lệ, ID lệnh, tùy chọn ngôn ngữ và bản sao tùy chỉnh do người dùng chọn nhập. Ghi vào hồ sơ Rust riêng, giữ backup trước nhập và biên bản theo mục. Không nhập khóa máy, bí mật, macro tự tin cậy, lịch sử dùng hay sửa hồ sơ cũ. Hai bản có thể nâng cấp độc lập.

## Trình tự triển khai

1. Pha 02 cấp định danh và tuyến cho từng đích: Windows UpgradeCode/ProductCode theo dòng sản phẩm, ProgID/CLSID riêng, RegisteredApplications/Open With. MacOS bundle ID và document roles riêng. Linux có tên package/app-id và desktop entry riêng, đăng ký với MIME chuẩn của định dạng (ví dụ application/pdf). Cài cạnh cả HST cũ lẫn LibreOffice distro, shortcut ghi đúng app. I-004..007 đặt mặc định theo API/hộp thoại OS, tôn trọng lựa chọn “Để sau”, “Đừng hỏi lại”, policy admin và chạy headless. Bản beta không giành association. [Các tình huống cài hiện tại](../../docs/BUILD_MATRIX.md)
2. Cấp gói tải opt-in riêng trong kênh chính thức/beta cho mỗi app đủ điều kiện thí điểm. Ngoại tuyến dùng bộ cài ký do quản trị viên triển khai. Launcher hiển thị app đã cài, phân biệt bản mới và HST Office cũ bằng vi/en. Route theo header thực + năng lực, không tin đuôi tệp đơn độc. Tệp chưa hỗ trợ (DOC/XLS/PPT, ODF phức tạp, VBA, add-in hoặc lệnh chưa đạt) được chuyển nếu app cũ đã từng vượt phép thử đúng thao tác ấy. Nếu đích chỉ đọc/bảo toàn được, đề nghị xem bản gốc và ghi rõ chức năng chưa có, ví dụ XLL không chạy trong HST cũ. Không tính lượt này là tương thích. Toolbars cho biết lý do và lựa chọn mở lại.
3. Mô phỏng một lần chuyển thực. Khi tệp sạch, xác minh đường dẫn đích từ registry/bundle/desktop ID tin cậy và phiên bản. Chạy executable cụ thể với mảng đối số, không dựng shell string. Cho tệp trên hệ thống tệp OS, gồm ổ mount hoặc UNC đã được người dùng cho phép và phù hợp policy. Cấm URL mạng tự mở. đường dẫn Unicode/dấu cách phải nguyên vẹn. Mã yêu cầu một lần + đích cố định + giới hạn 1 hop để chống vòng, timeout thành lỗi có thể thử lại. Đích cũ không hiểu protocol thì launcher dùng lệnh mở trực tiếp được kiểm trên 1.0.3 và xác minh cửa sổ/tệp qua OS hoặc yêu cầu người dùng xác nhận đã mở. Không suy ra mở thành công từ mỗi exit code của launcher.
4. Khi tệp có thay đổi: cho “Lưu bản sao và mở”, “Bỏ thay đổi và mở bản gốc”, “Hủy”. Chỉ đề nghị lưu khi xuất an toàn. Bản sao khác đường dẫn, flush/sync, đóng handle, mở lại và kiểm phần phải giữ trước khi chuyển. Với signed PDF/OOXML có macro, nguyên bản còn nguyên hash. Bản sao phải giữ nhãn tin cậy nguồn (MOTW/quarantine theo OS). Với tệp có macro mà không bảo toàn được nhãn, chỉ mở ở đích đã kiểm chế độ macro bất hoạt. Thiếu bằng chứng thì dừng chuyển. Sau khi nhả quyền ghi ở app nguồn, vô hiệu hoá ghi ở đó. Chỉ bên nhận mới được sửa. Nếu mở thất bại, trở về buffer nguồn và chỉ giành lại khóa nếu không có người ghi mới. Hai app không cùng tuân một khóa thì mở **bản sao riêng** hoặc đóng tài liệu nguồn trước. Kiểm fingerprint lại trước mọi lần ghi đè. Legacy chưa cài/mất đường dẫn thì hướng dẫn cài từ nguồn HST hoặc lưu an toàn, không âm thầm đổi format.
5. Theo từng OS, đi qua nội bộ → beta các đơn vị đồng ý → stable cài cạnh → đề nghị làm mặc định. Chủ phát hành lưu tag, kết quả golden/holdout, ma trận máy thật, biên bản người dùng tự báo, ca không hỗ trợ và kết quả diễn tập quay lui. Có thể chạy thử 3–5 đơn vị trong 8 tuần theo kế hoạch PDF. Với app khác áp dụng làm tiêu chí thí điểm đề xuất [Đoán]. Đo **tác vụ theo kịch bản có người chứng kiến**, số pass trên tổng số giao trước, phân loại sai/đã chuyển. Hoàn toàn không lấy event/đếm file từ máy người dùng. Khi đạt thì chủ xác nhận bằng văn bản và người dùng/IT mới chọn đổi mặc định. Trình cài không ép `UserChoice` Windows.
6. Khi rút mặc định, phục hồi lựa chọn trước nếu app hiện vẫn là handler của HST mới và OS cho phép. Nếu người dùng đã đổi, giữ lựa chọn mới của họ. Gỡ đúng thành phần thuộc gói và giữ profile/tài liệu đại diện. Kiểm cả thứ tự gỡ cũ trước, mới trước và nâng cấp từ các beta. Tạm ngưng phát offer của app lỗi, phát bản khôi phục đã ký cho app đó. App khác giữ tuyến đã nghiệm thu.

## Việc phía bộ cũ trong các bản 1.0.x

Thay quy tắc cũ "không sửa repo cũ": các thay đổi nhỏ, liệt kê rõ dưới đây được làm trong repo HST Office và phát hành trong các bản 1.0.x sau T0, theo quy trình phát hành hiện hành (hàng đợi build, kiểm trên HST4/HST5). Người làm là tác tử bảo trì 1.0.x (vùng cũ). Họ không làm bên B của bộ Rust.

| ID | Thay đổi ở bộ cũ | Điều kiện xong | Phát hành |
|---|---|---|---|
| LG-01 | Nhận biết app Rust đã cài (theo định danh pha 02) và nhường liên kết `.pdf` cùng preview/thumbnail handler Explorer khi người dùng chọn HST PDF mới. Trên Windows mỗi đuôi chỉ có một preview handler | Cài 1.0.x có sẵn handler, cài HST PDF, chọn mặc định: Explorer dùng handler mới. Gỡ một bên không hỏng bên kia | Trước beta PDF v1 |
| LG-02 | Bộ cập nhật cũ không giành lại liên kết sau mỗi lần cập nhật. Tôn trọng lựa chọn của người dùng và policy admin | Cập nhật 1.0.x hai lần liên tiếp, liên kết vẫn thuộc app đã chọn | Cùng LG-01 |
| LG-03 | Giao thức chuyển giao ngược: bộ cũ nhận yêu cầu mở từ app Rust (mã một lần, giới hạn 1 hop) và lệnh "Mở trong HST PDF" của bộ cũ gọi app Rust khi đã cài | Ca thử chuyển hai chiều của pha 08 đạt trên ba OS | Trước beta PDF v1 |
| LG-04 | Mỗi lần một app Rust thay phần tương ứng: ẩn hoặc chuyển hướng lối vào của module cũ (Start Center, menu Mới, liên kết đuôi), giữ đường mở thủ công | Ma trận định dạng × OS theo từng app, có biên bản | Mỗi cổng app |
| LG-05 | Xuất cài đặt, tùy chỉnh ribbon, danh sách gần đây sang định dạng mà `hst-migration` nhập được | Nhập lặp không nhân đôi, profile cũ nguyên | Trước stable PDF v1 |
| LG-06 | Bản 1.0.x cuối cùng: thông báo kết thúc, bộ cài ngoại tuyến có chữ ký được lưu trữ, đường gỡ sạch | Theo mục bỏ LibreOffice | Khi bỏ LibreOffice |

**Bảo trì bộ cũ trong lúc chuyển:** vá lỗi và bảo mật, nâng lõi LibreOffice khi có lỗ hổng, giữ 25–35% năng lực tác tử và máy lab [Đoán]. Tính năng mới của 1.0.x viết thành module HST riêng với móc mỏng, kèm đặc tả cho bộ Rust. Không thêm tính năng lớn chỉ có ở bộ cũ nếu app Rust tương ứng đã đạt cổng.

## Kiểm thử và lệnh xác nhận

```sh
cargo test --locked -p hst-migration --test routes
cargo test --locked -p hst-migration --test coexistence
cargo test --locked -p hst-migration --test retirement
cargo run -p hst-qa -- desktop
```

Mỗi test ghi `{build,os,format,intent,source_sha,copy_sha,handler_before,handler_after,result}` trong lab. Máy thật thử không cài legacy, hủy, ổ chỉ đọc/đầy, mất kết nối ổ dùng chung, đang có writer khác, app chết giữa giao, khóa policy, OS từ chối đổi, đường dẫn dấu tiếng Việt, macro/ODG, bản sao tải từ Internet có nhãn trust và tệp trùng tên. Thử ngắt nguồn khi lưu, nâng cấp profile lỗi rồi hạ cấp, gỡ một bên không hỏng About/Open With/preview của bên kia. Cổng nội dung yêu cầu 0 tệp gốc bị giảm kích thước sai, mất phần đục/macro, sửa sau khi bỏ chọn hoặc tự chạy macro khi chỉ mở xem.

## Bỏ hẳn LibreOffice

**Cổng Writer v1 chính là cổng bỏ LibreOffice** (quyết định 22/11/2026: Writer đạt cổng thì bỏ hẳn). Vì vậy các điều kiện dưới đây nằm **trong** cổng Writer v1, không phải một mốc sau đó. Khi ký cổng, PDF, Slides, Sheets đã thay phần tương ứng từ trước. Điều kiện:
- cả bốn app đã phát hành stable, diễn tập hạ cấp và cài lại thành công;
- hoàn thành ≥ 98% tác vụ bắt buộc qua hai chu kỳ ổn định liên tiếp trên các OS tuyên bố hỗ trợ (ngưỡng đề xuất [Đoán]), không có sự cố mất dữ liệu, chữ ký hợp lệ giả hay hồi quy tiền/điểm;
- duyệt từng dòng trong 205 mục và bảng bổ sung 1.0.4. Mỗi dòng có đường xử lý đã thử trong bộ Rust, hoặc được chủ dự án ghi bỏ;
- định dạng còn định tuyến về bộ cũ (DOC/XLS/PPT nhị phân, ODF phức tạp, ODG, OXT, VBA Word, UserForm, add-in) có một trong ba: đọc/chuyển đổi được trong bộ Rust, bảo toàn khi lưu kèm thông báo rõ, hoặc được chủ dự án chấp nhận bỏ (câu hỏi 5);
- chạy bộ tác vụ bắt buộc trên máy **không cài LibreOffice**, gồm tệp `.odb`, tài liệu mở từ SharePoint/ổ mạng, tệp cần chạy macro; mỗi tác vụ đạt hoặc được chủ dự án ký bỏ đích danh. Ngưỡng tổng 98% không thay cho việc kiểm từng tác vụ bắt buộc, và bảo toàn byte macro không được tính là hoàn thành tác vụ cần chạy macro;
- đã diễn tập phục hồi (cài lại bản 1.0.x lưu trữ, mở lại tài liệu);
- có biên bản của các đơn vị thí điểm và quản trị viên đơn vị đang dùng.

**Sau khi bỏ:** phát hành LG-06, lưu bộ cài và manifest cũ có chữ ký, công bố phạm vi đã bỏ, cách lấy lại tài liệu và mốc hết hỗ trợ. Không suy diễn từ số lượt dùng vì không có telemetry. Nếu còn tác vụ bắt buộc chỉ bộ cũ làm được và chủ dự án không chấp nhận bỏ, **cổng Writer v1 chưa ký**: Writer Rust ở beta, bộ cũ tiếp tục phát hành tới khi có đường thay. Không có trạng thái "Writer đạt cổng nhưng vẫn kèm LibreOffice".

- Rủi ro nặng nhất là hỏng tài liệu đang làm, giành mặc định và không quay lui được sau cập nhật. Người phụ trách QA có quyền chặn mốc. Chủ phát hành thu hồi offer, mở lại tuyến legacy, phục hồi bản sao đã kiểm và ghi kết quả theo từng định dạng.
