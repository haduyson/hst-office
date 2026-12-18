Nút "Tệp tin" đã được đổi thành nút nền xanh thương hiệu, chữ trắng đậm. Thay đổi nằm trong commit `89b783a` trên nhánh `feat/file-button-visibility`, chưa push. Tôi chưa biên dịch và chưa chạy bản thật, nên chưa có ảnh chụp giao diện mới.

## Vì sao trước đây khó nhìn

- **Vẽ như tab thường:** "Tệp tin" được vẽ giống mọi tab chưa chọn — chữ thường, màu chữ tab, không nền, không viền (`vcl/source/control/tabctrl.cxx:884-887` gọi `DrawTabItem`, màu chữ ở `:978-982`).
- **Không bao giờ có dấu "đang chọn":** bấm vào nó thì bảng Tệp tin mở ra và tab trước đó được chọn lại ngay (`sfx2/source/backstage/hstbackstage.cxx:137-143`), nên nó không có gạch chân xanh hay trạng thái nổi bật nào.
- **Vị trí bất lợi:** nó nằm kẹp giữa dãy biểu tượng truy cập nhanh và tab "Trang đầu", cùng cỡ và cùng màu chữ với các tab, nên lẫn vào dãy tab.
- **Mọi nền tảng như nhau:** dãy tab ribbon do HST tự vẽ trên Windows, macOS và GTK. Ở chế độ tương phản cao nó dùng tab gốc của hệ thống, cũng không phân biệt.

## Bây giờ trông thế nào

- **Hình dạng:** nút bo góc 4 px, nền đặc, cao bằng hàng tab, chữ cùng đường chân với các tab. Nút rộng hơn tab thường 14 px để chữ đậm có đủ lề.
- **Giao diện sáng:** nền xanh thương hiệu `#0072BB`, chữ trắng đậm; rê chuột `#00619F`, đang nhấn `#004F82`.
- **Giao diện tối:** nền sáng hơn một bậc `#0A7AC6` để nổi trên hàng tab tối; rê chuột `#0072BB`, đang nhấn `#00619F`.
- **Tương phản:** chữ trắng đạt từ 4,5:1 trở lên trên mọi nền; nền nút đạt từ 3:1 trở lên so với hàng tab.
- **Tương phản cao:** dùng màu chọn của hệ thống; rê chuột hoặc nhấn thì thêm viền.
- **HiDPI:** mọi số đo nhân theo tỉ lệ giao diện.
- **Chữ:** không đổi chuỗi giao diện nào, không nhắc tên hãng khác.

## Rủi ro

- **Chưa biên dịch:** tôi chỉ đối chiếu chữ ký hàm và header với mã nguồn; lỗi biên dịch nếu có sẽ lộ ra ở CI.
- **Hàng tab rộng thêm 14 px:** ô tìm tính năng hẹp đi tương ứng. Ở cửa sổ rất hẹp cần xem lại.
- **Trạng thái "đang nhấn" rất ngắn:** chỉ hiện từ lúc bấm đến khi tab trước được chọn lại. Nút không giữ màu nhấn trong lúc bảng Tệp tin đang mở.
- **Không có viền tiêu điểm bàn phím riêng:** nút không bao giờ giữ tiêu điểm, vì tab trước được chọn lại ngay.
- **Công tắc OwnerDraw:** tắt công tắc này thì nút cũng trở về kiểu tab cũ.

## Cần kiểm trên bản build thật

1. Biên dịch được trên Windows, macOS và Linux.
2. Chụp lại ribbon sáng/tối ở 1x và 2x cho Writer, Sheets, Slides: chữ đậm không bị cắt, nút không chạm tab "Trang đầu".
3. Rê chuột và bấm đổi màu đúng; các tab sau "Tệp tin" không bị đậm theo.
4. Chế độ tương phản cao trên Windows.
5. Alt+F và nhãn phím tắt (keytip) vẫn đặt đúng trên nút.
6. Cửa sổ 1100 px: ô tìm kiếm còn đủ chỗ.

## Notes for the coordinator (English)

- **Commit:** `89b783a feat(ribbon): make the File button clearly visible` in `/home/wt-file-button`, not pushed.
- **Files:**
  - `patches/libreoffice/hst-file-button-visibility.patch` (new; touches `include/vcl/HstRibbonPaint.hxx`, `vcl/source/control/HstRibbonPaint.cxx`, `vcl/source/control/tabctrl.cxx`; no `.ui` hunks)
  - `patches/libreoffice/series` (one line appended at the end: `hst-file-button-visibility.patch`)
  - `tests/unit/test_ribbon_file_button.py` (new)
- **Apply check:** `fresh-apply2.sh /home/wt-file-button …/fa-filebtn` gave `apply exit 0` and last line `0`; the outdir is deleted.
- **Tests:** `python3 -m unittest discover -s tests/unit -p 'test_*ribbon*'` ran 84 tests, OK. `python3 scripts/check-authored-lines.py` reported 0 failures. The full unit suite (1282 tests) had one error on the first run, a temp-dir cleanup (`/tmp/hst-helper's …` not empty); it did not recur on the second run.
- **How it works:** `ImplDrawItem` draws the notebookbar tab named `FileLabel` with `hst::ribbon::DrawFileTab` instead of `DrawTabItem` or the native tab, and `NotebookbarTabControlBase::ImplPlaceTabs` widens that item. Both are gated on `ownerDrawEnabled()`.
- **Not done:** no compile, no runtime screenshot, and the runtime checks (`tests/runtime/check-ribbon-tabs.py`, the keytip checks) were not run. They may need new baselines because the tabs after File shift right by 14 px at 1x.
