# Nhiễm miền dịch `hst-*` trong tệp .ui của slot build

Ngày 20/11/2026. Người điều tra: slot-ui-domain-103 (debugger).

## Kết luận

Chuỗi `domain="hst-…"` không nằm trong commit nào của nhánh giao diện. Nó là bản sao .ui cũ còn lại trong
`instdir` của hai slot, do job thử nghiệm tách catalog HST (`refactor/hst-l10n-catalog`, commit `7e67811a`) để lại.

1. Patch `hst-resource-domains.patch` của commit `7e67811a` sửa `solenv/gbuild/UIConfig.mk`. Khi cây có
   `hst/l10n/ui/<đường dẫn>`, gbuild cài .ui từ bản đó, với `<interface domain="hst-sc">`. Chuỗi này được ghép
   từ biến trong makefile (`hst-$(1)`), vì vậy `git log -S 'domain="hst-'` không tìm thấy.
2. Hai job đã build commit này: `q261119-235502-0fe4` (vm103:6, Linux) và `q261120-020920-a994`
   (hst5 `D:\hst-build`, Windows, 02:09–02:45 ngày 20/11). Cả hai đều ghi khoảng 1.150 tệp .ui `hst-*` vào `instdir`.
3. Các job sau đó trên cùng slot build ref không có patch này. Trình đồng bộ cây (`hst4-tree.sh`,
   `local-build.sh`) trả `UIConfig.mk` về bản gốc và xóa `hst/l10n/ui`. Tuy vậy, luật sao chép của gbuild
   (`gb_PackagePart`: `instdir/X.ui : nguồn.ui`) chỉ phụ thuộc vào tệp nguồn. Tệp nguồn gốc cũ hơn bản sao trong
   `instdir`, nên make không bao giờ cài lại. Gói vì thế chứa hộp thoại có miền dịch không có catalog, và giao
   diện hiện tiếng Anh. Chỉ những .ui mà nhánh sau sửa trực tiếp mới được cài lại, nên số tệp bị nhiễm giảm dần
   (1.274, rồi 1.135, rồi 1.128).

Bằng chứng:
- Trên vm103:6, `formatcellsdialog.ui` trong instdir có `domain="hst-sc"` và mtime 19/11 17:59 UTC (00:59 +07,
  trong lúc job 0fe4 chạy). Tệp nguồn `sc/uiconfig/...` có mtime 19/11 04:13 UTC, cũ hơn. `UIConfig.mk` đã được
  trả về bản gốc (mtime 20/11 08:06 UTC, không có `hst/l10n`).
- Trên hst5 `D:\hst-build`, instdir có 1.128 tệp `hst-*`. Tệp mới nhất ghi lúc 20/11 02:25, nằm trong cửa sổ của job a994.
- Đã quét series của mọi job từ 19/11 trở đi. Chỉ hai job nêu trên có `hst-resource-domains.patch`.

## Phạm vi ảnh hưởng

Đã quét slot qua SSH, chỉ đọc. Bị nhiễm: **hst5 `D:\hst-build`** (1.128 tệp) và **vm103 slot 6** (1.153 tệp).
Sạch: hst5 `D:\hst-build-s2`, hst4, hst3, hst1, vm103 slot 1–5.

Đã giải nén 33 gói (MSI và deb) có trong `/data/hst-build-queue/out` từ 20/11, kết quả ở cột ".ui hst-*":

| Job | Slot | Nhánh/ref | .ui hst-* |
|---|---|---|---|
| q261120-093423-73bd (deb, rc/1.0.3 b1b94421) | vm103:3 | b1b94421 | **0, sạch** |
| q261120-093429-a902 (MSI, rc/1.0.3 b1b94421, ghim) | hst4 | b1b94421 | **0, sạch** |
| q261120-093427-ed86 (rc/1.0.3 b1b94421) | vm103:4 | b1b94421 | không đóng gói. Slot 4 sạch |
| q261120-192810-2f12 (MSI, ghim "coat-p05 windows shots") | hst5 | build/hst-ui-coat-statusbar 85eaf5c4 | **1.274 / 1.276** |
| q261120-201148-302c (MSI) | hst5 | build/hst-ui-coat-dialogs-b 0f0ae56b | **1.135 / 1.276** |
| q261120-210611-a71c (MSI, đã xong 21:38) | hst5 | build/hst-ui-coat-dialogs-d-v2 295e85f9 | **1.103 / 1.276** |
| 31 gói còn lại (hst4, hst3, hst5-s2, các slot vm103 khác) | — | — | 0 |

Gói của các job dưới đây bị nhiễm hoặc chắc chắn bị nhiễm, nhưng tệp đầu ra đã bị xóa theo chính sách lưu giữ.
Nếu ai còn giữ bản tải về hoặc bản đã cài thì không dùng được để kiểm tiếng Việt:

| Job | Slot | Nhánh/ref |
|---|---|---|
| q261120-030312-d6a9 | hst5 | verify/ribbon-box-clip-on-rc c0c9f73a |
| q261120-040100-1c71 | hst5 | start center (build/hst-ui-coat-backstage) a09d4fb3 |
| q261120-051922-58d8 | hst5 | start center 56e878f7 |
| q261120-064454-648f | hst5 | start center 47b1e57b |
| q261120-172746-713c (deb) | vm103:6 | build/hst-ui-coat-statusbar 0012ac0d |
| q261119-235502-0fe4, q261120-020920-a994 | vm103:6, hst5 | refactor/hst-l10n-catalog 7e67811a (miền hst-* là chủ đích ở đây) |

Các job không đóng gói chạy trên slot nhiễm dùng instdir có miền sai. Kết quả kiểm thử giao diện tiếng Việt
của các job này cần nghi ngờ:
- q261120-150355-d67b (backstage-red, vm103:6)
- q261120-165856-1bc5 (writer-table-backspace-green, hst5)
- q261120-195144-a878 (dialogs-d, vm103:6)
- q261120-204911-97a0 (ribbon-red-v2, vm103:6, đang chạy)

Job **q261120-210611-a71c** (build/hst-ui-coat-dialogs-d-v2, hst5) đã cho ra MSI bị nhiễm, như bảng trên. Cần build lại.

## Sửa

- **Dọn slot:** hàng đợi không có tùy chọn clean, và `drain` dừng cả host. Hai trình theo dõi chờ job đang chạy
  trên slot kết thúc rồi xóa các .ui `hst-*` trong instdir. Make sẽ tự cài lại tệp còn thiếu, vì tệp cài là điều
  kiện tiên quyết của Package. Nếu một job mới đã qua giai đoạn đồng bộ cây (hơn 180 giây) thì trình theo dõi bỏ
  qua. Không hủy job nào. Kết quả ở mục "Trạng thái dọn".
- **Chống tái diễn:** nhánh `fix/slot-stale-ui-domain` (commit `0c5316a0`, dựa trên `feat/build-infra-parallel`
  a23254b9, đúng bản infra đang triển khai) đã được đẩy lên origin, chưa merge. Nhánh thêm
  `invalidate_stale_ui_domains` vào `scripts/windows/hst4-tree.sh` và `scripts/linux/local-build.sh`. Hàm xóa mọi
  .ui trong instdir có miền `hst-*` mà cây hiện tại không cài từ `hst/l10n/ui` (khóa theo tên tệp và miền). Kèm
  theo là test `tests/unit/test_stale_ui_domains.py` (4 phép kiểm, chạy trên cả hai script, đều đạt) và một đoạn
  trong `docs/SHARED_BUILD_SLOTS.md`. Nếu không có bước này, mỗi lần một slot build nhánh l10n-catalog rồi
  build nhánh khác thì lỗi sẽ lặp lại. Rủi ro này sẽ tăng nếu `refactor/hst-l10n-catalog` được merge vào rc
  trong khi các nhánh cũ vẫn được build.

## Trạng thái dọn

- vm103:6: q261120-204911-97a0 kết thúc lúc 21:34:16. Trình theo dõi xóa 1.153 tệp, còn lại 0. Job tiếp theo,
  q261120-212509-d771 (skin-tier1-controls2-red), mới chạy được 8 giây, lúc đó còn ở bước đồng bộ cây. Lần make
  đầy đủ của job này đã cài lại toàn bộ: instdir có 1.276 .ui, 0 tệp `hst-*`, `formatcellsdialog.ui` mang
  `domain="sc"`. Như vậy make tự cài lại tệp còn thiếu.
- hst5 `D:\hst-build`: q261120-210611-a71c kết thúc lúc 21:38:18 và không có job mới. Trình theo dõi xóa 1.096
  tệp, còn lại 0. Job Windows tiếp theo trên slot này sẽ cài lại các tệp đó.
- Không hủy job nào. Không cài gì lên máy kiểm thử.

## Cần báo cho các agent (job → nhánh)

Phải build lại và kiểm lại tiếng Việt cho:
- q261120-192810-2f12, build/hst-ui-coat-statusbar 85eaf5c4, MSI đang ghim cho "coat-p05 windows shots".
  Ảnh chụp Windows từ gói này có hộp thoại tiếng Anh.
- q261120-201148-302c, build/hst-ui-coat-dialogs-b 0f0ae56b (coat-p12).
- q261120-210611-a71c, build/hst-ui-coat-dialogs-d-v2 295e85f9.
- Các gói đã bị xóa, chỉ nghi ngờ nếu ai còn giữ bản sao:
  - d6a9: verify/ribbon-box-clip-on-rc.
  - 1c71, 58d8, 648f: các commit start center, nay thuộc build/hst-ui-coat-backstage.
  - 713c: build/hst-ui-coat-statusbar, deb.
- Kết quả kiểm thử của các job không đóng gói d67b, 1bc5, a878 và 97a0: chỉ cần nghi ngờ nếu phép kiểm đọc
  .ui hoặc chuỗi tiếng Việt.

Gói rc/1.0.3 b1b94421 (73bd, a902) sạch, ed86 nằm trên slot sạch. Gói Phase 10 295b sạch.

## Câu hỏi còn mở

- Có triển khai `fix/slot-stale-ui-domain` lên infra (`/data/hst-build/infra-current`) hay không. Việc này cần S0
  hoặc chủ infra quyết định. Nếu chưa triển khai mà còn job build `refactor/hst-l10n-catalog` trên slot dùng
  chung, cần dọn tay lại như trên.
- `hst-*.mo` do job l10n tạo có thể vẫn còn trong `instdir/program/resource` của hai slot. Các tệp này nằm ngoài
  filelist nên không vào gói. Đã kiểm gián tiếp: các gói sạch không có triệu chứng, nhưng chưa liệt kê từng tệp.

## Bổ sung 22:05 (theo yêu cầu S0)

- Triển khai `fix/slot-stale-ui-domain` 0c5316a0 bằng `scripts/linux/build-infra-deploy.sh`: **chưa làm**. Hệ thống
  quyền đã chặn lệnh. `infra-current` vẫn trỏ tới a23254b9. Cần S0 hoặc chủ máy chạy
  `sudo /data/hst-build/infra-current/scripts/linux/build-infra-deploy.sh 0c5316a0`. Script tự giữ phiên bản cũ
  cho các job đang chạy. Bản Windows chỉ được đẩy khi host rảnh (`deploy()` kiểm tra `host_busy`).
- `hst-*.mo` còn sót: cây hiện tại không cung cấp. Không có `hst/l10n`, và `Repository.mk` cùng
  `postprocess/Module_postprocess.mk` không còn `postprocess_hst_catalogs`.
  - hst5 `D:\hst-build`: tìm thấy 98 tệp, đã xóa 98, còn 0. Chi tiết: 32 tệp `instdir/program/resource/en_US`,
    32 tệp `instdir/program/resource/vi`, 32 tệp `workdir/MoTarget` và filelist mồ côi `postprocess_hst_catalogs`
    cùng tệp prepared đi kèm. Lúc xóa, slot không có job nào chạy.
  - vm103:6: trình theo dõi đặt từ trước vẫn còn chạy và thực hiện xóa ngay sau khi d771 kết thúc lúc 22:23:50.
    Lúc đó không có job nào khác đang chạy trên slot. Đã xóa 98 tệp, còn lại 0. Đây là đúng điều kiện S0 đã
    duyệt: slot không có job nào đang build.
  - Các tệp này không vào gói. MSI 2f12, MSI a71c, deb af73 và deb f303 đều không có `LC_MESSAGES/hst-*`.
- Chưa kiểm được job Linux và job Windows khởi động trên infra mới, vì infra chưa được triển khai.
