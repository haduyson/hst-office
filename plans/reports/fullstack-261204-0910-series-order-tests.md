# Sửa 4 test "patch phải đứng cuối series" + 2 ERROR có sẵn (1.0.5)

- Nhánh: `fix/series-order-tests-1.0.5` (từ `origin/rc/1.0.5-test` @ a36fab3f), đã đẩy lên origin, chưa gộp vào rc. Không đổi VERSION, không đổi patch hay `series`.
- Commit: 69955680 (bốn test series), 6e1a3791 (pdf_open), 542bcead (icon_frame_set).
- Không gửi job nào vào build-queue. Chỉ chạy test Python và kiểm áp patch trên các tệp trích ra trong scratch.

## Kết quả unit test Python (toàn bộ, `python3 -m unittest discover -s tests/unit -p 'test_*.py'`)

| | Trước (a36fab3f) | Sau (542bcead) |
|---|---|---|
| Ran | 3532 | 3532 |
| FAIL | 5 | 0 |
| ERROR | 2 | 0 |
| skipped | 20 | 21 |

FAIL lúc trước: 4 test series, cộng `test_citation_engine.test_thousand_items_are_fast` (1.014 s, ngưỡng 1.0 s). Test hiệu năng này chậm vì máy đang tải; chạy riêng thì mất 0.28–0.29 s, và lần chạy toàn bộ sau đó vẫn qua. Tôi không sửa test này.

## Kiểm áp patch (không build)

- Cây `/data/hst-upstream/libreoffice-26.8.3.1` đã bị vá một phần, nên không dùng làm gốc được (`apply-patches.sh --check` báo "inconsistent tree"). Symlink `upstream/libreoffice` cũng đang trỏ vào chỗ không tồn tại.
- Vì vậy tôi trích từ các tarball 26.8.3.1 (gốc, translations, dictionaries, help trong `/data/hst-upstream/dl-26.8.3.1`) đúng những tệp mà series đụng tới, tổng 66 MB, vào scratch.
- `HST_LO_SRC=<scratch> scripts/apply-patches.sh --check` cho 615/615 "applies cleanly". Áp thật lên một bản sao trong scratch thì cũng được 615/615.
- Trên `app.cxx` cuối cùng, mọi dòng mà bounded-flush, watchdog và light-appearance thêm vào đều còn nguyên. Như vậy thứ tự series hiện tại đúng và **không cần đổi**.

## Từng test: bất biến thật là gì, sửa ra sao

Một helper dùng chung mới là `later_edits_at(patch, path)` trong `test_crash_handler_bounded_flush.py`. Nó tìm những dòng mà patch đã thêm vào `path` rồi bị một patch đứng sau trong series xóa đi (dòng `-`), hoặc bị sửa ngay sát bên (xuất hiện làm dòng ngữ cảnh ` ` trong hunk, tức cách chỗ sửa tối đa 3 dòng). Dòng được so nguyên văn, kể cả thụt lề. Dòng ≤3 ký tự (dòng trống, dấu ngoặc) bị bỏ qua.

1. **crash_handler_bounded_flush**. Giả định cũ là "không patch nào sau nó được đụng app.cxx", kèm một danh sách ngoại lệ cứ phải nới thêm mỗi lần. Giả định này lỗi thời vì `app.cxx` có 11 patch cùng sửa, và patch bootstrap-error chỉ sửa `Desktop::Init`, cách xa `Desktop::Exception`.
   - Bất biến mới: không patch nào sau nó được xóa hay sửa sát dòng của bounded flush. Watchdog được dùng các dòng đó làm ngữ cảnh vì nó xây trên chính hàm này, nhưng vẫn không được xóa dòng nào.
   - Với `hstrecoverylist.cxx` và `signal.cxx`, giữ nguyên mức chặt cũ: không patch nào sau được đụng tới.
2. **crash_recovery_ui_watchdog**. Giả định cũ là "patch app.cxx cuối cùng", với ngoại lệ light-appearance. Bất biến mới:
   - watchdog đứng sau bounded-flush (ràng buộc mới, chặt hơn);
   - không patch nào sau nó xóa hay sửa sát dòng của watchdog, nên các kiểm `after()` như "watchdog chạy ngay trước `impl_callRecoveryUI`" vẫn đúng trên cây cuối;
   - patch chỉ sửa `app.cxx` (giữ nguyên).
3. **light_appearance_default**. `Common.xcs`, `UI.xcu` và `appserv.cxx` giữ mức "không patch sau nào đụng tới". Riêng `app.cxx` đổi sang `later_edits_at` rỗng.
4. **pdf_pages_images**. Giả định cũ `series[-1] == PATCH` đã lỗi thời: patch không còn đứng cuối từ khi các nhánh 1.0.5 nối thêm 16 patch phía sau. Test đọc `after()`/`added()` của patch như trạng thái cuối của tệp, nên bất biến thật là không patch nào sau nó sửa bất kỳ tệp nào của nó (27 tệp). Hiện không có patch nào như vậy. Vẫn giữ kiểm "patch có mặt đúng 1 lần".

**Kiểm đột biến** (thêm tạm một patch giả vào cuối `series`, chạy test, rồi trả `series` về như cũ):

| Patch giả | Kết quả |
|---|---|
| xóa `lcl_flushConfigurationWithin(...)` | bounded_flush FAIL |
| chèn một dòng giữa `lcl_startRecoveryWatchdog();` và `impl_callRecoveryUI(` | watchdog FAIL |
| xóa `applyLightAppearanceOnce();` | light FAIL |
| sửa `pdfviewerwindow.cxx` | pdf FAIL |
| sửa `signal.cxx` | bounded_flush FAIL |
| đối chứng: sửa vùng `#include` của app.cxx | qua |

Như vậy test vẫn bắt được hồi quy thật mà không còn chặn những patch không liên quan.

## 2 ERROR có sẵn (cả hai đã sửa, đều dễ và an toàn)

- **test_pdf_open.test_the_hold_refuses_termination**. Lỗi phụ thuộc thứ tự chạy: `test_ai_assistant` dùng lớp `_StubModule` riêng, đăng ký `com.sun.star.frame` trước. Vì thế phép kiểm `isinstance(..., uno_stubs._StubModule)` sai, và `TerminationVetoException` thành một lớp thường, không raise được. Chạy riêng thì qua; chạy cùng `test_ai_assistant` thì lặp lại được lỗi.
  - Sửa: hàm `veto_type()` bảo đảm thuộc tính đó là một lớp ngoại lệ, dù module stub là kiểu nào. Nếu môi trường có UNO thật thì giữ ngoại lệ thật. Test dùng cùng kiểu này với `pdf_open`.
  - Mã sản phẩm không đổi, assertRaises vẫn nguyên.
- **test_hst_icon_frame_set.CalibrationTest**. Đường mặc định `/data/hst-upstream/libreoffice-26.8.3.1-pristine` không còn tồn tại, mà lớp test này thiếu điều kiện skip như các lớp anh em (IntegrationTest đều yêu cầu `colibre_svg` và `rsvg-convert`).
  - Sửa: thêm `skipUnless` với rsvg-convert, `colibre_svg` và `colibre_dark_svg`.
  - Đã chạy thật với `HST_LO_TREE` trỏ vào các theme Colibre trích từ tarball: 16/16 test của module qua, kể cả calibration. Như vậy kiểm tra không yếu đi khi có cây.

## Tệp đã sửa

- `tests/unit/test_crash_handler_bounded_flush.py` (+44/−12)
- `tests/unit/test_crash_recovery_ui_watchdog.py` (+8/−9)
- `tests/unit/test_light_appearance_default.py` (+9/−6)
- `tests/unit/test_pdf_pages_images_patch.py` (+7/−2)
- `tests/unit/test_pdf_open.py` (+17/−5)
- `tests/unit/test_hst_icon_frame_set.py` (+3/−0)

## Câu hỏi còn mở

- Trên DevServer, CalibrationTest giờ skip vì thiếu cây pristine. Có nên dựng lại `/data/hst-upstream/libreoffice-26.8.3.1-pristine` (hoặc đặt `HST_LO_TREE` trong CI) để test này thực sự chạy không?
- `upstream/libreoffice` là symlink hỏng, và `/data/hst-upstream/libreoffice-26.8.3.1` đã bị vá một phần. Muốn kiểm áp patch trên máy này thì cần một cây gốc sạch, hoặc làm như tôi: trích các tệp liên quan từ tarball.
- `test_citation_engine.test_thousand_items_are_fast` dùng ngưỡng 1.0 s tuyệt đối, nên dễ hỏng khi máy tải cao. Hiện tôi để nguyên.

Status: DONE
