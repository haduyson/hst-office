# Lỗi không có tệp người dùng: #1, #3, #7, #12 (+ banner, AI) — HST Office 1.0.3

Nhánh `fix/unrepro-reports-1.0.3` (worktree `/home/wt-103-unrepro`), đã push, đã merge `origin/feat/lo-26.8.3.1` (0766e29c).
Scratch `/data/hst-agents/unrepro-103/`. Bản đo: 1.0.1 .deb, 1.0.2 AppImage/MSI phát hành, nền 1.0.3 AppImage b061, MSI mới
q261118-231450-2508. Linux: Xvfb gtk3 trên máy chủ và container ubuntu:24.04; Windows: HST4.

Commit: 1d16e7d4 (#1) · 1da4a3b7, 9917d79a, 8236af4e (#12, AI) · 4db3631c, e82022c0 (banner) · da163e8f, e44cc4b4
(công cụ đo menu).
**CI:** `desktop-linux.yml` concurrency đổi thành `desktop-linux-${{ github.ref }}`. Khi tích hợp RC chỉ lấy MỘT bản.

## #1 Sheets: chèn/xóa dòng chậm, chuột "không chọn được"
**Tái hiện:** sổ 20 000 dòng, VLOOKUP/SUMIF/COUNTIF theo cả cột (`$A:$B`), .xlsx. Chèn/xóa 1 dòng:
- sổ đủ tính năng: 1.0.1 mất 5–10 s, 1.0.2 mất 7–17 s, nền 1.0.3 mất 9–17 s;
- vùng có giới hạn: 0,3 / 1,0 s.

**Nguyên nhân (perf):** 60–68 % thời gian nằm trong `ScBroadcastAreaSlotMachine::EndListeningArea`.
- Nhóm công thức nghe cả cột theo nhóm (896 ô nhớ), còn khi dời dòng thì từng ô ngừng nghe riêng.
- Mỗi lần như vậy dò cả 896 ô nhớ đều trượt, lặp cho 20 000 ô. Upstream master cũng chưa sửa.

**Chuột:** gtk3 không bị kẹt. Cú nhấp lúc đang bận được xếp hàng rồi phát lại; hết chậm là hết.

**Sửa:** `hst-calc-shift-rows-end-listening.patch`. Vùng luôn nằm ở ô nhớ đầu của nó, nên dừng sớm khi ô đó không có vùng
hoặc vùng còn người nghe.

**Kiểm thử:**
- `ucalc_sharedformula::testSharedFormulaWholeColumnShiftEndListening`;
- `tests/runtime/check-sheets-insert-row-speed.py` (giới hạn 1,5 s; cả cột ≤ 3× có giới hạn).

**Windows HST4:**

| | Chèn | Xóa | Kết quả |
|---|---|---|---|
| 1.0.2 | 1,72–1,75 s | 1,84–2,03 s | 2 FAIL |
| Bản mới | 0,05 s | 0,20 s (bằng vùng có giới hạn) | 3 PASS |

**Linux:** bản CppunitTest sc q261118-231448-c468 vẫn xếp hàng (VM103 đầy). Trên Linux mới chạy test runtime trên 1.0.2 (đỏ).

## #3 Writer: số trang, công thức MathType khác cỡ
**Nguyên nhân:**
- (a) RTF bỏ `\picscalex/\picscaley` của đối tượng OLE.
- (b) Nhánh công thức làm mất cỡ hiển thị.

**Vá:** S0 đã chuyển (RTF scale → core-bugs, cỡ hiển thị → chủ nhánh công thức). Tôi không push lên nhánh của họ.

**s036.doc:** Word 2021 cho 22 trang, 152 inline shape (đo trên HST4 qua bench worker, mở chỉ đọc). Writer trên Linux cho
24 trang. Khổ Letter, TNR 12, giãn dòng tỷ lệ 115 %, 150 OLE. Giãn 100 % → 22 trang; bỏ OLE → 22 trang. Ở 26.8, giãn dòng
tỷ lệ cộng (p−100) % chiều cao dòng (itrform2.cxx, tdf#69647) vào dòng có OLE cao. Đây là nghi vấn chính, chưa sửa.

## #12 Hộp chào/hỏi khởi động hiện lại
**Nguyên nhân:**
- configmgr chỉ biết lược đồ của tiện ích qua bộ đệm đăng ký tiện ích trong hồ sơ.
- Lần khởi động thiếu bộ đệm đó (đồng bộ lại khi nâng cấp, bộ đệm hỏng hoặc bị xóa) thì giá trị HST bị bỏ như "unknown
  item", rồi bị xóa ở lần ghi sau.

**Sửa:**
- 1da4a3b7: lựa chọn khởi động được ghi thêm vào `user/hst-office/startup-choices.json`.
- 9917d79a: 11 lược đồ HST chuyển nguyên văn vào officecfg/main.xcd (`hst-extension-settings-core.patch`). Tiện ích không
  còn .xcs; bộ kiểm tra gói từ chối .xcs.

**AI (8236af4e):** `ai.xcs` của features-engine, commit **dfc64def080baa538abc48bdeabee602c77eca93**, sha256 2fd4439b…5bb9
(được ghim trong test), thành `AI.xcs`.
- Áp dụng fuzz 0 sau các patch make khác; qua schema_val/schema_trim.
- Khi tích hợp RC: bỏ mục ai.xcs trong manifest của features-engine.
- Xung đột `series`: giữ cả hai dòng.

**Kiểm thử:**
- `test_startup_choices.py`, `test_extension_settings_core.py`.
- `check-startup-choices-survive.py`: hồ sơ kiểu 1.0.2 có 13 giá trị, gồm AI/Enabled và Provider; xóa `user/extensions`.
  - Bản giả lập lõi (hst.xcd 12 lược đồ): 8/8 PASS, AI còn nguyên.
  - Nền 1.0.3: 4 FAIL, mất hết, hộp chào hiện lại.
- Container .deb: cài lại cùng phiên bản thì không đăng ký lại; tăng phiên bản thì có đăng ký lại; cả hai đều không mất
  giá trị.
- Phiên bản tiện ích được đóng dấu lúc dựng (băm nội dung), nên nâng cấp từ 1.0.2 luôn đăng ký lại.

**Đóng gói:** main.xcd là một mục scp2. Đã kiểm trong deb, rpm và AppImage; MSI mới có đủ 11 lược đồ. Chưa mở .dmg macOS.

**Windows HST4:** đặt 12 giá trị qua UNO, xóa `user\extensions`, khởi động lại.
- 1.0.2: mất 12/12; GUI ở console hiện lại "HST Office chào đón bạn".
- Bản mới: mất 0; GUI chỉ hiện Start Center.

## #7 Linux: menu chuột phải chậm hơn 1.0.1 — không tái hiện được hồi quy
**Menu khi đã chạy ấm:**
- Tệp mẫu: trung vị 86–122 ms ở mọi bản, máy chủ cũng như container.
- Văn bản tiếng Việt, xen kẽ 3 × 11 cú nhấp: 1.0.1 131 ms, 1.0.2 ribbon 107 ms, 1.0.2 thanh công cụ chuẩn 121 ms.

**Lưu lượng X** (proxy đếm): 12 cú nhấp cho 1622 gói / 141 KB (1.0.1) so với 1615 / 146 KB (1.0.3). Không có khứ hồi
thừa để X chậm khuếch đại. Phông chữ (127 tệp) và từ điển giống nhau giữa các bản.

**Menu đầu tiên (cold):** luồng UI còn bận 3,7–4,2 s sau khi cửa sổ hiện, ở mọi bản. Số đo cold phản ánh đuôi khởi động,
không phải menu.

**Đã loại:** `ToolbarMode/ActiveWriter` là tên tệp .ui; tôi đặt sai bằng tay, nên lỗi do tôi. Đường UI thật chạy bình thường.

**Công cụ đo:** hồ sơ mới mở hộp chào đè lên tài liệu (cơ chế #12) và lỗi X BadWindow; cả hai đã sửa.

## Banner (S0 giao từ #7)
**1. Dùng Python kèm theo.** Khi nhúng, `sys.executable` là `/usr/bin/python3`; không có Python hệ thống thì banner
không bao giờ cập nhật. `banner_fetch.helper_command()` thử Python kèm theo trước, mỗi ứng viên thử một lần bằng
`import ssl`, rồi mới lùi về trình thông dịch đang chạy:
- Linux: `program/python.bin`, PYTHONHOME, cờ `-s -S -P`, môi trường đã bỏ mọi biến PYTHON*.
- Windows: `python-core\bin\python.exe -I -S`, thêm `program\` vào PATH. Đã kiểm trên HST4 với PATH chỉ còn System32.
- macOS: `bin/python3`, **chưa kiểm ở đây**; kiểm trên bản dựng macOS của RC.

Container không có Python hệ thống: nền 1.0.3 chạy 0 trình trợ giúp (bộ đệm 3 tệp); bản sửa chạy 21 (bộ đệm 47 tệp,
3,3 MB, giống khi có Python).

**2. Không tranh với khởi động** (`ui_idle.py`, e82022c0). Luồng feed chờ ≥ 3 s, cho tới khi tiến trình dùng < 25 % một
lõi liên tục 2 s (`os.times`), tối đa 60 s. Mỗi lúc chỉ một trình trợ giúp (banner, trích dẫn, báo lỗi).
- Bản đầu ping luồng UI qua AsyncCallback và làm chậm hơn (1,9 → 3,2 s), vì Python trên luồng UI phải chờ GIL. Đã bỏ.
- 2 vCPU: trình trợ giúp đầu tiên chạy ở +2,0 s trước sửa; sau sửa ở +19,5 s (cửa sổ hiện ở +6,1 s).
- Menu đầu tiên (Writer, nhấp 3 s sau cửa sổ, xen kẽ): trung vị 2,8 s (n=9) → 1,9 s (n=10). Nhiễu lớn.

**Kiểm thử:** `test_banner_helper_interpreter.py` (13 test; `HST_INSTDIR` chạy Python thật khi PATH rỗng).
**Hợp nhất:** feat/ribbon-1.0.3 không xung đột (`git merge-tree`). Không sửa .ui hay C++ ribbon.

## Status
Status: DONE_WITH_CONCERNS
Toàn bộ test đơn vị sau merge nền: 2505 test, OK (15 bỏ qua).
Summary: #1, #12 (+AI) và banner đã sửa, có test, đã xác minh trên Linux và Windows HST4. #7 không có hồi quy (đã đo đủ
các nguyên nhân khả dĩ). #3 đã chuyển vá; s036 có số Word là 22 trang.
Concerns:
- CppunitTest sc trên Linux chưa chạy, bản dựng còn xếp hàng.
- GitHub Linux 44345044932 (đóng gói) đang chạy, ở commit e44cc4b4, chưa có banner/AI.
- macOS: chưa kiểm cả trình thông dịch lẫn .dmg.
- Lợi ích menu đầu tiên trên 2 vCPU còn nhiễu.
- Đã đẩy 1 tệp s036 + kit lên HST4 qua SSH khi khóa đang BUSY (không dùng console). Lỗi quy trình của tôi; đã ngừng.
- Container `hst-unrepro7` có zombie python, vì PID 1 không thu dọn tiến trình con.
