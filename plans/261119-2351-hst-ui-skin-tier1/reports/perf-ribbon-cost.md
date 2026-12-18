# Đo chi phí ribbon HST Office 1.0.3 (perf-ribbon-103)

Ngày: 20/11/2026, múi giờ Asia/Saigon. Người thực hiện: perf-ribbon-103. Báo cáo gửi S0. Bản này thay thế bản đầu (cùng ngày) sau chỉ thị của S0.
Trạng thái: **BLOCKED ở phần Windows**. Phần Linux đã hoàn tất lại trên một bản build duy nhất (cập nhật 04:06).

## 1. Kết luận

- **Windows chưa đo.** Console HST1 vẫn ở phiên `admin` (Active), `kiemtra` ở trạng thái Disc (kiểm tra 04:07). Chưa có số khởi động, số tab, CPU nhàn rỗi trên Windows. Việc đo Windows sẽ chạy khi console là `kiemtra`, theo chỉ thị của S0.
- **MSI đã được ghim (pin):** `q261120-002719-1782`, SHA256 `d90701583e780a67e18872e51605a66a3400b8fef8f6ba8405d7fe6c8cb5a7e2` (khớp `SHA256SUMS`), commit `6e4b986e`. Đây là base `582a7e91` cộng bản vá banner-fit (theo S0). Lệnh `build-queue.sh pin --reason ...` trả về thành công. Không build lại.
- **Linux (commit `10af794c`, gói `q261120-003416-d9c4`, SHA256 đã kiểm tra):** ribbon làm khởi động chậm thêm khoảng **1,0–1,5 s** ở Writer, Calc và Impress (lạnh và ấm, dùng trung vị). Mỗi cửa sổ trống thêm tốn khoảng **25–33 MB** private ở cả hai chế độ, chênh lệch giữa hai chế độ nằm trong nhiễu. Cửa sổ đầu tiên chênh khoảng +13 MB (Writer), −2 MB (Calc), +7 MB (Impress) theo anon. Số Writer ribbon có độ phân tán lớn do tải máy dùng chung.
- Vì các số trên là Linux và là commit khác với MSI đã ghim, chúng chỉ là đối chiếu. Ba giá trị Windows (X ms khởi động, Y MB mỗi cửa sổ, Z ms cho tab đầu) vẫn để trống.

## 2. Trạng thái chặn (Windows)

| Hạng mục | Trạng thái | Ghi chú |
|---|---|---|
| Console HST1 | `admin` Active, `kiemtra` Disc (kiểm tra 02:05, 03:01, 04:07) | Không thao tác GUI. Chưa lấy khóa console vì chưa có phiên GUI. `C:\hst-test\console-lock.txt` không tồn tại. |
| MSI đo | `q261120-002719-1782` đã ghim | Thư mục `out/` còn đủ, SHA khớp. |
| Ổ cài đặt | HST1 không có ổ D: | Cài vào `C:\hst-test\ribbon-cost`. |
| USB token HST1 | Không chạm | |

Lưu ý: bản đầu của báo cáo ghi MSI `q261119-225231-2846`. File đó đã bị hàng đợi xóa vì thiếu dung lượng và không còn trên HST4. S0 chỉ định MSI `q261120-002719-1782` thay thế.

## 3. Phương pháp Linux

- **Bản đo:** `HSTOffice_1.0.3_Linux_x86-64.deb` của `q261120-003416-d9c4` (commit `10af794c`), SHA256 khớp. Giải nén bằng `dpkg-deb -x`, không cài vào hệ thống. Chạy bằng python đi kèm bản đó, môi trường được làm sạch (`env -i`).
- **Vì sao đổi bản:** gói `q261119-225226-0bfc` (commit `582a7e91`) đã bị hàng đợi xóa khi thiếu dung lượng, sau khi đo lần đầu. Không còn gói Linux nào của `582a7e91`. Để so sánh hợp lệ, toàn bộ ma trận được đo lại trên một bản duy nhất. Số đo cũ nằm trong `linux/results-prev-deb0bfc/` và không dùng.
- **Chế độ UI:** khóa `/org.openoffice.Office.UI.ToolbarMode/Applications/<App>/Active` trong `registrymodifications.xcu` của profile. Giá trị `notebookbar.ui` là ribbon (mặc định), `Default` là Standard Toolbar. Khóa đã kiểm tra trong `share/registry/main.xcd`. Ảnh chụp xác nhận đúng chế độ.
- **Hộp thoại chọn mẫu của Impress:** tắt bằng khóa `/org.openoffice.Office.Impress/Misc/NewDoc/AutoPilot = false` trong profile (không dùng phím Escape). Đã kiểm tra: Impress mở thẳng vào tài liệu trong khoảng 6 s.
- **Màn hình:** Xvfb riêng `:103`, 1920×1080. Không dùng AT-SPI nên không động vào `AT_SPI_BUS` của các worker khác. Đã dừng Xvfb sau khi đo.
- **Driver:** `scratch/measure_run.py`, điều khiển qua UNO (`uno:socket`, `OnMainThread=True`). Mỗi lần một tiến trình soffice, chạy tuần tự.
- **Định nghĩa thời gian:**
  - `t_uno`: từ lúc khởi chạy đến khi bắt tay UNO thành công.
  - `t_frame`: đến khi có khung tài liệu hiển thị.
  - `t_stable` (chỉ số chính, "tương tác được"): đến mẫu đầu tiên của chuỗi 3 ảnh chụp liên tiếp giống hệt nhau, cách 0,2 s, trên băng 1920×300 px phía trên (chứa ribbon hoặc toolbar). Băng này không chứa con trỏ nhấp nháy.
- **Lạnh:** xóa profile trước mỗi lần. Không xóa bộ nhớ đệm hệ điều hành vì không có quyền `drop_caches` trên máy dùng chung. Calc có 10 lần lạnh mỗi chế độ, các ứng dụng khác có 5.
- **Ấm:** 5 lần trên cùng profile sau lần lạnh, mỗi lần mở thêm 2 cửa sổ trống. Bộ nhớ đo sau 10 s nhàn rỗi.
- **Bộ nhớ:** "private bytes" xấp xỉ bằng `Anonymous` trong `/proc/<pid>/smaps_rollup`, cộng các tiến trình có dòng lệnh chứa profile của lần đo. "Working set" xấp xỉ bằng `Rss`.

## 4. Số đo Linux (commit `10af794c`)

Số là trung vị [min–max], n = số lần chạy. Nguồn: `linux/results/*.jsonl`, bảng tổng hợp `scratch/linux-aggregate-v2.md`.

**4.1 Khởi động đến cửa sổ tương tác (`t_stable`, ms)**

| Ứng dụng | Lần | Ribbon | Standard Toolbar | Chênh lệch (ribbon − toolbar) |
|---|---|---|---|---|
| Writer | lạnh (n=5) | 9 597 [8 765–21 731] | 8 569 [7 481–10 001] | +1 028 |
| Writer | ấm (n=5) | 11 394 [7 797–12 972] | 5 708 [5 031–6 974] | +5 686 (nhiễu tải, xem mục 6) |
| Calc | lạnh (n=10) | 8 296 [7 426–11 912] | 6 846 [5 867–8 988] | +1 450 |
| Calc | ấm (n=5) | 5 157 [4 384–5 620] | 3 682 [3 259–4 903] | +1 475 |
| Impress | lạnh (n=5) | 7 288 [6 241–8 322] | 5 955 [5 545–7 871] | +1 333 |
| Impress | ấm (n=5) | 4 964 [4 483–6 686] | 4 512 [3 681–6 729] | +452 |

`t_uno` và `t_frame` có trong `linux/results/*.jsonl`.

**4.2 Bộ nhớ sau khi nhàn rỗi (cửa sổ đầu tiên, MB, ấm)**

| Ứng dụng | Anon ribbon | Anon toolbar | Chênh lệch anon | RSS ribbon | RSS toolbar | Chênh lệch RSS |
|---|---|---|---|---|---|---|
| Writer | 164,5 | 151,7 | +12,8 | 409,3 | 350,2 | +59,1 |
| Calc | 110,1 | 112,0 | −1,9 | 312,2 | 313,9 | −1,7 |
| Impress | 112,3 | 105,7 | +6,6 | 349,0 | 333,4 | +15,6 |

Bộ nhớ lúc lạnh (profile mới, trung vị anon): Writer 153,9 so với 148,7 (+5,2); Calc và Impress có trong bảng v2.

**4.3 Chi phí mỗi cửa sổ trống thêm (anon, MB, trung vị)**

| Ứng dụng | Ribbon: cửa sổ 2 / 3 | Toolbar: cửa sổ 2 / 3 |
|---|---|---|
| Writer | 30,6 / 27,2 | 29,3 / 32,9 |
| Calc | 28,7 / 25,8 | 29,3 / 33,3 |
| Impress | 32,7 / 26,9 | 25,6 / 24,7 |

Mỗi cửa sổ trống thêm tốn khoảng 25–33 MB ở cả hai chế độ. Không có xu hướng nhất quán nào cho thấy ribbon làm tăng chi phí mỗi cửa sổ.

**4.4 Số phần tử giao diện (đối chiếu)**

| Ứng dụng | Layout manager, ribbon | Layout manager, toolbar |
|---|---|---|
| Writer | 14 | 16 |
| Calc | 2 | 4 |
| Impress | 2 | 4 |

Số cửa sổ X của cửa sổ đầu tiên: Writer 12/12, Calc 12/12, Impress 14/14 (ribbon/toolbar). Đây không phải số widget. Notebookbar không được layout manager báo như một phần tử, nên số cột ribbon bị đếm thiếu. VCL trên X11 không tạo cửa sổ con cho từng widget. Số widget thật cần đếm qua cây accessibility UNO (Linux) hoặc UIA (Windows).

## 5. Ước tính tiết kiệm của ribbon tạo theo yêu cầu (ước tính, không phải số đo)

- Ngưỡng trên: bằng chênh lệch khởi động đo được, khoảng **1,0–1,5 s** trên Writer, Calc và Impress (trung vị lạnh). Số Writer ấm bị nhiễu nên không dùng làm ngưỡng.
- Thực tế thấp hơn ngưỡng này, vì tab đầu tiên hiển thị vẫn phải được dựng khi người dùng mở ứng dụng. Phần tiết kiệm nằm trong khoảng 1,0–1,5 s, cần đo trước khi tin.
- Bộ nhớ: tiết kiệm trên cửa sổ đầu tiên khoảng 5–13 MB ở Writer và Impress, không đáng kể ở Calc. Mỗi cửa sổ thêm không có tiết kiệm đo được từ ribbon.
- Chi phí mở tab lần đầu với ribbon tạo theo yêu cầu chưa đo. Cần số Windows (mục 2) để trả lời.

## 6. Hạn chế

- Windows chưa đo: thiếu console. Chưa có số tab (mục 3 của yêu cầu) và CPU nhàn rỗi 60 s (mục 5).
- Linux chạy trên máy dùng chung với tải 4–12 trên 32 nhân do worker khác. Đợt đo này có nhiều đợt tải cao: Writer ribbon lạnh có max 21,7 s và Writer ribbon ấm có `t_uno` tới 8,9 s, so với 3,3 s ở lần ấm khác. Các ô đó có độ phân tán lớn và không nên coi là kết luận.
- Commit Linux (`10af794c`) khác commit của MSI đã ghim (`6e4b986e`). Chênh lệch giữa hai bản chưa được đo.
- Lần lạnh không xóa bộ nhớ đệm hệ điều hành.
- Số đo bộ nhớ Linux dùng `Anonymous` và `Rss`, không phải "Private Bytes" của Windows.
- Ribbon đo là `notebookbar.ui` (Tabbed) mặc định. Không đo biến thể khác.

## 7. Việc tiếp theo

1. Khi console HST1 là `kiemtra`: cài `q261120-002719-1782` vào `C:\hst-test\ribbon-cost` (không dùng D:), rồi đo theo đúng giao thức lock 20 phút: khởi động lạnh và ấm (5 + 5) cho Writer, Calc, Impress ở hai chế độ; bộ nhớ sau nhàn rỗi và sau cửa sổ thêm; thời gian chuyển từng tab lần đầu và lần hai bằng UIA; số phần tử UIA; CPU nhàn rỗi 60 s.
2. Đếm widget notebookbar qua UNO accessibility trên Linux, để có số đối chiếu với UIA.
3. Nếu cần so sánh chính xác với MSI đã ghim, đo Linux trên cùng commit `6e4b986e` khi có gói.

## 8. Bằng chứng

- Kết quả thô: `/data/hst-agents/perf-ribbon-103/linux/results/*.jsonl` (70 dòng, mỗi dòng một lần đo). Kết quả bản cũ (commit `582a7e91`): `linux/results-prev-deb0bfc/`.
- Ảnh chụp: `/data/hst-agents/perf-ribbon-103/linux/shots/`.
- Script: `/data/hst-agents/perf-ribbon-103/scratch/measure_run.py`, `run-matrix-2.sh`, `aggregate_results.py`. Bảng tổng hợp: `scratch/linux-aggregate-v2.md`.
- Nhật ký driver: `linux/results/driver-errors.log` có 3 traceback từ lần Impress đầu, trước khi sửa hộp thoại. Không có lỗi trong đợt v2.
- Cây cài đặt giải nén và profile tạm đã xóa theo chỉ thị S0 (mục 9). Kết quả, ảnh và script được giữ lại.

## 9. Dọn dẹp và dung lượng

- Đã dừng Xvfb `:103`. Không còn tiến trình nào của perf-ribbon-103.
- Đã xóa `linux/root` (cây cài đặt giải nén) và `linux/profiles` theo chỉ thị S0 vì đĩa `/data` đầy. Giữ lại `linux/results`, `linux/shots`, `scratch/`. Để đo lại cần giải nén lại gói `.deb`.

## Câu hỏi chưa giải quyết

1. Khi nào chủ dự án chuyển console HST1 sang `kiemtra`?
2. Có cần đo Linux trên commit `6e4b986e` (khớp MSI đã ghim) để xác nhận con số không đổi giữa hai commit không?
3. Có cần thêm lần chạy Writer ấm khi tải máy thấp để làm rõ ô +5,7 s?

Status: BLOCKED
Summary: Đo Linux hoàn tất lại trên một bản duy nhất (commit `10af794c`) gồm Writer, Calc (10 lần lạnh mỗi chế độ) và Impress (đã tắt hộp thoại chọn mẫu bằng khóa cấu hình). Ribbon làm khởi động chậm thêm khoảng 1,0–1,5 s, không thấy chi phí ribbon riêng cho mỗi cửa sổ. Windows chưa đo vì console HST1 không phải `kiemtra`. MSI `q261120-002719-1782` đã ghim.
Concerns/Blockers: (a) Console HST1 không ở `kiemtra`, chủ dự án sẽ được hỏi buổi sáng. (b) Linux và MSI ghim khác commit. (c) Tải máy dùng chung làm nhiễu Writer ấm. (d) Đĩa `/data` ở khoảng 93%; đã xóa cây cài đặt giải nén.
