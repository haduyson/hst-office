# Chi phí tô sáng dòng khi rê chuột (coat list hover) — đo, tìm nguyên nhân, sửa

Cập nhật: 21/11/2026, 10:25 (giờ Sài Gòn). Theo quyết định của chủ dự án lúc 07:59 ngày 21/11: phải đạt ≤ 2 % trước khi lớp áo vào rc/1.0.3.

## Kết luận
- **Mục tiêu ≤ 1,02 chưa đạt, trên cả Linux lẫn Windows.** Theo số đo, cách đo hiện nay không thể đạt mục tiêu này nếu chỉ tối ưu riêng phần tô sáng.
  - **Linux** (headless, bài đo `ListRepaintTimingForTesting`): mỗi lần di chuột, cả danh sách bị vẽ lại. Tổng phần chênh khoảng +45 µs, chia như sau:
    - tô sáng dòng dưới chuột: khoảng 18 µs (~3,4 %);
    - dòng đang chọn: khoảng 16,5 µs (~3 %), có sẵn từ tầng 1, không phụ thuộc vào tô sáng;
    - phần lớp áo còn lại (thanh cuộn…): khoảng 2,3 %.
    - Vì vậy, kể cả khi tô sáng không tốn gì, tỉ số vẫn vào khoảng 1,05.
  - **Windows** (ứng dụng thật trên HST5, đo bằng chu kỳ CPU): khi tắt lớp áo, rê chuột không vẽ lại gì; khi bật, mỗi lần đổi dòng phải vẽ lại hai dòng.
    - Tỉ số đo được là 1,8–2,2.
    - Gần như toàn bộ phần chênh đến từ VCL vẽ lại dòng và đẩy hình ra màn hình, không phải từ hình bo tròn của lớp áo. Sửa phần vẽ của lớp áo không làm số này thay đổi đo được.
- **Commit giao cho integrator: `fix/coat-list-hover-cost-1.0.3` @ `557f4415`.** Đây là bản an toàn, không đổi hình:
  - dòng được invalidate chỉ nằm trong vùng các dòng, không trùm thanh cuộn dọc nữa;
  - thêm test so từng pixel của dòng chọn với hình bo tròn đầy đủ, và test vùng invalidate;
  - cách vẽ giữ nguyên như `0b421de9`.
- **Cách tối ưu đầu tiên (`2fd7c0eb`) đã bị bỏ** vì làm chậm hơn. Nó chỉ khử răng cưa ở hai đầu bo tròn bằng clip, nhưng trên Cairo clip một lần tô tốn 37 µs, so với 16,5 µs khi tô cả hình. `557f4415` đưa phần vẽ về như cũ.
- **Có một bản ứng viên chưa dựng**: `fix/coat-list-hover-cost-caps-1.0.3` @ `5b5fac74`.
  - Cách làm: cắt sẵn hai đầu bo tròn thành đa giác, tô cả hai trong một lần, phần giữa là một hình chữ nhật thường.
  - Ước tính: tô sáng từ ~18 µs xuống ~8 µs (~1,5 %), tức đạt ≤ 2 % nếu chỉ tính riêng phần tô sáng. Ước tính này chưa đo.
  - Để đo cần quick check thứ 3, nên phải có S0 đồng ý (xem phần câu hỏi).

## Cách đo
- **Linux**:
  - `testTreeRowHoverRepaintCost` dùng cùng phương pháp và cùng số mẫu như báo cáo gốc: 500 dòng, 2000 lần di chuột, 400 lần cuộn, đo hai lần lấy min.
  - Thêm một test chẩn đoán `testZzDiagHoverCost`. Test này chỉ có trên nhánh dựng `build/coat-list-hover-cost-diag` và cố ý fail để log in ra số liệu. Trong cùng một tiến trình, nó chạy xen kẽ ba chế độ: tắt / bật với cách vẽ cũ / bật với cách vẽ mới.
  - Job: q261121-094526-2267 (full build, `--no-package`). Log lưu ở `/data/hst-agents/coat-hover/linux-diag-q261121-094526-2267.log`.
  - Job q261121-082808-3be0 (`--modules vcl`) đã hủy theo cảnh báo của S0: trên slot merged-lib, tùy chọn này không dựng lại code vcl.
  - Job q261121-084241-8610 (full build) bị lỗi biên dịch ở test, do thiếu include `AntialiasingFlags`. Lỗi đã sửa ở `b2f482db`.
- **Windows HST5**:
  - Giải nén MSI bằng `msiexec /a` vào `D:\hst-test\coat-hover\{before,after}`, không cài đặt.
  - Script `/data/hst-agents/coat-hover/coat-hover-cost-win.py`:
    - mở Writer, mở deck Styles (một VCL tree list);
    - giữ chuột trên danh sách 12 giây để đo nền;
    - rồi di chuột 3000 lần, mỗi bước 4 px (khoảng 5 bước một dòng), giữa các bước nghỉ 6 ms;
    - đọc `QueryProcessCycleTime` của soffice.bin; chi phí mỗi lần di chuột = (chu kỳ lúc quét − chu kỳ nền quy theo thời gian) / 3000.
  - Chỉ di chuột, không click.
  - Khóa console: 08:35–08:51, 09:31–09:45, 09:52–10:01 (mỗi lượt dưới 20 phút).
  - Tỉ lệ màn hình luôn ở 100 % (AppliedDPI=96, không đổi lần nào).
  - Không dùng HST1, HST3, HST4; không động vào USB token hay máy in.
  - Đã xóa bản giải nén và MSI trên HST5.

## Nguyên nhân (đã chứng minh bằng số đo)

| Đo (Linux headless, svp/Cairo) | Tắt | Bật |
|---|---|---|
| M1 `PaintImmediately` không di chuột | 568–570 µs | 539–594 µs |
| M2 chỉ `MouseMove`, không vẽ (chi phí theo dõi dòng) | 0,24–0,29 µs | 1,34–1,40 µs |
| M5 frame đã vẽ, mỗi lần di chuột chỉ vẽ lại phần bị invalidate | 0,3 µs | 31,5–36 µs |

- **M1:** gọi `PaintImmediately` mà không di chuột vẫn tốn ~570 µs. Vậy trong bài đo, mỗi lần di chuột đều vẽ lại toàn bộ danh sách.
  - Lý do: ở chế độ headless, frame cha không bao giờ được vẽ, nên `mbPaintFrame` luôn đúng.
  - Hệ quả: giả thuyết "invalidate cả danh sách" đúng với bài đo, nhưng không phải lỗi của code tô sáng, vì code này chỉ invalidate hai dòng.
- **M2:** theo dõi dòng chỉ tốn ~1 µs, không đáng kể. Lớp áo đã cache công tắc (`IsSwitchedOn` dùng atomic) và token (`GetPalette` trả tham chiếu static).
- **M3** (một dòng 280×18, 5000 lần):

| Thao tác | µs |
|---|---|
| `DrawRect` thường | 1,8 |
| `DrawListSelection` cũ (tô cả hình), bo hai đầu | 16,5 |
| `DrawListSelection` cũ (tô cả hình), bo một đầu | 20–21 |
| Clip hai đầu (`2fd7c0eb`), bo hai đầu | 37–39 (chậm hơn) |
| Dựng đa giác bo tròn | 0,7 (không đáng cache) |
| Tô khử răng cưa một đa giác đã dựng sẵn | 12,3 |
| Push/Pop cùng bật/tắt khử răng cưa | 0,06 |

- **M4** (bài đo của báo cáo, 5 vòng xen kẽ):
  - tắt: trung vị 542,6 µs (min 522);
  - bật với cách vẽ cũ: 582,6 µs, tức **×1,074** (min ×1,065);
  - bật với clip: 602,0 µs, tức ×1,109.
  - Nhiễu giữa các vòng là ±5–8 % (bản tắt dao động 522–560 µs), lớn hơn cả biên 2 %.
- **Dòng in chính thức** của test, cùng phương pháp, trên binary có clip (QC2): di chuột 604,5 µs so với 526,1 µs khi tắt. Trước đó (`0b421de9`): 590,4 µs so với 541,5 µs (+9,0 %).
- **Bản "red"** cũ (q261120-233551-e5d4, không có tô sáng và không vẽ dòng chọn): 572,9 µs so với 560,0 µs, tức +2,3 %. Đây là sàn của phần lớp áo còn lại.

## Windows HST5 (chu kỳ CPU mỗi lần di chuột, nghìn chu kỳ)

| Lượt | Ảnh | Tắt | Bật | Bật/Tắt |
|---|---|---|---|---|
| Phiên 1 (máy rảnh, 3 vòng) | trước (7dc968e4) | 418 / 423 / 421 | 805 / 811 / 791 | **1,91** |
| Phiên 3 (máy rảnh, xen kẽ, 2 vòng) | trước | 412 / 483 | 785 / 806 | 1,78 |
| Phiên 3 | sau (clip + vùng dòng, c22f2b45) | 384 / 399 | 877 / 808 | 2,15 |

- Phiên 2 bị loại: HST5 đang dựng batch-04 với `-j28`, có một lượt quét kéo dài 149 giây.
- Mỗi lần đổi dòng tốn thêm ~1,7–2,2 triệu chu kỳ, tức khoảng 0,7–0,9 ms ở 2,4 GHz.
  - Hình bo tròn chỉ là một phần nhỏ trong số đó.
  - Bỏ vẽ lại thanh cuộn và đổi cách tô không làm thay đổi đo được (dao động ±10 %).
- Chưa đo trên Windows: bản cuối `557f4415` (phần vẽ như bản trước, chỉ khác vùng invalidate) và bản ứng viên.

## Kiểm pixel (Windows HST5, 100 %, script `coat-controls-shots.py`)
- Các trường hợp kiểm: styles, styles-hover, navigator, mỗi trường hợp ở sáng và tối. So sánh bằng `/data/hst-agents/coat-hover/compare-shots.py`, chỉ trên vùng sidebar (692,216 340×538).
- Kết quả:
  - **trước lần 1 với trước lần 2: giống hệt** 6/6 ảnh. Đây là mức nhiễu nền. Bên ngoài sidebar, ảnh khác nhau vì banner ribbon quảng cáo đổi nội dung.
  - **trước với sau (bản clip): giống hệt từng pixel** 6/6 ảnh. Ảnh styles-hover có cả dòng dưới chuột lẫn dòng đang chọn.
- Ảnh lưu ở `/data/hst-agents/coat-hover/win/shots-{before1,before2,after}/`.
- Bản cuối `557f4415` vẽ đúng như bản trước, nên giống pixel theo cấu tạo. Trên svp, test `testListSelectionPixelsMatchTheWholeRoundedShape` so từng pixel ở 7 chiều cao × 9 chiều rộng × 4 kiểu đầu, và đạt (QC2).
- Không chụp ở 125 %, để khỏi phải đổi tỉ lệ màn hình.
- Không chụp trên Linux: danh sách gtk3 do GTK vẽ, không đi qua code đã sửa. Vì thế tôi không dựng gói Linux, để giữ số lần build tối thiểu.

## Commit và patch
- **`fix/coat-list-hover-cost-1.0.3`** (đã push), tách từ `0b421de9`:
  - `2fd7c0eb` perf: clip hai đầu bo tròn, kèm vùng invalidate chỉ gồm các dòng;
  - `b2f482db` test: thêm include còn thiếu;
  - `557f4415` fix: bỏ clip, giữ vùng invalidate và các test. **Integrator lấy commit này.**
- Patch vẫn chỉ là `hst-ui-skin-tier1-controls2.patch`, không thêm patch mới. Đã dry-run cả series ở fuzz 0 trên lõi 26.8.3.1 nguyên bản: không fuzz, không lỗi. Chỉ có các file translations/dictionaries không có trong tarball lõi là bị bỏ qua.
- **Test** (QC2, q261121-094526-2267, cùng mã nguồn ngoài phần vẽ):
  - `CppunitTest_vcl_hst_coat_controls2`: 16/16 test thật đạt. Chỉ test chẩn đoán fail, và fail là cố ý.
  - `CppunitTest_vcl_hst_coat`: đạt.
- **Các nhánh dựng (không merge)**:
  - `build/coat-list-hover-cost` @ `172c0136`: bản green của 557f4415;
  - `build/coat-list-hover-cost-diag` @ `7d92349a`;
  - `build/coat-list-hover-cost-caps-diag` @ `b8f594db`: ứng viên kèm chẩn đoán, chưa submit.
- **MSI đã dùng để đo**: q261121-085606-b0f4 (c22f2b45, bản clip). Bản này không trùng với bản cuối.
- Worktree `/home/wt/coat-hover` đã xóa. Không còn tiến trình nào do tôi khởi chạy.

## Câu hỏi cần chủ dự án / S0 quyết định
1. **Thước đo.** Ngân sách 2 % nên tính cho phần nào: riêng tô sáng (lớp áo bật có tô sáng, so với lớp áo bật không tô sáng), hay toàn bộ lớp áo trên danh sách (bật so với tắt)? Theo cách thứ hai, dòng chọn và thanh cuộn của tầng 1 đã chiếm ~5 %, nên không thể đạt.
2. **Windows.** Trong ứng dụng thật, khi lớp áo tắt thì rê chuột không vẽ gì, nên một tô sáng nhìn thấy được không thể đạt 1,02. Có chấp nhận chi phí một lần vẽ lại hai dòng mỗi lần đổi dòng (~0,8 ms trên HST5) không? Nếu không, các lựa chọn là bỏ tô sáng trên Windows, hoặc tối ưu đường vẽ dòng của VCL (`SvImpLBox::Paint` đang vẽ thêm 2 dòng nằm ngoài vùng cần vẽ), nhưng việc này động vào mọi danh sách.
3. **Bản ứng viên.** Có cho chạy quick check thứ 3 trên `build/coat-list-hover-cost-caps-diag` không? Nếu đạt, cần thêm một MSI để chụp kiểm pixel trên Skia.

## Bổ sung 11:25: quick check thứ 3 cho bản ứng viên caps (5b5fac74), đo theo tiêu chí của chủ dự án lúc 10:23
Tiêu chí: **chỉ tính riêng tô sáng**, không quá 2 % của mức nền khi tắt lớp áo trên bài đo Linux, và dưới 1 ms cho mỗi lần đổi dòng trên Windows.

**Kết luận: caps KHÔNG đạt, và còn chậm hơn bản `557f4415` trên Linux.** Đề xuất giữ `557f4415`. Bản này cũng chưa đạt tiêu chí Linux; trên Windows thì ở sát ngưỡng 1 ms.

### Linux
Job q261121-101713-4f91, full build `--no-package`.
- Kết quả test:
  - `CppunitTest_vcl_hst_coat_controls2`: 16/16 test thật đạt, kể cả test so pixel trên svp; chỉ test chẩn đoán fail (cố ý).
  - `CppunitTest_vcl_hst_coat`: đạt.
- Log: `/data/hst-agents/coat-hover/linux-diag-caps-q261121-101713-4f91.log`.
- Đo M3: dòng 280×18, 5000 lần, hai lượt đo.

| Bản | Hình bo tròn | Cộng `DrawRect` nền | % so với tắt (trung vị 558,2 µs) |
|---|---|---|---|
| `557f4415` (tô cả hình) | 14,6–14,9 µs | 16,4–16,7 µs | **2,9–3,0 %** |
| caps | 28,9–30,9 µs | 30,6–32,7 µs | **5,5–5,9 %** |

- Mỗi lần di chuột trong bài đo, dòng tô sáng được vẽ một lần (vì cả danh sách vẽ lại), nên phần tô sáng chính là "hình bo tròn + `DrawRect` nền".
- Caps chậm hơn vì cắt đa giác (`clipPolygonOnRange`) rồi tô hai đa giác nhỏ có đường cong trên Cairo, tốn hơn tô một hình.
- Phần tô khử răng cưa của một đa giác dựng sẵn đã chiếm 12–16,5 µs, tức ~2,2–3 % tính riêng. Muốn ≤ 2 % thì phải bỏ hẳn bước tô khử răng cưa cả hình, ví dụ cache sẵn hai góc dưới dạng bitmap. Cách này có nguy cơ lệch ±1 ở pixel viền và chưa thử.
- M4, 5 vòng xen kẽ, tỉ số lớp áo bật/tắt (đây không còn là tiêu chí):

| Bản | Trung vị | Min |
|---|---|---|
| cũ | ×1,071 | ×1,083 |
| caps | ×1,108 | ×1,082 |

- Dòng in chính thức của test: 615,6 µs so với 547,2 µs khi tắt.

### Windows HST5
- Điều kiện đo: deck Styles, 3000 lần di chuột, xen kẽ 2 vòng. Khóa console 11:07–11:18. Tỉ lệ màn hình 100 %. Máy rảnh vì MSI đã dựng xong lúc 10:58.
- Bản "trước" là MSI 7dc968e4. Phần vẽ của nó giống `557f4415`; chỉ khác vùng invalidate.
- Số dòng: mỗi dòng cao ~32 px, tức 8 lần di chuột cho một dòng, ~375 lần đổi dòng mỗi lượt quét.
- Chi phí mỗi lần đổi dòng gồm toàn bộ việc vẽ lại hai dòng, không chỉ hình tô sáng.

| Bản | Tắt (k chu kỳ/lần di chuột) | Bật | Bật/Tắt | Mỗi lần đổi dòng |
|---|---|---|---|---|
| trước | 366 / 356 | 600 / 724 | 1,83 | 2,41 M chu kỳ = **1,0 ms ở 2,4 GHz** (0,73 ms ở 3,3 GHz turbo) |
| caps | 396 / 440 | 669 / 708 | 1,65 | 2,17 M chu kỳ = **0,90 ms ở 2,4 GHz** (0,66 ms ở 3,3 GHz) |

- Độ nhiễu giữa các vòng là ±10–20 %. Vì vậy chênh lệch giữa caps và trước nằm trong nhiễu.
- Cả hai bản đều ở ngay ngưỡng 1 ms, tùy cách quy chu kỳ ra thời gian.
- MSI: q261121-101716-4761 (5bf7bf5f).

### Pixel (HST5, 100 %, sáng và tối; styles, styles-hover, navigator; so caps với ảnh trước, vùng sidebar)
- Cả 6 ảnh đều khác, nhưng chỉ **2–8 pixel mỗi ảnh**, đều là pixel ngoài cùng ở góc bo tròn, mỗi kênh lệch ≤ 4/255.
  - Ví dụ sáng: (255,255,255) thành (251,252,254) tại x=282 trên dòng chọn; tối: (25,25,25) thành (24,24,25).
  - Navigator: 8 pixel ở 4 góc của dòng chọn.
- Mắt thường không thấy, nhưng không giống hệt từng pixel.
- Ảnh cắt phóng 10×, trái là trước, phải là caps: `/data/hst-agents/coat-hover/win/caps-delta/*-before-vs-caps-x10.png`.
- Ảnh gốc: `/data/hst-agents/coat-hover/win/shots-caps/`.

### Dọn dẹp
- Đã xóa bản giải nén và MSI trên HST5, đã mở khóa console.
- Đã xóa worktree.
- Nhánh `build/coat-list-hover-cost-caps` @ `5bf7bf5f` và `build/coat-list-hover-cost-caps-diag` @ `b8f594db` chỉ dùng để dựng, không merge.
