# Báo cáo c22 — R1 tự động

Đã viết bộ điều phối, kiểm tra theo mục và hai workflow dispatch trên Windows và
macOS. Thay đổi chưa commit. Chưa dispatch CI; chưa có bằng chứng đạt trên hai hệ
điều hành native. Các giới hạn xác minh và câu hỏi còn mở nằm cuối báo cáo.

## Mục và script

Các script trong bảng nằm dưới `tests/runtime/r1auto/`.

| Mục | Script | Phạm vi |
|---|---|---|
| W1 | `windows_install.py`, `delegated.py` | Tự động; phần câu hỏi chờ nhánh Windows |
| W2 | `documents.py`, `delegated.py` | Tự động; phần câu hỏi chờ nhánh Windows |
| W3 | `documents.py`, `default_session.py` | Tự động |
| W4 | `documents.py` | Tự động, ba vòng Writer/Sheets |
| W5 | `nd30.py` | Tự động |
| W6 | `delegated.py` | Tự động khi có check Windows; hiện SKIP pending |
| W7 | `nd30.py` | Một phần; ảnh và khung ký tự, chủ sở hữu duyệt hình chữ |
| W8 | `ribbon_fit.py` | Tự động |
| W9 | `ribbon.py` | Tự động |
| W10 | `ribbon.py` | Tự động |
| W11 | `delegated.py` | Tự động khi có check Windows; hiện SKIP pending |
| W12 | `pdf_checks.py` | Một phần; trình xem/in PDF/thumbnail, giấy in thật chủ sở hữu |
| W13 | `pdf_checks.py` | Tự động |
| W14 | `permission_check.py`, `software_certificate.py` | Một phần; từ chối quyền tự động, token thật chủ sở hữu |
| W15 | `documents.py` | Tự động |
| M1 | `mac_startup.py` | Tự động |
| M2 | `mac_startup.py` | Tự động |
| M3 | `documents.py`, `mac_access.py` | Tự động |
| M4 | `appearance.py` | Độ sắc nét chỉ chủ sở hữu; trang trắng/đổi kiểu là kiểm tra tự động |
| M5 | `nd30.py` | Một phần; ảnh và khung ký tự, chủ sở hữu duyệt hình chữ |
| M6 | `nd30.py` | Tự động |
| M7 | `ribbon.py`, `ribbon_fit.py` | Tự động |
| M8 | `pdf_checks.py` | Một phần như W12/W13 |

## Tệp và lý do

- `.github/workflows/r1-auto-windows.yml`, `r1-auto-macos.yml`: tải đúng hiện vật,
  cài bằng UI hoặc chạy DMG cách ly, chạy checklist, luôn ghi summary/upload/cleanup.
- `tests/runtime/r1auto/`: điều phối, JSON/schema/filter/summary, ABI Python tách
  biệt, input native, lifecycle, kiểm từng nhóm, fixture và kiểm ảnh bằng chứng.
- `tests/unit/test_r1_auto.py`, `test_r1_auto_watermark.py`,
  `test_r1_auto_artifacts.py`: 23 kiểm tra logic thuần và hiện vật thật.
- `docs/r1-auto.md`: hướng dẫn dispatch, phạm vi từng mục và điều kiện môi trường.
- `plans/261108-1453-r1-auto/plan.md`: hợp đồng kết quả và tiến độ kiểm chứng.

Không sửa script runtime cũ, workflow desktop/smoke, C++, Python sản phẩm, series
hoặc patch. Helper hiện có được import: `hst_gui`, `check-windows-smoke`,
`check-hst-options-pages`, `check-duplex-margins`, `style_hover_preview_gui`,
`pdf_watermark_metrics`, `pdf_watermark_paths`, `pdf_viewer_uno`,
`pdf_signature_fixtures`, `pdf_encrypted_samples`, `pdf_stamp_samples`,
`signature_dialogs`, `templates_multipage_measure`.

Kiểm tra liên kết shell dùng profile mặc định có listener và PID riêng: profile
UNO thử riêng không nhận tài liệu Finder/shell. Mọi PID bổ sung được ghi và kiểm
đúng bản cài trước khi dừng. Ảnh được đọc/verify trước gate; SKIP pending không
làm xanh. M4 chỉ được SKIP với ảnh sau khi các phép đo tùy chọn đạt.

## Lệnh xác minh và kết quả

```bash
python3 -B -m unittest discover -s tests/unit -p 'test_r1_auto*.py'
```

Đạt: 23 tests, exit 0. Reviewer độc lập đã tìm và giúp sửa lỗi đường dẫn Windows,
bitmask accessibility, role UNO, import làm đổi sys.path và profile shell.
Lượt rà soát đơn giản hóa không sửa thêm tệp.

```bash
python3 -m unittest discover -s tests/unit > /tmp/c22-unittest.log 2>&1
```

Không đạt: 979 tests, 178 failures, 64 errors, 6 skipped, exit 1. Không có lỗi mang
tên test R1 mới. Log có 196 lần nhắc `/dev/null`, 42 `PermissionError`, 25
`Operation not permitted`; gồm Git, bind socket và kho chứng thư. Hai test hiện
vật bổ sung sau lượt đầy đủ nằm trong lượt hẹp 23 tests đã đạt. Không sửa hay bỏ
qua test lỗi để làm xanh.

```bash
python3 tests/runtime/r1auto/validate.py
python3 scripts/check-authored-lines.py --base HEAD
```

Validator mới: cú pháp Python, giới hạn dưới 200 dòng, hai YAML bằng PyYAML và
mọi khối Bash bằng shellcheck đều đạt. `actionlint` không có trên PATH.
Checker dòng hiện có không chạy được: Git bị từ chối mở `/dev/null` (exit 128).
Kiểm tra trực tiếp không dựa Git đã kiểm toàn bộ tệp mới.

```bash
python3 tests/runtime/r1auto/report.py init --platform macos --run-id 123 --items M1-M3,M6 --out /tmp/codex-c22/report-check
GITHUB_STEP_SUMMARY=/tmp/codex-c22/summary-check.md python3 tests/runtime/r1auto/report.py summary --out /tmp/codex-c22/report-check
```

Đạt: đúng bốn mục theo thứ tự, ban đầu đều FAIL, summary đúng bốn dòng. Điều này
kiểm chứng báo cáo vẫn tồn tại trước khi tải/cài ứng dụng.

```bash
python3 -m pip install --target /tmp/codex-c22/deps -r tests/runtime/r1auto/requirements.txt
python3 tests/runtime/r1auto/fixtures.py /tmp/codex-c22/fixtures
cp -a /tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/rc-inst/instdir /tmp/codex-c22/instdir
Xvfb :160 -screen 0 1920x1080x24 -nolisten tcp -ac
```

Pip thất bại do DNS trong sandbox; generator chưa chạy được vì thiếu pikepdf.
`cp -a` chép dữ liệu nhưng báo không giữ được ownership. Xvfb được khởi động bằng
`subprocess.Popen` với đúng argv trên, thoát 1 vì không tạo được socket; đường
socket/lock :160 không tồn tại. Vì vậy không khởi động ứng dụng. Không có tiến
trình Xvfb/ứng dụng do công việc này còn chạy; không build cây dùng chung.

Lệnh `python3 tests/runtime/r1auto/native.py icon-change
/tmp/codex-c22/icons-before.png /tmp/codex-c22/icons-after.png 0 0 50 50` trả
121 pixel đổi; thay ảnh sau bằng chính ảnh trước trả 0. Đó là phép kiểm toán ảnh,
không phải bằng chứng biểu tượng native đã đạt.

Phép đo độ mờ đã chạy bằng ảnh tổng hợp trong unit tests, gồm watermark mờ/tối,
thiếu watermark, lệch một pixel và ngưỡng tối. Các phiên bản package đã tra metadata
phát hành: [pyHanko 0.25.3](https://pypi.org/project/pyHanko/0.25.3/),
[pikepdf 9.8.1](https://pypi.org/project/pikepdf/9.8.1/),
[ApplicationServices 11.1](https://pypi.org/project/pyobjc-framework-ApplicationServices/11.1/).
Tỉ lệ màn hình Windows đọc trực tiếp bằng
[GetScaleFactorForMonitor](https://learn.microsoft.com/en-us/windows/win32/api/shellscalingapi/nf-shellscalingapi-getscalefactorformonitor).

## Còn mở

1. Đã hỏi cho phép thêm hai job R1 vào allowlist đọc artifact của
   `scripts/check-workflows.py`; chưa có trả lời nên chưa sửa. Hiện checker này
   báo `permissions escalation` với hai job mới. Giới hạn công việc cấm sửa check
   script cũ, nên không tự mở rộng quyền sửa.
2. Điều phối viên cần chạy cả hai workflow để xác minh selector UI native,
   quyền Trợ năng/ghi màn hình, máy in PDF và chế độ 150%/Retina 2× của runner.
   Thiếu khả năng này làm gate đỏ, không tạo ảnh phóng to giả.
3. M2 giữ đúng kỳ vọng chủ sở hữu: câu hỏi mặc định phải xuất hiện ngay sau khi
   chuyển. Chuỗi `startup_prompts.py` hiện đặt welcome trước default-apps; bản dựng
   chưa đổi thứ tự có thể FAIL. Không nới kỳ vọng để khớp sản phẩm.
4. Cần tích hợp giao diện `--install/--out` và ảnh từ `test/windows-r1-checks`
   cho W1/W2/W6/W11. Các script Linux hiện có không được dùng thay check Windows.
5. Cần chạy lại toàn bộ unit suite và checker dòng ở môi trường không bị các
   hạn chế sandbox nêu trên. Chưa đủ bằng chứng để giao bản dựng cho chủ sở hữu.
