# Gộp build nhỏ: số liệu hàng đợi và đề xuất cho phần còn lại của 1.0.2 (14/11/2026, 12:00, Asia/Saigon)

Phạm vi: chỉ đọc. Tôi không đổi hàng đợi, không huỷ job, không xoá file. Lệnh duy nhất có ghi là `git fetch` trong repo `/home/wt-build-infra`, việc mà mỗi lần `submit` của queue cũng tự làm.

## Kết luận ngắn
- **Một build tốn gần như cùng một lượng thời gian, dù commit đổi 1 file hay 70 file.** Mỗi bản build Linux chạy lại 10–29 nghìn lệnh biên dịch (trung vị 18,3 nghìn), ccache đỡ được khoảng 90%, nên make vẫn mất 11–42 phút (trung vị 16 phút). Ví dụ: nhánh chỉ đổi icon `fix/icon-stroke-weight` mất 22 phút make. Vì thế gộp 4 nhánh vào một build tốn gần bằng 1 build, chứ không phải 4.
- Trong khoảng 21 giờ có 179 job build đầy đủ cho 36 nhánh. Chỉ 103 trong số đó là commit khác nhau, và 38% thời gian máy rơi vào job lỗi hoặc job bị huỷ.
- **Đề xuất:** làm 3 việc theo thứ tự.
  1. Ra quy tắc cho agent ngay hôm nay. Việc này không cần code.
  2. Sửa giữ/xoá output và thêm chặn trùng ở `submit` (khoảng nửa ngày). Riêng phần dọn output đã đủ trả lại khoảng 20 GB trên /data.
  3. Làm **build train** chạy trong hàng đợi (1–1,5 ngày): cứ 90 phút, hoặc khi đủ 4 nhánh sẵn sàng, hàng đợi dựng một ref tích hợp gồm batch5 cộng các nhánh đó, rồi build 1 bản Linux và 1 bản Windows cho cả nhóm.
- Ước tính số build giảm từ khoảng 200 xuống khoảng 40 mỗi ngày, và p90 thời gian chờ của Linux giảm từ 76 phút xuống dưới 15 phút.
- **Không nên làm cho 1.0.2:** build overlay cho thay đổi chỉ đụng dữ liệu (c), và thay đổi build Windows incremental (d). Lý do ở mục 2.

## 1. Số liệu đo được
Nguồn: 194 bản ghi trong `/data/hst-build-queue/jobs/*.json`, 159 log trong `/data/hst-build-queue/logs/`, thư mục `out/`, và `git diff` giữa các sha liên tiếp của từng nhánh.

**Giới hạn dữ liệu:** hàng đợi chỉ có từ 13/11 15:02, tức khoảng 21 giờ. Không có số liệu 2–3 ngày. Các build làm tay hoặc chạy trên GitHub trước đó không được ghi lại.

### Khối lượng
| Chỉ số | Giá trị |
|---|---|
| Tổng số job | 194: 97 done, 48 failed (28 trong đó bị invalidate), 42 cancelled, 6 running, 1 queued |
| Build đầy đủ (gói .deb hoặc .msi) | 179: Linux 103, Windows 75 |
| Cặp (nhánh, sha) khác nhau | 103 trên 36 nhánh. Trung bình mỗi sha được build 1,7 lần |
| Build overlay theo module và job test | 17. Overlay `--modules` mất trung vị 5 phút |
| Nhịp nộp | Cao điểm 25 job/giờ (13/11 lúc 15h và 18h). Ban đêm 2–5 job/giờ |
| Nhánh nhiều job nhất | error-report-6: 27 job, 10 sha. ribbon-ux-rework: 22 job, 11 sha. sheets-excel-formula: 18 job, 10 sha. recovery-durability: 12 job |

### Thời gian (trung vị và giá trị lớn nhất)
| Loại | Thời gian chạy | Thời gian chờ trong hàng |
|---|---|---|
| Linux, build gói đầy đủ | 27,8 phút (max 84,5). Chia ra: patch 179 s, make 947 s, đóng gói 84 s | **trung vị 10,5 phút, p90 76 phút, max 125 phút** |
| Windows, MSI incremental | 27,7 phút (max 127) | trung vị 0,3 phút, p90 24 phút |
| Linux `--modules` | 5,0 phút | trung vị 0,1 phút |

- RAM chỉ đủ cho 1–2 build Linux đầy đủ chạy song song. Windows có 3 slot.
- Linux là nút thắt.

### Lãng phí
| Loại | Số job | Phút máy |
|---|---|---|
| Lỗi hoặc invalidate | 48 | 1158 |
| Huỷ sau khi đã chạy | 8 | 97 |
| Build thành công | 97 | 2877 (Linux 2149, Windows 728) |

- 28 trong số 48 job lỗi bị invalidate vì sự cố hạ tầng: Windows incremental đóng gói file `.mo` tiếng Việt cũ còn trong slot. Lỗi đã sửa lúc 13/11 23:18.
- 22 trong số 42 job bị huỷ là do chính agent đó đã push sha mới cho cùng nhánh khi job cũ còn đang chờ.

### Loại thay đổi giữa hai build liên tiếp của cùng một nhánh (123 cặp)
| Loại | Số cặp |
|---|---|
| Đụng code: `patches/` hoặc `scripts/`/`build-config` | 88 |
| Build lại đúng sha cũ, phần lớn do invalidate | 22 |
| Chỉ đổi dữ liệu: `l10n`, `data`, `extensions`, icon, cộng test/docs | 10 |
| Chỉ đổi `tests/` hoặc `docs`, không cần build | 3 |

Trong các nhánh đang chạy:
- `fix/pdf-open-under-load` chỉ đổi `tests/`, nên không cần build.
- `fix/icon-stroke-weight` chỉ đổi icon và script, nhưng vẫn được build đầy đủ trên cả Linux và Windows.

### Mức chồng lấn giữa các nhánh đang chạy
Đo so với merge-base của từng nhánh với `origin/rc/1.0.2-batch5`.
- 6 nhánh đã có trên origin: ribbon-adaptive, pdf-toolbar-balance, page-setup-dialog, icon-stroke-weight, keytips-office-parity, pdf-open-under-load.
  - Mỗi nhánh chỉ có 1–4 commit, đổi 3–21 file và 0–3 patch.
  - Chúng chỉ chung nhau 2 file: `patches/libreoffice/series` (nhánh nào cũng thêm dòng vào cuối) và `l10n/vi-overrides.jsonl`. Cả hai đều hợp nhất được kiểu union.
- 8 nhánh trong danh sách chưa có trên origin: set-as-default, close-autosave-crash, er6-followups, large-text-layout, backstage-print, picture-table-styles, custom-titlebar, toolbar-two-rows. Tôi chưa đo được các nhánh này.

### Đĩa
- `/data` còn trống 22 GB; queue dừng nhận build ở mức 17 GB. `out/` đang dùng 25 GB trong 108 thư mục.
- Mỗi output chiếm: Windows 224 MB (MSI); Linux 197 MB trung vị, tối đa 645 MB (deb + rpm + AppImage 262 MB); overlay 26 MB.
- **Lỗ hổng trong luật giữ/xoá output:**
  - `retention_victims` (`scripts/build_infra/queue_rules.py:59-69`) chỉ xét job ở trạng thái `done`. Vì vậy 25 output của job đã invalidate (**5,6 GB**) không bao giờ bị xoá.
  - Trong 20,5 GB output `done`, có **15,4 GB** thuộc các nhánh đã merge vào batch5.
  - Nếu chỉ giữ 1 output cho mỗi nhóm, phần output `done` còn 12,6 GB.

### Hiện trạng liên quan
- Cách queue chống trùng hiện nay (`find_duplicate`, `queue_rules.py:47-56`): khoá chống trùng gồm nền tảng, sha và tuỳ chọn. Nó không biết "sha mới của cùng nhánh thay cho sha cũ", cũng không biết "commit này chỉ đổi test".
- **Windows đã build incremental trên tree giữ sẵn ở mỗi slot** (`dispatch_windows.py`; tree 332–478 s, make/MSI 666–789 s). Phương án (d) vì vậy gần như đã có rồi.
- **Agent đang đẩy priority lên cao:** đang có job của nhánh thường ở mức 80–95, gần mức 99 của integrator, nên thứ tự ưu tiên mất tác dụng.
- Windows lấy commit bằng `git fetch origin <sha>` (`scripts/windows/hst4-build.ps1:127`). Ref tích hợp vì vậy phải được push lên origin. Workflow trên GitHub chỉ chạy khi dispatch tay (quality chạy khi push lên main), nên push nhánh `train/*` không kích hoạt CI.

## 2. Các phương án
| Phương án | Lợi ích (theo số liệu) | Chi phí và rủi ro | Kết luận |
|---|---|---|---|
| **(a) Build train:** mỗi 90 phút, hoặc khi đủ 4 nhánh sẵn sàng, dựng ref `train/1.0.2-NNN` = batch5 + các nhánh sẵn sàng, rồi build 1 Linux + 1 Windows | Vì chi phí build gần như cố định, 4 nhánh tốn khoảng 28 phút thay vì khoảng 112. Bản build gần với bản phát hành vì đã có batch5 và các nhánh khác. Nếu integrator lấy đúng commit train làm batch5 thì queue tự nhận ra trùng (cùng sha) và không build batch5 lại | Khó quy lỗi cho đúng nhánh; agent phải chờ tối đa khoảng 90 phút cộng 28 phút build; cần quyền push `train/*`; cần cách xử lý xung đột `series` | **Chọn.** Đây là mức giảm lớn nhất |
| (b) Queue tự gộp các job đang chờ có file không trùng nhau | Lợi ích giống (a) | Gộp ngầm, agent không biết mình đang được build cùng nhánh nào, quy lỗi còn khó hơn; về bản chất vẫn là (a) nhưng không có ref rõ ràng | Gộp vào (a): train chính là (b) nhưng có ref và danh sách thành viên công khai |
| **(c1) Chặn build khi commit chỉ đổi test/docs** | 3 trên 123 cặp đo được, cộng các trường hợp như `pdf-open-under-load`. Code đơn giản | Gần như không có rủi ro. Giữ `--force` cho trường hợp đặc biệt | **Chọn** (kiểm tra ở `submit`) |
| (c2) Overlay cho thay đổi chỉ đụng dữ liệu (`.oxt`, `.mo`, icon theme) thay vì build đầy đủ | Khoảng 8% số cặp (10/123) | Dễ ra bản cài không nhất quán: sự cố `.mo` cũ ngày 13/11 chính là loại lỗi này và đã làm hỏng 28 job. Phải có thêm một đường đóng gói riêng cho MSI và deb | **Không làm trong 1.0.2.** Lặp nhanh thì đã có `--modules` (5 phút) |
| (d) Windows incremental dùng tree giữ sẵn | Đã có rồi (tree giữ sẵn ở mỗi slot) | Làm sâu hơn thì tăng rủi ro lỗi trạng thái cũ còn sót | Không làm |
| **(e) Luật giữ/xoá output** | Trả lại khoảng 21 GB: 5,6 GB output invalidate cộng 15,4 GB output của nhánh đã merge | Thấp. Agent đang test một bản cũ có thể mất file; giữ 12 giờ ân hạn để tránh | **Chọn ngay** |
| (f) Thay sha cũ: khi submit sha mới của cùng nhánh và nền tảng, tự huỷ job **đang chờ** của sha cũ | Bỏ được 22 lần huỷ tay; hàng đợi không còn job thừa | Thấp. Job đang chạy thì không đụng tới | **Chọn** (kèm (c1)) |

## 3. Kế hoạch đề xuất cho phần còn lại của 1.0.2

### Thứ tự và phụ thuộc
1. **Bước 0, hôm nay, không cần code:** gửi quy tắc ở mục 4 cho các agent.
2. **Bước 1, khoảng nửa ngày, 1 agent hạ tầng.** Làm 3 việc:
   - Sửa luật giữ/xoá output:
     - xoá output của job `failed` hoặc invalidate sau 6 giờ;
     - xoá output của nhánh đã merge vào `rc/*` sau 12 giờ;
     - giữ 2 output cho mỗi nhóm thay vì 3, và giữ 3 cho `rc/*` và `train/*`.
   - Huỷ tự động job đang chờ của sha cũ khi có sha mới (f).
   - Chặn build khi commit chỉ đổi `tests/`, `docs/`, `plans/` hoặc `*.md` (c1). Mốc so sánh là build `done` mới nhất của nhánh, hoặc merge-base với batch5. Có `--force` để bỏ qua.
   - Kẹp priority: chỉ integrator được dùng ≥ 90; agent bị giới hạn ở 50.
   - File được sửa: `scripts/build_infra/queue_rules.py`, `queue_ops.py`, `queue_cli.py`, `tests/unit/test_build_queue.py`, `docs/BUILD_MATRIX.md`. Triển khai bằng `build-infra-deploy.sh`.
3. **Bước 2, 1–1,5 ngày, cùng agent, bắt đầu sau Bước 1 (vì cùng sửa các file trên):** build train.
   - Thêm `build-queue.sh train add <branch> | status [<branch>] | list`. File mới là `scripts/build_infra/queue_train.py` và `tests/unit/test_build_train.py`.
   - **Dựng train:** mỗi lượt của dispatcher kiểm tra điều kiện "≥ 4 nhánh sẵn sàng" hoặc "nhánh sẵn sàng lâu nhất đã chờ 90 phút".
     - Base là sha hiện tại của batch5.
     - Kiểm tra trước, mất vài giây: lấy danh sách file LibreOffice mà các patch của mỗi nhánh đụng tới (dòng `+++`). Nhánh trùng file với nhánh khác bị đẩy sang train sau.
     - Merge lần lượt từng nhánh, đặt driver `merge=union` cho `patches/libreoffice/series` và `l10n/vi-overrides.jsonl` qua `info/attributes` của worktree train. Không commit thay đổi này vào repo.
     - Nhánh nào merge bị xung đột thì loại ngay, không tốn build nào.
     - Push `train/1.0.2-NNN`, submit Linux + Windows với priority 70.
   - **Quy lỗi khi train hỏng, theo thứ tự:**
     1. Pha patch báo lỗi ở file patch nào thì quy cho nhánh sở hữu patch đó. Việc này chắc chắn.
     2. Lỗi biên dịch hoặc link ở file nguồn nào thì quy cho nhánh có patch đụng file đó.
     3. Không xác định được thì chia đôi tập nhánh rồi build lại từng nửa. Với 4 nhánh, tối đa 2 vòng, khoảng 1 giờ.
   - Nhánh bị loại tự động được build riêng. Các nhánh còn lại đi tiếp trong một train mới, nên không bị chặn chờ nhánh hỏng.
   - Dọn nhánh `train/*` cũ hơn 2 ngày.
   - `train status <branch>` trả về train chứa nhánh, đường dẫn output, và kết quả xanh hay đỏ kèm lý do.
4. **Integrator:** batch5 tiếp theo nên là "train xanh gần nhất". Nếu fast-forward batch5 lên đúng commit train thì không phải build lại. Bản build macOS trên GitHub chỉ dispatch cho train hoặc batch đã xanh, tối đa 2 lần mỗi ngày.

### Ước tính hiệu quả
- **Số build:** khoảng 16 train/ngày × 2 nền tảng, cộng khoảng 20% build riêng, tức khoảng 40 build/ngày. Hiện nay là khoảng 200 build/ngày (179 job trong 21 giờ).
- **Thời gian chờ:** hàng đợi Linux gần như trống, nên p90 dưới 15 phút. Thời gian từ "sẵn sàng" đến "có bản build" tệ nhất khoảng 2 giờ, trung bình khoảng 75 phút. Hiện nay là 10,5 + 28 phút ở trung vị, 76 + 28 phút ở p90.
- **Đĩa:** sau Bước 1, `out/` giảm từ 25 GB xuống còn khoảng 5–7 GB.

### Rủi ro
| Rủi ro | Khả năng × mức ảnh hưởng | Cách giảm |
|---|---|---|
| Quy lỗi sai, nhánh vô can bị loại | Trung bình × Cao | Chỉ loại thẳng ở bước quy lỗi 1 và 2 (chắc chắn); còn lại chia đôi. Nhánh bị loại luôn được build riêng để xác nhận trước khi agent sửa |
| Agent bị chặn vì chờ train | Trung bình × Trung bình | Overlay `--modules` (5 phút) vẫn dùng tự do; build riêng được phép trong các trường hợp ở mục 4; train chạy ngay khi đủ 4 nhánh |
| Lỗi khi chạy là do tương tác với nhánh khác trong train | Thấp × Trung bình | Các nhánh vốn sẽ gặp nhau trong batch5, nên phát hiện sớm là tốt. Agent nghi ngờ thì xin build riêng để so |
| Hai patch cùng đụng một file LibreOffice nhưng git không báo xung đột | Thấp × Cao | Bước kiểm tra trước theo file LibreOffice sẽ loại cặp này khỏi cùng một train |
| Lỗi hạ tầng (như sự cố `.mo`) đánh hỏng cả train | Thấp × Cao | Đã có tự requeue khi lỗi hạ tầng; với train, một lần invalidate chỉ phải build lại 1 lần thay vì 28 |

### Hoàn tác
- Bước 1 và Bước 2 đều quay lại được bằng `build-infra-deploy.sh <commit cũ>`, vì mỗi lần triển khai là một bản cố định theo phiên bản.
- Tắt train bằng một khoá trong `config.json` (ví dụ `train_enabled`). Agent khi đó quay lại submit theo nhánh như hiện nay.

### Kiểm thử
- Unit test cho:
  - luật giữ/xoá output mới;
  - chặn build khi commit chỉ đổi test/docs, và trường hợp `--force`;
  - huỷ job sha cũ;
  - dựng train: union `series`, loại nhánh xung đột, kiểm tra trùng file LibreOffice;
  - quy lỗi: patch, biên dịch, chia đôi.
- Kiểm thử thật: 1 train với 3 nhánh đang có (ribbon-adaptive, pdf-toolbar-balance, page-setup-dialog), cộng 1 train cố tình chứa một patch hỏng để xác nhận nhánh đó bị loại và các nhánh còn lại xanh.

### Tiêu chí hoàn thành
Đo trong 24 giờ sau khi bật:
- ≤ 60 build đầy đủ;
- p90 thời gian chờ Linux ≤ 20 phút;
- `out/` ≤ 8 GB;
- 0 nhánh bị loại sai, kiểm chứng bằng build riêng.

## 4. Quy tắc nên gửi cho agent (dùng ngay, kể cả trước khi có train)
1. **Commit chỉ đổi `tests/`, `docs/`, `plans/` hoặc `*.md` thì không submit build.** Dùng bản build mới nhất của nhánh, của batch5 hoặc của train, và chạy test từ checkout.
2. **Khi đang lặp để thử, dùng `--modules <module>`** (overlay khoảng 5 phút). Build gói đầy đủ chỉ khi nhánh sẵn sàng bàn giao.
3. **Mỗi nhánh có tối đa 1 job đang chờ hoặc chạy trên mỗi nền tảng.** Trước khi submit sha mới, huỷ job đang chờ của sha cũ. Không submit lại cùng sha sau lỗi make; đọc log và sửa trước. Lỗi hạ tầng đã được tự động requeue.
4. **Windows chỉ khi thật cần:** nhánh đổi code riêng Windows (`scripts/windows/`, `build-config`, patch đụng `*/win/*` hoặc `_WIN32`), hoặc phép test bắt buộc chạy trên Windows. Còn lại thì kiểm Windows trên bản batch hoặc train.
5. **Priority:** agent dùng 0–50. Mức ≥ 90 dành cho integrator.
6. **Khi có train** (sau Bước 2): nhánh sẵn sàng thì chạy `build-queue.sh train add <branch>`, rồi `train status <branch>` để lấy bản build. Build riêng chỉ khi:
   - nhánh bị loại khỏi train;
   - nhánh thay đổi build system;
   - hotfix khẩn được integrator đồng ý.

## Câu hỏi còn mở
1. Chủ dự án có đồng ý cho hàng đợi push nhánh `train/*` lên origin, và tự xoá các nhánh này sau 2 ngày không? Windows bắt buộc phải lấy commit từ origin.
2. Integrator có chấp nhận lấy "train xanh" làm batch5 không? Nếu có thì không phải build batch5 lại.
3. Chu kỳ 90 phút và ngưỡng 4 nhánh là số tôi chọn; chủ dự án có muốn khác không? Chu kỳ ngắn hơn thì chờ ít hơn nhưng nhiều build hơn.
4. 8 nhánh trong danh sách chưa có trên origin (set-as-default, close-autosave-crash, er6-followups, large-text-layout, backstage-print, picture-table-styles, custom-titlebar, toolbar-two-rows), nên tôi chưa đo được mức chồng lấn của chúng.
5. Số liệu chỉ có 21 giờ. Nên đo lại sau 2–3 ngày, khi Bước 1 đã chạy.
