# Tách catalog giao diện HST Office

Nhánh `refactor/hst-l10n-catalog` đã được đẩy lên origin. Mốc đối chứng là
`582a7e917eb4511226171e909ed3a65fcf3b0930`. Phép so sánh dưới đây phân biệt
kết quả trên mã nguồn với kết quả trên gói cài thực tế.

## Kiểm kê

Đã áp đủ 531 patch gốc với fuzz 0. [Danh sách theo mô-đun](/data/hst-agents/l10n-sol/inventory/summary.json)
thống kê 3.956 vị trí trong các tệp HST tạo hoặc sửa. [Danh sách từng chuỗi](/data/hst-agents/l10n-sol/inventory/owned.jsonl)
ghi vị trí, ngữ cảnh, văn bản tiếng Anh và tiếng Việt, nguồn bản dịch và nguồn hiệu chỉnh.

| Loại | Số lượng |
|---|---:|
| Vị trí .ui có đánh dấu dịch | 1.671 |
| Vị trí .hrc | 1.089 |
| TranslateId trực tiếp trong C++ | 52 |
| Giá trị .ui cố định | 411 |
| Tài nguyên XCU và ULF | 247 |
| Giá trị XML của menu và thanh công cụ | 36 |
| Tài nguyên đóng gói và desktop | 329 |
| Vị trí C++ khác | 121 |

Ba nhóm gettext đầu có 2.586 khóa khác nhau. Kiểm tra độc lập bằng xgettext xác nhận
1.089 thay đổi khóa .hrc và 1.524 thay đổi khóa theo từng tệp .ui. Có [86 khóa PO bổ sung](/data/hst-agents/l10n-sol/inventory/catalog-only.jsonl),
gồm cả khóa đã ngừng sử dụng. C++ tạo văn bản bằng cách ghép chuỗi lúc chạy cần kiểm chứng trên đường sử dụng tương ứng.

Trong [4.281 dòng sửa đè của bản cơ sở](/data/hst-agents/l10n-sol/inventory/overrides.jsonl),
3.889 dòng sửa khóa có trong PO thượng nguồn và vẫn nằm trong JSONL. 392 dòng cho khóa riêng của HST đã chuyển sang PO riêng, gồm cả lý do sửa. So sánh lại đủ 4.281 khóa cho kết quả trùng toàn bộ giá trị.
Có [16 khóa thượng nguồn được sửa bản dịch trực tiếp trong patch](/data/hst-agents/l10n-sol/inventory/patch-overrides.jsonl).

## Thực hiện

[Quyết định kiến trúc](/home/wt-l10n-sol/docs/ADR/ADR-hst-l10n-catalog.md) dùng miền
`hst-<miền cũ>` cho từng mô-đun. Thư mục [l10n/hst](/home/wt-l10n-sol/l10n/hst)
chứa POT và PO. Cây đầu vào riêng phục vụ XCU, ULF và MSI. Tệp .ui khi cài đặt
chỉ đổi thuộc tính miền. AppImage và RPM lấy dữ liệu từ gói Linux. macOS dùng
cơ chế đóng gói tài nguyên của lõi.

Các móc chính trong cây LibreOffice sau khi áp patch gồm `unotools/source/i18n/resmgr.cxx:153`
(tra cứu C++), `wizards/com/sun/star/wizards/common/strings.hrc:16` (trình hướng
dẫn Python), `solenv/gbuild/UIConfig.mk:203` (tệp .ui),
`solenv/gbuild/TargetLocations.mk:499` (PO dịch lúc build),
`solenv/gbuild/AllLangMoTarget.mk:37` (biên dịch MO), `Repository.mk:943` và
`postprocess/Module_postprocess.mk:25` (đăng ký gói). Patch thêm 50 dòng trong
hai tệp HST mới, thêm 78 và bỏ 49 dòng trên các bề mặt upstream, tính cả chú thích.

Các hunk PO cũ trong patch lịch sử không đi vào series thực thi. Build và CI
từ chối hunk mới hoặc hunk dịch lịch sử đã bị sửa. Cách này giữ nguyên các
tệp patch thuộc nhóm ribbon và banner. Kho Git dùng cho commit nằm trong
`/data/hst-agents/l10n-sol/branch.git` do metadata của worktree chỉ cho đọc.

## Kiểm chứng

- 226 PO tiếng Việt trong cây LibreOffice sau chuẩn bị trùng từng byte với
  tarball thượng nguồn đã khóa. So sánh bảng dịch trong cây tạm với bản cơ sở
  cho thấy mọi bản dịch đã có đều giữ nguyên. Có thêm 32 khóa được ghi rõ giá
  trị mà bản cơ sở vốn lấy từ văn bản nguồn.
- Gla11y đạt trên tám mô-đun, với 0 lỗi nghiêm trọng. Kiểm tra bố cục, kích
  thước biểu tượng và tính đầy đủ của lệnh trên bốn ribbon đều đạt.
- Gói Linux đối chứng `q261119-225226-0bfc` có SHA-256
  `fa23d201d04f115c2e711e7de73957f89c2a66936a0bb256685cad7f904ae12d`.
  [Bản dump](/data/hst-agents/l10n-sol/equivalence/base.json) bao gồm 1.275 tệp .ui,
  15.904 thông điệp .hrc và tổng cộng 34.954 dòng tài nguyên. Có
  [78 trường hợp tiếng Việt lấy văn bản nguồn](/data/hst-agents/l10n-sol/equivalence/base-vi-fallbacks.jsonl)
  trên bản đối chứng. Một số nhãn hiển thị thực sự là tiếng Anh ngay từ trước khi tách.
- Khi đối chiếu danh sách cài, thấy 2 trong 34 miền gbuild không nằm trong gói
  đối chứng. Cài cả hai sẽ đổi 27 giá trị. Đã giới hạn miền HST theo 32 miền
  trong scp2, hủy job cũ `q261119-234228-622c` trước khi bắt đầu. Job Linux
  `q261119-235502-0fe4` kiểm tra commit `7e67811aa3cea3bd54ff836d507daf32d607c242`.
  Job Linux đã đạt và xuất DEB, RPM, AppImage. Job Windows `q261120-020920-a994`
  chạy sau khi Linux đạt, tại đúng commit này với ưu tiên 30, và đã xuất MSI thành công trên HST5.
- Trên dữ liệu đã chuẩn bị, đối chiếu 34.090 dòng tiếng Việt và 34.050 dòng
  tiếng Anh dùng các miền đã đóng gói với bản đối chứng cho kết quả 0 chênh
  lệch. Phép kiểm này chưa đọc MO từ gói ứng viên.
- 119 phép kiểm công cụ đọc catalog đạt. Bốn ribbon sau khi tách có cùng lệnh
  và tooltip như trước. Toàn bộ [bộ kiểm thử trên nhánh](/data/hst-agents/l10n-sol/unit-final.log)
  chạy 2.961 phép kiểm, có 18 phép bỏ qua và 3 lỗi. Cả ba lỗi (rpmbuild, ngoại lệ PDF
  khi chạy chung bộ kiểm và quyền đổi chủ tệp tạm) đều tái hiện cùng loại trên
  [bản đối chứng](/data/hst-agents/l10n-sol/unit-base.log). Bộ kiểm JSONL báo cùng 26 lỗi
  nội dung ở cả hai commit.

### Kết quả trên gói Linux

- SHA-256 của DEB ứng viên là `189fd85e61584ae7b50c93f3f83719930ae4c0fc7a92f6ff1f4f828f28e06a91`.
  DEB, RPM và AppImage đều khớp SHA256SUMS của job. Gói DEB có 32 MO thượng
  nguồn tiếng Việt, 32 MO riêng tiếng Việt và 32 MO riêng tiếng Anh. Cả
  [32 MO thượng nguồn](/data/hst-agents/l10n-sol/equivalence/candidate-upstream-mos.json)
  trùng từng byte với kết quả biên dịch từ PO nguyên bản.
  [Đối chiếu giữa DEB, RPM và AppImage](/data/hst-agents/l10n-sol/equivalence/linux-format-resources.json)
  cho kết quả trùng toàn bộ 1.372 tệp tài nguyên (1.275 .ui, 96 .mo và một .hrc).
- [Đối chiếu hai gói](/data/hst-agents/l10n-sol/equivalence/comparison-7e67811a/summary.json)
  cho kết quả **0 chênh lệch** trên 34.954 dòng ở mỗi ngôn ngữ (69.908 phép
  so sánh). Không thêm hoặc mất tệp tài nguyên, MO thượng nguồn hay cờ đánh dấu dịch.
- [Cả 2.816 dòng .ui và .hrc khớp kiểm kê HST](/data/hst-agents/l10n-sol/equivalence/candidate-7e67811a-locale-counts.json)
  đều có bản dịch tiếng Việt trong catalog. Số dòng tiếng Việt lấy chuỗi nguồn
  giảm từ 78 xuống 49, có 29 dòng được xử lý và 0 dòng mới. Trong 49 dòng
  còn lại có 12 dòng .ui và 37 dòng .hrc, đều đã tồn tại trên bản cơ sở.
  Ví dụ, hộp thoại truy vấn vẫn hiển thị “Do not show again”. Phép kiểm
  nghiêm ngặt trả mã 1. [Danh sách từng dòng](/data/hst-agents/l10n-sol/equivalence/comparison-7e67811a/vi-fallbacks.json)
- Chạy Writer từ hai gói với hồ sơ riêng trên Xvfb, so từng byte tiêu đề cửa sổ,
  nhãn của 10 lệnh HST và tiêu đề hộp thoại viền. Cả hai ngôn ngữ đều khớp.
  Tiêu đề hộp thoại đọc trực tiếp từ X11 là “Viền và Tô bóng” và “Borders and Shading”.
  [Kết quả chạy Writer](/data/hst-agents/l10n-sol/runtime-smoke)

### Kết quả trên gói Windows

[Kiểm tra MSI](/data/hst-agents/l10n-sol/equivalence/windows-msi.json) xác nhận SHA-256
`baa16ca72d52e6f8fbae0aebdbe4b3b525e79414463712acde44033235acfd93` khớp
SHA256SUMS. Cả 96 MO trong MSI trùng từng byte với gói Linux. Đã đọc thuộc tính
miền của 1.276 tệp .ui trong MSI. Mọi tệp có thuộc tính dịch thuộc 32 miền
đã chuyển đều yêu cầu miền HST tương ứng. Kiểm tra giao diện trực tiếp thực hiện trên Linux.

Status: BLOCKED
Summary: Linux và Windows đều đạt. Có 0 chênh lệch văn bản tiếng Việt và tiếng Anh trên hai gói Linux đối chứng. Mọi dòng .ui và .hrc thuộc kiểm kê HST đã cài đều tìm được bản dịch tiếng Việt.
Concerns: Điều kiện toàn giao diện có 0 trường hợp lấy chuỗi nguồn vẫn chưa đạt. Còn 49 dòng kế thừa, không phát sinh dòng mới. Cần chủ dự án chấp nhận các dòng đã ghi nhận hoặc cho phép sửa những nhãn tiếng Anh có sẵn, vì dịch chúng sẽ thay đổi văn bản đối chứng.
