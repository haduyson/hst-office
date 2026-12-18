# Sổ quy tắc bố cục hộp thoại HST (tầng 3)

Áp dụng cho các phase 10–14 (nới khoảng cách toàn cục, đợt A–D). Giá trị lấy từ token `hst::design::layout` và
`hst::design::space` (`include/vcl/hst/designtokens.hxx`, phase 01 tạo namespace `layout`). Đơn vị là **px
thiết bị cố định** — đây là cách hiểu D3 được chọn: số nguyên trong `.ui` là px thiết bị, và ngưỡng kiểm 4 / 6 px là
px thiết bị ở mọi tỉ lệ. Đo trên gen với `SAL_FORCEDPI=120`, khoảng cách của `.ui` không được nhân theo tỉ lệ chữ
(6 px ở 100 % vẫn là 6 px ở 125 %). Nếu một nền tảng có nhân (Windows 125 % chưa đo), khoảng hở đo được chỉ lớn hơn,
nên ngưỡng cố định vẫn là sàn đúng; không làm tròn. Quyết định chủ dự án đã áp: D2 (vừa màn hình), D3 (hàng 6 px, tối thiểu
4 px), D10 (không tính panel thanh bên), D12 (80 hộp thoại, 4 đợt).

Công cụ kiểm: `tests/unit/test_ui_layout_rulebook.py` (tĩnh, trên `.ui` sau khi áp series) và
`tests/runtime/hst_dialog_layout_check.py` (chạy thật, đọc khung a11y). Mỗi quy tắc dưới đây ghi công cụ nào bắt nó.

## 1. Token

| Token | Giá trị | Bằng | Dùng cho |
|---|---:|---|---|
| `layout::DialogMargin` | 12 | `space::M` | lề trong của hộp thoại và của mỗi trang thẻ (chỉ một lần: hoặc khung, hoặc trang) |
| `layout::GroupGap` | 12 | `space::M` | giữa hai nhóm (khung có tiêu đề) theo chiều dọc |
| `layout::IndentGroup` | 12 | `space::M` | thụt lề nội dung nhóm dưới tiêu đề nhóm |
| `layout::RowGap` | 6 | (D3) | giữa hai hàng điều khiển trong một nhóm |
| `layout::LabelGap` | 6 | | giữa nhãn và điều khiển của nó; giữa ô số và nhãn đơn vị |
| `layout::MinGap` | 4 | `space::XS` | khoảng hở tối thiểu tuyệt đối giữa hai điều khiển có viền, mọi trục, mọi tỉ lệ |
| `layout::ButtonGap` | 4 | | sàn lúc chạy của lớp áo giữa hai nút kề nhau (phase 01, `coat-spacing.cxx`); trong `.ui` các nút vẫn cách 6 |
| — | 24 | `space::XL` | giữa hai khối biểu mẫu song song (hai cột nhóm cạnh nhau) |

`.ui` dùng số nguyên px; không có cách tham chiếu token trong `.ui`, nên giá trị trên được ghi thẳng và công cụ tĩnh
giữ chúng đúng. Mã C++ đặt khoảng cách (hiếm) phải đọc token, không ghi số.

## 2. Khoảng cách

| # | Quy tắc | Giá trị | Kiểm bởi |
|---|---|---|---|
| S1 | Hai điều khiển có viền (ô nhập, ô số, hộp chọn, danh sách/cây/bảng trong khung cuộn, nút, thẻ) kề nhau không bao giờ gần hơn MinGap, cả ngang lẫn dọc | ≥ 4 px ở mọi tỉ lệ | tĩnh `min-gap`; chạy thật `gap` |
| S2 | Hai điều khiển có viền xếp chồng trong một cột lưới hoặc hộp dọc | ≥ RowGap 6 | tĩnh `row-gap`; chạy thật `row-gap` (cảnh báo, `--strict` thành lỗi) |
| S3 | Điều khiển không viền (nhãn, ô đánh dấu, nút chọn) xếp chồng, kể cả một ô đánh dấu sát ô nhập: ≥ MinGap; lưới chỉ có nhãn/ô đánh dấu/nút chọn để 4 (giữ 6 nếu đã là 6), như phase 10 yêu cầu; danh sách gọn có chủ đích ghi ngoại lệ theo từng cặp | ≥ 4 | tĩnh `list-gap` |
| S4 | Giữa nhãn và điều khiển; giữa ô số và đơn vị | LabelGap 6 (cột lưới `column-spacing` 6 hoặc 12) | duyệt ảnh |
| S5 | Giữa các nhóm | GroupGap 12 | duyệt ảnh |
| S6 | Hàng nút cuối hộp thoại: nút cách nhau 6 (`GtkButtonBox` không đặt `spacing` thì bộ công cụ cho 6; D11 giữ 6 trong `.ui`, ButtonGap 4 chỉ là sàn lúc chạy của lớp áo); thân và hàng nút cách 12; hàng nút không nằm trong vùng cuộn | 6 / 12 | tĩnh (hộp nút: dưới 4 là lỗi `min-gap`; 4–5 ngang chưa bắt, duyệt ảnh); duyệt ảnh |
| S7 | Hai khối song song (ví dụ Thụt lề và Giãn cách cạnh bản xem trước) | 24 | duyệt ảnh |

Ngoại lệ có chủ đích (một điều khiển ghép từ hai phần như ô mật khẩu + nút hiện mật khẩu, bàn phím mũi tên, hai điều
khiển thay thế nhau mà mã chỉ hiện một) ghi trong `tests/unit/data/ui-layout-exceptions.json`, mỗi mục một lý do;
khung chứa không có id thì mục phải ghi cặp (`between`). Mục nào không còn khớp phát hiện nào làm bài kiểm đỏ. Không thêm suppression gla11y.

## 3. Nhãn và cột

- **L1** Nhãn căn về đầu dòng (`xalign 0`; với RTL là phía đầu, không phải trái tuyệt đối), đứng phía đầu điều khiển
  của nó; mọi nhãn của một khối dùng chung một cột lưới hoặc
  một `GtkSizeGroup` ngang. Nhãn căn giữa theo chiều dọc với dòng chữ của điều khiển (`yalign 0.5` khi cùng hàng); nhãn
  của danh sách nhiều dòng, và nhãn tự xuống dòng, căn theo dòng đầu (`yalign 0`).
- **L2** Tiêu đề nhóm dùng `type::Strong` (đậm, cỡ thân chữ) — trong `.ui` là thuộc tính `weight bold` có sẵn của
  `GtkFrame` label; không tự đặt cỡ chữ.
- **L3** Đơn vị (cm, pt, %) nằm phía cuối ô số, cách LabelGap; ô số mang đơn vị trong chính nó thì không thêm nhãn.
- **L4** Ô số và ô nhập trong cùng một cột có cùng độ rộng, đủ cho giá trị dài nhất ở 125 % (dấu, phần thập phân,
  đơn vị: dùng `width-chars`, không dùng `width-request` px); không kéo giãn hết chiều ngang (`hexpand` chỉ cho danh
  sách, ô văn bản dài, bản xem trước).
- **L5** Trang trong hộp thoại thẻ: lề DialogMargin một lần; nội dung không chạm cột thẻ bên trái (HST đặt thẻ bên trái).

## 4. Chữ tiếng Việt

- **V1** Không cắt chữ, không "…" trên nhãn (tĩnh `ellipsize` cho hộp thoại trong danh sách; chạy thật `clipped`).
- **V2** Không đặt `height-request` cố định cho nhãn hoặc nút có chữ (tĩnh `label-height`); chiều cao dòng do phông
  quyết định để dấu xếp chồng (Ẩ, Ỗ, ậ) hiện trọn.
- **V3** Chuỗi mẫu "Ẩn Ỗ Ữ Ặ ậ ỷ" hiện trọn ở 100 % và 125 %, sáng/tối, Windows (VCL), Linux (gtk3, gen) và macOS
  (ảnh chụp theo ma trận của plan). Mẫu được dựng ở cả hai dạng NFC (dựng sẵn) và NFD (ký tự gốc + dấu kết hợp): hai
  dạng phải cho cùng hình, không có ô vuông hay dấu rời (phông thay thế không đủ dấu). Hộp nhãn thấp hơn chiều cao dòng
  2 px với chữ có chữ hai dấu (Ẩ, ặ, ế…), hoặc hơn 2 px với mọi chữ, là lỗi `clipped` (gen: "Thay thế bằng:" thấp 2 px
  bị cắt dấu); thấp hơn 1 px, hoặc 2 px không có chữ hai dấu, là cảnh báo `tight` ("Hướng" thấp 1 px vẫn vẽ trọn).
  Hộp khung a11y không chứng minh được hình vẽ (phông thay thế, dấu kết hợp): phần đó duyệt bằng ảnh.
- **V4** Giữ phông giao diện của nền tảng và chuỗi thay thế; không ép phông trong `.ui`.
- **V5** Chuỗi dịch không đổi trong phase 10–14; đề xuất đổi chữ ghi vào báo cáo đợt, phase 15 áp
  (`l10n/vi-overrides.jsonl`).

## 5. Vừa màn hình (D2)

- **F1** Cứng: vừa vùng làm việc **1366×768 @100 %** và **1920×1080 @125 %**, tính cả khung cửa sổ. Vùng làm việc
  và tỉ lệ thật là số đo của máy kiểm, không phải hằng số: trên Windows ghi vùng làm việc của màn hình đang dùng, DPI
  hiệu dụng và khung ngoài thật, rồi truyền `--work-area WxH`. Mặc định khi không đo (máy ảo Linux): 1366×728 và
  1920×1032 (trừ thanh tác vụ 40/48 px), khung 16×39 px. Chỉ báo cáo, không làm đỏ kể cả với `--strict`: 1366×768
  @125 %. Kiểm bởi chạy thật `fit` (`--scale 100` cho mục tiêu thứ nhất, `--scale 125` cho mục tiêu thứ hai). `fit`
  không thấy hộp thoại đã bị trình quản lý cửa sổ thu nhỏ hay hàng nút bị cắt: các trường hợp đó duyệt bằng ảnh.
- **F2** Hộp thoại cao hơn: trang thẻ cuộn dọc trong khung (một chủ cuộn duy nhất cho mỗi trang), hoặc chia thẻ; hộp thoại
  không có thẻ mà cao hơn thì thân cuộn, hàng nút đứng ngoài vùng cuộn; thẻ và hàng nút OK/Hủy luôn thấy; Tab đưa điều khiển được chọn vào vùng nhìn thấy. Cuộn ngang chỉ cho dữ liệu hai chiều
  (bản xem trước CSV).
- **F3** Không đặt kích thước tối thiểu cố định cho hộp thoại lớn hơn mục tiêu; mã `set_size_request` /
  `get_approximate_digit_width() * n` quá lớn hoặc quá nhỏ được sửa trong `.cxx` của đợt, ghi lý do.

## 6. Thẻ (tab)

- **T1** Giữ id trang, thứ tự và đường `.uno:…?Page:string=<id>` của nút mở rộng nhóm ribbon
  (`hst-ribbon-launcher-targets.patch`); đo trang cao nhất và nhãn thẻ tiếng Việt dài nhất.
- **T2** Thẻ đang chọn luôn thấy sau khi mở và sau khi đổi cỡ; dải thẻ không bị cắt (nhãn thẻ dài nhất hiện trọn hoặc
  có nút cuộn thẻ). Chạy thật chưa đo nhãn thẻ và nút menu: duyệt bằng ảnh.

## 7. Không đổi

Id widget, handler, thứ tự Tab, phím truy cập (mnemonic; `scripts/l10n/check-access-keys.py` đạt), tên/mô tả
accessible, chức năng, chuỗi. gla11y sạch (`scripts/patches/gla11y-fresh-tree.sh` trước khi gửi build). High Contrast:
lớp áo tắt, bố cục vẫn theo sổ này. RTL: dùng `margin-start/end`, `halign start/end`, không dùng trái/phải tuyệt đối.

## 8. Công cụ

```
# tĩnh, trên cây đã áp series (đỏ hiện nay: 89 tệp hộp thoại; reports/spacing-sweep-files.txt, chi tiết từng cặp
# trong reports/spacing-sweep-files.tsv: tệp, khung chứa, quy tắc, trục và px, cặp điều khiển)
HST_LO_SRC=<cây đã áp series> python3 -m unittest tests/unit/test_ui_layout_rulebook.py
HST_LO_PRISTINE=<cây pristine> python3 -m unittest tests/unit/test_ui_layout_rulebook.py   # tự áp series lên bản chép .ui
python3 tests/unit/test_ui_layout_rulebook.py --report <cây> --json out.json --sweep-files files.txt

# chạy thật (Linux, Xvfb riêng; Windows trong phiên console bằng python.exe của gói, --plugin win)
<instdir>/program/python tests/runtime/hst_dialog_layout_check.py --instdir <instdir> --out DIR --display :NN \
    [--plugin gen|gtk3] [--lang vi_VN.UTF-8|en_US.UTF-8] [--scale 100|125] [--work-area WxH] [--all] [--strict] [id …]
<instdir>/program/python tests/runtime/hst_dialog_layout_check.py --reanalyse DIR --scale 100|125   # tính lại từ JSON
<instdir>/program/python tests/runtime/hst_dialog_layout_check.py --selftest --instdir <instdir> --display :NN
```

| Phát hiện chạy thật | Ngưỡng | Lỗi/cảnh báo |
|---|---|---|
| `gap` | khoảng hở giữa hai điều khiển có viền kề nhau < 4 px, kể cả chồng lên nhau (số âm); mỗi cặp không có điều khiển thứ ba xen giữa trên phần chung của chúng (cùng ngưỡng ở 125 %: VCL và GTK không nhân khoảng cách của `.ui` theo tỉ lệ chữ — đo trên gen `SAL_FORCEDPI=120`: Đoạn văn vẫn 3 px và 6 px; Windows ở 125 % chưa đo — phase 10 xác nhận ở lượt Windows đầu tiên) | lỗi |
| `row-gap` | xếp chồng < 6 px | cảnh báo (`--strict`: lỗi) |
| `clipped` | hộp chữ (hợp các ô ký tự a11y) vượt hộp điều khiển: ngang > 1 px theo hai mép; dọc theo chiều cao, > 2 px, hoặc 2 px khi chữ có chữ hai dấu | lỗi |
| `tight` | hộp chữ cao hơn hộp điều khiển 1 px, hoặc 2 px với chữ không có chữ hai dấu | cảnh báo (`--strict`: lỗi) |
| `fit` | khung ngoài lớn hơn vùng làm việc của mục tiêu cứng cùng tỉ lệ | lỗi (1366×768 @125 %: chỉ báo cáo, không bao giờ làm đỏ) |
| `unverified` (đếm, mỗi trang) | chữ mà lớp a11y không cho ô ký tự: chưa kiểm cắt chữ | ghi vào kết quả, duyệt ảnh |

Giới hạn đo đã biết: VCL báo ô ký tự của tiêu đề nhóm đậm thấp hơn chỗ vẽ 2 px, nên chiều dọc chỉ so chiều cao
(chữ dịch lên trên mà cùng chiều cao thì không bắt được); trình điều khiển chỉ mở trạng thái đầu của các hộp thoại
nhiều bước (Trình hướng dẫn biểu đồ, Hàm, Bảng tổng hợp: chỉ bước Chọn nguồn) và chỉ trang đầu của Tùy chọn (cây bên
trái không phải thẻ) — các trang sau duyệt bằng ảnh tay cho tới khi đợt sở hữu thêm ca;
gtk3 đọc qua AT-SPI (toạ độ tương đối trong hộp thoại, không có thanh menu nên không lệch 27 px); hộp thoại không có
đường mở tự động (Mật khẩu, Chọn màu, Khôi phục tài liệu, In cổ điển, Sửa từ điển, Tùy chỉnh ribbon, các hộp thoại của
biểu đồ đang sửa) chỉ được kiểm tĩnh và bằng ảnh tay.

Mỗi đợt: thêm ca riêng vào `tests/runtime/data/dialog-layout-<a|b|c|d>.json` (không sửa tệp chung), đỏ trên gói trước,
xanh trên gói sau, cho cả `--scale 100` và `--scale 125`, vi_VN và en_US, gen/gtk3 trên Linux và win trên Windows.
