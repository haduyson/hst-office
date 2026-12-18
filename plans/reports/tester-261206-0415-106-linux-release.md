# Kiểm gói Linux phát hành HST Office 1.0.6 (run 47554628004, main @75d08e61)

06/12/2026, 04:15–04:46 (Asia/Saigon). Chỉ kiểm: không sửa mã, không build, không đăng, không tạo release.

**Kết luận: gói Linux 1.0.6 ĐẠT mọi mục được giao. Không có mục HỎNG nào.** Lỗi CI `testTdf120190` không tái hiện được trên gói Linux phát hành: ở mọi ca, mọi kiểu xuất và cả hai locale, PDF có đúng 2 đối tượng chữ là "5" và "6" trên hai dòng, giống hệt 1.0.5 đến từng tọa độ.

## Tệp tải về (giữ lại cho bước công khai)

- Artifact `hst-office-linux-deb-signed-47554628004` đã giải nén ở `/data/hst-release/1.0.6/check-linux/ci-signed/` (8 tệp).
- Zip gốc nằm ở `/data/hst-release/1.0.6/check-linux/zip/`. Mã sha256 của zip là `a0d25d5b…2030e`, trùng `digest` mà GitHub API báo cho artifact 15954185438. Kích thước 725675970 byte.
- `linux-evidence-47554628004` nằm ở `/data/hst-release/1.0.6/check-linux/evidence/`.
- Kết quả kiểm nằm trong `out-upgrade/`, `out-fresh/`, `runtime/`, `runtime-rpm.out` và `runtime-appimage.out` của cùng thư mục.

| Tệp | SHA-256 |
|---|---|
| `HSTOffice_1.0.6_Linux_x86-64.deb` | `3c896327…be9eac40c` (trùng `evidence/package.log` của CI) |
| `HSTOffice_1.0.6_Linux_x86-64.rpm` | `dec7ae42…0800d9fbbbc1` |
| `HSTOffice_1.0.6_Linux_x86-64.AppImage` | `a91c6cfa…611a4f5ae5b4b42e` |

## Môi trường

- Hai container `ubuntu:24.04` sạch, chạy với `--cpus 4 --memory 6g`, `nice` và soffice headless.
  - `hst106-lincheck-fresh` cài thẳng 1.0.6.
  - `hst106-lincheck-upg` cài 1.0.5 từ `/data/hst-release/1.0.5/rel`, kiểm, rồi nâng lên 1.0.6 và kiểm lại.
- Mỗi lượt dùng hồ sơ mới, chạy bằng người dùng thường (`tester`) và một trong hai locale: `en_US.UTF-8` hoặc `vi_VN.UTF-8`.
- Script kiểm UNO tự viết nằm ở `/tmp/claude-0/s/519600137127/scratchpad/ctest/`.
- Script của repo lấy từ `git archive 75d08e61`, không lấy từ thư mục tải.
- Đã xóa cả hai container. Các container của `check-rpm-install.sh` và `check-appimage.sh` tự xóa; đã kiểm còn 0 container.

## Kết quả

### (1) Cài .deb, kiểm phiên bản, mở/lưu/xuất PDF, nâng cấp: ĐẠT

- **Cài mới:** `apt-get install` trả rc=0. Gói ghi `Version: 1:1.0.6-1`, lệnh `soffice --version` in `HST Office 1.0.6`, và có 9 tệp `.desktop` của hasontech.
- **Nâng cấp từ 1.0.5:** log ghi `Unpacking hst-office (1:1.0.6-1) over (1:1.0.5-1)`, rc=0. Sau nâng cấp, `soffice --version` in `HST Office 1.0.6` và chỉ còn 1 gói `hst-office`.
- **Mở/lưu:** ở cả 6 lượt (1.0.5, 1.0.6 nâng cấp, 1.0.6 cài mới, mỗi bản × 2 locale), lưu rồi mở lại đều giữ đúng chữ tiếng Việt và công thức.
  - Writer: .odt và .docx.
  - Calc: .ods và .xlsx; công thức `=B1+1` cho 42.
  - Impress: .odp và .pptx.
- **Xuất PDF:** PDF của cả 3 ứng dụng có chữ "Tiếng Việt: Đặng Thị Hằng, ưỡn ẹo".

### (2) `testTdf120190` (ô hai dòng xuất PDF): ĐẠT, không tái hiện lỗi, không hồi quy so với 1.0.5

Các ca kiểm:

| Ca | Cách tạo ô A1 |
|---|---|
| ml1 | `=5&CHAR(10)&6`, rồi dispatch `.uno:ConvertFormulaToValue` (đúng như test) |
| ml2 | Giữ nguyên công thức |
| ml3 | Ô chữ "5↵6", mô phỏng Alt+Enter bằng `setString` |
| ml4a | ml1 lưu thành .xlsx rồi mở lại |
| ml4b | ml3 lưu thành .xlsx rồi mở lại |

Mỗi ca xuất PDF theo 3 kiểu: chỉ vùng chọn A1, cả trang tính, và vùng chọn A1 có thêm `PDFUACompliance`. Tổng cộng 15 PDF cho mỗi lượt × 6 lượt.

Kết quả:

- **Khổ giấy:** en_US cho Letter (21590×27940, 612×792 pt); vi_VN cho A4 (21001×29700, 595×842 pt).
- **pdftotext -layout:** mọi PDF có hai dòng "5" và "6". Không có chữ "56" nào (`grep -c 56` = 0 ở cả 6 lượt).
- **Đối tượng chữ trong luồng nội dung:** BT=2 và Tj=2 ở mọi PDF ml*.
- **pdftotext -bbox:**
  - ml1–ml3: "5" ở y=47,31 và "6" ở y=58,42. Chiều cao hàng 487, ngắt dòng tắt.
  - ml4a/b: "5" ở y=57,37 và "6" ở y=68,49. Chiều cao hàng 841, ngắt dòng bật.
- **So sánh giữa các bản:** `bbox.txt` và `textobjects.txt` trùng từng byte giữa 1.0.5, 1.0.6 nâng cấp và 1.0.6 cài mới, ở cả hai locale. Kết quả cũng khớp báo cáo Windows `tester-261206-0352-106-multiline-pdf.md`.
- **Log CI** (job 145777317334, `gh api …/jobs/…/logs`): `scpdfexport.cxx:844`, "Expected: 2, Actual: 1". Đây là assert `getObjectCount()==2` mà `hst-sheets-new-workbook-no-header-footer.patch` thêm vào. Gói phát hành cho 2 đối tượng, nên lỗi nằm ở môi trường test của CI (PDFium, font headless trong cppunit), không ở bản phát hành. Vì mục (2) không hỏng trên Linux, tôi không báo "main".

### (3) 33 mẫu BHXH khớp `templates/bhxh` @75d08e61: ĐẠT

Chạy `check-bhxh-templates.sh /home/office 75d08e61 <dir>`:

| Gói | Kết quả |
|---|---|
| deb | khớp 33/33, lỗi 0 |
| rpm | khớp 33/33, lỗi 0 |
| AppImage (unsquashfs, offset 944632) | khớp 33/33, lỗi 0 |

Các thư mục giải nén đã xóa.

### (4) Bộ ký, SHA256SUMS, chữ ký, rpm, AppImage: ĐẠT

- **SHA256SUMS:** `sha256sum -c SHA256SUMS` cho OK cả 7 tệp; `sha256sum -c HSTOffice_1.0.6_Linux_x86-64.SHA256SUMS` cho OK cả 5 tệp.
- **check-linux-signed-set.sh:** in `rpm -K …rpm: digests signatures OK` và `signed set complete (1 rpm, 1 AppImage)`, rc=0.
- **Khóa:** `RPM-GPG-KEY-hasontech` trùng từng byte bản commit, fpr `8FA2DAFC493AD9D02430F8D89A9FF0C36A2E3617`.
- **gpg --verify** (keyring tạm): `GOODSIG`/`VALIDSIG 8FA2DAFC…3617` cho `Linux SHA256SUMS.asc` và `AppImage.asc`.
- **check-rpm-install.sh** (fedora:42, có `RPM_KEY`): PASS, 22 dòng PASS.
  - Cài `hst-office-1.0.6-1.x86_64`; `rpm -K` cho "digests signatures OK".
  - GUI khởi động dưới Xvfb.
  - Gỡ sạch, tài liệu người dùng còn nguyên.
- **check-appimage.sh** (ubuntu:24.04): PASS, 23 dòng PASS.
  - Không có FUSE: báo lỗi rõ ràng, và `--appimage-extract-and-run` vẫn chạy được.
  - Chỉ có fuse3: tự mount và chạy "HST Office 1.0.6".
  - Tích hợp desktop và GUI dưới Xvfb đều đạt.
- **Chưa kiểm:** `COEXIST=1` và các image openSUSE. Thay vào đó đã đọc bằng chứng CI `evidence/coexistence/coexistence.log`: "0 failed check(s)".

### (5) Hàng/cột ẩn và đầu trang/chân trang: ĐẠT

Số trang PDF, giống nhau ở cả en_US và vi_VN:

| Ca | 1.0.5 | 1.0.6 (nâng cấp và cài mới) |
|---|---|---|
| A1 "page 1", ngắt trước hàng 2, chữ ở hàng 3 đang ẩn | 2 (trang 2 trắng) | **1** |
| Như trên, thêm ngắt trước hàng 5 và "page 2" ở A5 | 3 | **2** |
| Hàng 3 hiện lại (đối chứng) | 2 | 2 (in "hidden") |
| Cột: A, ngắt, C ẩn có chữ, ngắt, D | 3 | **2** |

- Không mất trang nào có nội dung: ở mọi ca, chữ "page 1", "page 2" và "page 3" đều có trong PDF.
- **Đầu trang/chân trang:** ở sổ mới, kiểu trang `Default` có `HeaderIsOn=False` và `FooterIsOn=False`. Sau khi lưu .ods hoặc .xlsx rồi mở lại, cả hai vẫn False. Kiểu trang `Standard` của Writer mới cũng False.
- **PDF của sổ mới:** chỉ có 1 đối tượng chữ (ô "x"), không có "Sheet1" hay "Page 1".
- Bản 1.0.5 cũng đã tắt sẵn đầu trang/chân trang, nên ở điểm này hai bản không khác nhau.

## Giới hạn

- **Alt+Enter:** chạy headless nên không gõ phím được; ca này được mô phỏng bằng `setString("5\n6")`. Kết quả (hai đoạn, ngắt dòng tắt) khớp ca 3 trên Windows ở mọi số đo PDF.
- **In giấy, Xem trước khi in, Xem ngắt trang:** không kiểm trên Linux.

## Câu hỏi còn mở

1. Kết luận chưa đủ: trên CI, PDFium đọc được 1 đối tượng cho trang đó, mà chưa biết đó là "56" hay chữ khác. Muốn biết thì phải in `sText1` trong test, hoặc lưu PDF của CI làm bằng chứng. Ngoài ra, assert ở dòng 844 không khớp số dòng của bản vá (809), có thể do các bản vá khác như `hst-sheets-page-number-toggle.patch` chèn thêm dòng vào cùng tệp. Nên xem lại tệp sau khi vá.
2. Có giữ zip 693 MB ở `check-linux/zip/` không? Nó trùng với `ci-signed/`, có thể xóa sau bước công khai.

Status: DONE
Summary: Gói Linux 1.0.6 ĐẠT cả 5 mục: cài mới và nâng cấp từ 1.0.5 ra 1.0.6, mẫu BHXH 33/33 ở cả 3 gói, chữ ký và rpm/AppImage PASS, trang chỉ có hàng/cột ẩn không còn in. Ô hai dòng xuất PDF cho 2 đối tượng "5" và "6", giống 1.0.5, ở cả Letter và A4.
Concerns/Blockers: Nguyên nhân `testTdf120190` đỏ trên CI vẫn thuộc môi trường test, chưa xác định cụ thể.
