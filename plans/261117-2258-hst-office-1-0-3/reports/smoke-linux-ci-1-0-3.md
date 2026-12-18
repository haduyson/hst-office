# Kiểm nhanh gói Linux HST Office 1.0.3 do GitHub Actions build

Thời gian: 21/11/2026, khoảng 23:00 đến 23:32 giờ Asia/Saigon.
Run: 44909416642 (Desktop Linux deb, rpm, AppImage), commit 864eb920 (tag v1.0.3), conclusion success.
Artifact: `hst-office-linux-deb-signed-44909416642` (720 172 686 byte).
Thư mục: `/data/hst-release/1.0.3/linux-ci/`.

## Kết luận: ĐẠT (có ghi chú)

Các kiểm tra bắt buộc đều đạt: đủ bộ tệp, checksum khớp, chữ ký GPG hợp lệ với khoá đã commit, `rpm -K` đạt, phiên bản 1.0.3, gói .deb chạy được headless và danh sách đường dẫn trùng với bản build chiều nay.
Chưa làm: kiểm Tự động lưu bằng GUI (Xvfb và `hst_gui.py`). Lý do là hết ngân sách 35 phút, xem mục Ghi chú.

## Ghi chú về quá trình tải

- `gh run download` chạy gần 10 phút (đến lúc bị dừng) mà không ghi được tệp nào, nên lần đầu thất bại.
- Tải lại bằng `gh api .../actions/artifacts/14714007234/zip` chạy với tốc độ khoảng 70 KB/s, quá chậm.
- Lấy URL blob có chữ ký từ header Location, rồi tải 8 đoạn byte song song bằng `curl -r`. Tốc độ đạt khoảng 750 KB/s, tổng khoảng 16 phút.
- Zip 720 171 418 byte qua `unzip -t`, không lỗi. Nội dung giải nén vào `linux-ci/`. Tệp zip giữ tại `/data/hst-release/1.0.3/linux-ci-zip/artifact.zip`.
- Script tải và kiểm nằm ngoài thư mục tải, trong thư mục scratchpad của phiên.

## 1. Danh sách tệp

Artifact có 8 tệp, khớp mẫu của bản 1.0.2 (v1.0.2 có .deb, .rpm, .AppImage, .AppImage.asc, SHA256SUMS và SHA256SUMS.asc theo tên `HSTOffice_<ver>_Linux_x86-64.*`, cùng khoá `RPM-GPG-KEY-hasontech`):

| Tệp | Có .asc |
|---|---|
| HSTOffice_1.0.3_Linux_x86-64.deb | Không (bản 1.0.2 cũng không có .deb.asc) |
| HSTOffice_1.0.3_Linux_x86-64.rpm | Không ký tệp riêng, có chữ ký trong gói |
| HSTOffice_1.0.3_Linux_x86-64.AppImage | Có |
| HSTOffice_1.0.3_Linux_x86-64.SHA256SUMS | Có |
| SHA256SUMS (liệt kê 7 tệp, bao gồm cả khoá) | Không |
| RPM-GPG-KEY-hasontech | Không cần |

Không thiếu tệp nào so với bản 1.0.2. Bản 1.0.2 cũng có cả SHA256SUMS và `HSTOffice_1.0.2_Linux_x86-64.SHA256SUMS`, nên hai tệp này không phải khác biệt. Bản 1.0.2 có thêm các tệp macOS và Windows, không thuộc phạm vi kiểm này.

## 2. Checksum

Lệnh: `cd linux-ci && sha256sum -c SHA256SUMS`. Kết quả: 7/7 OK.

## 3. Chữ ký

- Khoá: `data/hst/RPM-GPG-KEY-hasontech` trong repo, vân tay `8FA2 DAFC 493A D9D0 2430 F8D8 9A9F F0C3 6A2E 3617`. Khoá trong artifact giống hệt bản trong repo (`cmp` không khác biệt byte nào).
- Dùng `GNUPGHOME` tạm. Kết quả `gpg --verify`:
  - `HSTOffice_1.0.3_Linux_x86-64.AppImage.asc`: Good signature từ "HASON TECH Linux packages".
  - `HSTOffice_1.0.3_Linux_x86-64.SHA256SUMS.asc`: Good signature từ "HASON TECH Linux packages".
  - Cảnh báo "not certified with a trusted signature" là bình thường vì khoá chưa được gán tin cậy trong keyring tạm.
- `rpm -K` với rpmdb tạm, nạp khoá từ repo: `HSTOffice_1.0.3_Linux_x86-64.rpm: digests signatures OK`. Chữ ký dùng Key ID 9a9ff0c36a2e3617, trùng khoá trên.
- `.deb` không có chữ ký riêng. Tính toàn vẹn của .deb dựa vào SHA256SUMS đã ký. Đây là cùng cách làm với bản 1.0.2.

## 4. Phiên bản và nội dung (không cài)

- `dpkg-deb -I`: Package hst-office, Version 1:1.0.3-1, Architecture amd64.
- `rpm -qip`: Name hst-office, Version 1.0.3, Release 1, Architecture x86_64.
- AppImage (chạy bản sao trong scratchpad, chmod +x): `--version` in "HST Office 1.0.3", rc 0.
- Ghi chú: tệp trong artifact không có quyền thực thi (644), vì zip của GitHub không giữ mode. Đây không phải lỗi của gói. Nếu người dùng tải trực tiếp từ GitHub Release thì cần kiểm quyền sau khi tải.

## 5. Chạy thật (không cài)

- `dpkg-deb -x` vào `scratchpad/smoke-run/root`. Soffice tại `opt/hst-office1.0/program/soffice`.
- `soffice --version`: "HST Office 1.0.3".
- Hồ sơ riêng `-env:UserInstallation=file://.../profile`, `--headless`.
- `sample.docx` (tạo bằng `zipfile` của Python `-I`) chuyển sang PDF: tệp đầu ra 14 071 byte, bắt đầu bằng `%PDF-`.
- `sample.xlsx` chuyển sang ODS: tệp đầu ra 7 793 byte, mimetype `application/vnd.oasis.opendocument.spreadsheet`.
- Không còn tiến trình soffice nào do phiên này khởi động. Không khởi động Xvfb.

## 6. So với gói build chiều nay

Đối chiếu với `/data/hst-build-queue/out/q261121-174039-4ce4/HSTOffice_1.0.3_Linux_x86-64.deb` (build 18:06, không ký):
- `dpkg-deb -c` trên cả hai: 6 615 đường dẫn mỗi bên. Chỉ có trong CI: 0. Chỉ có trong bản chiều nay: 0.
- Kích thước .deb: CI 222 877 144 byte, bản chiều nay 222 908 896 byte. Khác nhau là bình thường vì là hai lần build.
- Bản chiều nay không có .asc và không có khoá, nên chỉ so được về danh sách tệp và phiên bản.

## Không làm

- Không cài gói, không build, không sửa mã, không phát hành.
- Không in khoá hay mật khẩu nào.
- Không đụng vào tiến trình soffice của các phiên khác. Trong danh sách tiến trình có một soffice `profile-base200` thuộc thư mục `/data/hst-agents/large-file-103`. Đó không phải của phiên này nên không dừng.

## Ghi chú và việc còn lại

- Chưa kiểm Tự động lưu bằng GUI (mục 5 của yêu cầu). Cần chạy Xvfb và `tests/runtime/hst_gui.py` trên tệp .docx đã lưu, sửa, chờ khoảng 40 giây, không dùng `--norestore`. Việc này cần thêm khoảng 10 đến 15 phút.
- Chỉ kiểm được CLI headless. Chưa kiểm giao diện, hộp Giới thiệu, hay cài đặt thật.
- Bản SHA256SUMS mang tên chung (`SHA256SUMS`) có 7 dòng, còn bản mang tên `HSTOffice_1.0.3_Linux_x86-64.SHA256SUMS` có 3 dòng và là bản được ký. Cần chắc rằng release collect script chọn đúng tệp đã ký. Script `check-linux-signed-set.sh` yêu cầu đúng một tệp `HSTOffice_*_Linux_x86-64.SHA256SUMS`, và artifact này đáp ứng yêu cầu đó.

## Dữ liệu SHA256SUMS

| Tệp | Kích thước (byte) | SHA-256 |
|---|---|---|
| HSTOffice_1.0.3_Linux_x86-64.AppImage | 273512952 | dfb65894e17983bdc8118fa53b92701efd7053277b8cc2fcded4d5d45eba9acd |
| HSTOffice_1.0.3_Linux_x86-64.AppImage.asc | 833 | 0c5f55d9fec5882b4e9e9337695dc199f52165384dc5998fd67f592dd4f4330d |
| HSTOffice_1.0.3_Linux_x86-64.SHA256SUMS | 498 | 6a1f69aed3aa6d67f4706dba278ec3cd7fb379596f424452e74481c22cd6b5a4 |
| HSTOffice_1.0.3_Linux_x86-64.SHA256SUMS.asc | 833 | 598b876502d26dde08e50e8542f12a3708f054f36fc9c9cb2bf97fae99f4ee1d |
| HSTOffice_1.0.3_Linux_x86-64.deb | 222877144 | ae4a2a5652522eddb757d725613fcb960b3a270484a35b105f0afab647010957 |
| HSTOffice_1.0.3_Linux_x86-64.rpm | 223776805 | 6366558ef0dfdfd8c01f3c4d4be989985dea4bc40fecd5d88f6fe723c12c0af2 |
| RPM-GPG-KEY-hasontech | 1639 | 72827029fb2f561430870b9c6608114aa512d5898a95cec9fd5c3cd51bbb46df |
| SHA256SUMS | 714 | b5f903c42587248f9ef7f0a3a20866a449c28d83ee698dc445b03135756a968b |

## Câu hỏi chưa giải quyết

- Có cần chạy kiểm Tự động lưu bằng GUI trước khi phát hành không, hay chấp nhận dựa trên smoke vòng 2 ngày 21/11 (đã có kết quả Linux mục A, B)? Tôi không tự quyết định việc này.
- Có muốn ký riêng tệp .deb (`.deb.asc`) như chính sách của repo không? Bản 1.0.2 cũng không có, nên tôi chỉ ghi nhận.
