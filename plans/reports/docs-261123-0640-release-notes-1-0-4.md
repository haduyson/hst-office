# Ghi chú phát hành HST Office 1.0.4 — báo cáo

Ngày 23/11/2026 (Asia/Saigon). Nhánh `docs/release-notes-1.0.4` tách từ origin/main 05741462, đã push, **không merge main**. Worktree `/home/wt/release-notes-104` đã xoá.

## Commit
- `64e81cc4` docs(release): `docs/releases/v1.0.4.md` (mới).
- `ada72110` feat(website): thẻ `#v1.0.4` "Sắp phát hành" (không ghi ngày, không có nút tải) ở đầu `website/office.hasontech.vn/diem-moi/index.html`, thêm 1.0.4 vào thanh chọn phiên bản, `dateModified` đổi thành 2026-11-23. Thẻ 1.0.3 vẫn là "Bản hiện hành": việc đổi thẻ để S0 làm khi phát hành, giống commit bed6ac0e của 1.0.3.

## Theo release.yml
- Tên tệp phải là `docs/releases/$TAG.md`, tức `v1.0.4.md`; nếu thiếu, bước "Validate tag and release notes" dừng.
- Workflow chép nguyên tệp làm phần thân của bản phát hành. Tiêu đề do workflow đặt (`HST Office v1.0.4`), nên tệp không có H1, giống 1.0.2 và 1.0.3.
- Workflow không có mục bắt buộc. Tôi giữ đủ các mục như bản 1.0.3: Điểm mới, Tệp tải về, Cài đặt và cập nhật, Hạn chế đã biết, Bản quyền và giấy phép. Theo mẫu 1.0.2, tôi thêm mục "Quan trọng" ở đầu cho lưu ý cập nhật từ 1.0.3 trên macOS, và thêm mục "Giấy phép từ bản 1.0.4".

## Đối chiếu với origin/main 05741462
Mục nào trong ghi chú cũng có mã trên main (trong `series`, patch, module Python hoặc chuỗi giao diện):

| Mục | Bằng chứng trên main |
|---|---|
| Trang bắt đầu tự co | `hst-start-center-redesign.patch` (testSmallWindowShrinksToFit) |
| Thẻ Định dạng ảnh | `hst-ribbon-contextual-tab-stays-on-row` trong series |
| MathType: bấm đúp, Ctrl+Alt+Q, Too many windows, ProgID sau Hoàn tác | `formula_click.py`/`formula_mathtype_server.py`; các patch `hst-writer-ctrl-alt-q-equation`, `hst-sw-ole-cache-keeps-foreign-objects`, `hst-docx-ole-progid-from-object`, `hst-sw-mathtype-hint-bar` |
| Cập nhật macOS, khoá cập nhật, hộp khôi phục | `update_helper_ready.py`, `update_guard*.py`, chuỗi `preparing`/`guard_updating`, `hst-crash-recovery-ui-watchdog` |
| Để sau, thứ tự kiểm tra cập nhật | `update_ui.py` (later), `update_result.py`, `startup_prompts.prompting()` |
| Toàn màn hình macOS | `mac_full_screen_dialogs.py`, `mac_native_window.py`, `dialog_model_state.py` |
| Chỉ đọc, hộp tệp Windows | `hst-read-only-toggle`, `ReadOnlyDoc` trên thẻ Xem của 3 ứng dụng trong `data/ribbon/ribbon-v3.json` |
| Nút Lưu | `hst-ui-coat-button-label-contrast` |
| Hộp thoại Linux, Hyprland | `dialog_native_sizes.py`, mục `#hyprland` trong `huong-dan/meo-hay` |
| RAM, trình đọc màn hình | `hst-svl-string-pool-open-addressing`, `hst-gtk3-frame-content-position` |
| Giấy phép | `LICENSE` Điều 1.2, 5, 9 và `NOTICE.md` |

Liên kết `/huong-dan/cap-nhat/#cho-mo-lai`, `/huong-dan/meo-hay/#hyprland`, `/huong-dan/dinh-dang-office/#chi-doc` và `/cai-dat/go-loi/` đều có neo hoặc trang tương ứng trên main.

## Quyết định soạn
- Hạn chế đã biết: không có commit nào sau v1.0.3 sửa ba mục 1.0.3 từng hẹn "sẽ sửa ở 1.0.4" (macro Bảng tính chọn sẵn Tắt macro, macro gán nút trong .xls, ảnh xoay/bóng mờ trong .docx). Ba mục này vẫn ở danh sách hạn chế, không hẹn bản sửa. Hạn chế toàn màn hình của 1.0.3 đã sửa, chỉ còn trường hợp hộp lồng nhau (theo báo cáo A7).
- Câu về giấy phép bám theo LICENSE: mã nguồn được cung cấp theo yêu cầu cho **các thành phần theo MPL, LGPL hoặc GPL, gồm các tệp LibreOffice HASON TECH đã sửa**. Câu này rộng hơn "phần chỉnh sửa trên tệp MPL" trong đề bài, vì LICENSE Điều 5 và NOTICE.md đều nêu cả ba loại giấy phép.
- Không nhắc OCR. Không có dòng "mã phiên bản 1.0.4": trên main `VERSION` vẫn là `1.0.3`, việc nâng số phiên bản để lúc phát hành. Bảng tệp tải về theo quy ước tên tệp.
- Câu mở đầu giữ "miễn phí vĩnh viễn" như mẫu và trang chủ website.

## Kiểm
- `scripts/check-doc-links.py`: ok (129 tệp).
- `tests/unit`: test_fill_update_manifest_hashes, test_license_policy, test_hst_own_policy_paths, test_update_check, test_privacy_links đều OK. `tests/brand/test-readme-version`: OK.
- HTML của trang diem-moi: kiểm cân thẻ bằng html.parser, không lỗi. Các lớp `is-upcoming` và `badge-soon` vẫn có trong style.css.

## Cần S0 lưu ý
- Có vài điểm mới có bằng chứng mã và test Linux nhưng chưa có ảnh trên máy thật: Trang bắt đầu sau khi sửa trên macOS/Windows, màn hình phụ ở chế độ toàn màn hình, các bản sửa C++ cho MathType trên Windows, hộp tệp Windows. Nếu đợt kiểm trên máy thật phát hiện mục nào không đạt, cần bỏ mục đó khỏi cả hai tệp.
- Khi phát hành: đổi thẻ 1.0.4 thành "Bản hiện hành" và chuyển 1.0.3 thành thẻ cũ (`is-past`, `details`), thêm nút tải; thay câu "khi bản 1.0.4 phát hành" ở mục Cài đặt của thẻ; nâng `VERSION`.

## Bổ sung theo main 25d74d35 (rc/1.0.4-fixes)
- Nhánh có thêm commit b922e419. Không rebase được vì force-push bị chặn, nên tôi gộp origin/main vào nhánh (2d729d83) rồi thêm commit mới. Diff của nhánh so với origin/main chỉ gồm 2 tệp.
- Đã thêm vào cả `v1.0.4.md` và thẻ trên trang Điểm mới:
  - Mục "Sửa lỗi quan trọng": HST Sheets hiện ô trắng hoặc mất lưới (cf998cf7, bộ đệm của Trang bắt đầu); Trang bắt đầu đóng đột ngột khi "Xóa khỏi danh sách" (bc076257; nhãn lấy từ po); Windows đóng ngay khi thành phần COM bị thiếu hoặc bị chặn (17e339f5).
  - Mục Cập nhật: trên Windows, trình cập nhật chờ mọi tiến trình HST Office đóng hẳn và báo khi cần khởi động lại (f159dc51, chuỗi `outcome_reboot`).
  - Mục "Quan trọng" nay áp cho cả Windows: cập nhật từ 1.0.3 vẫn dùng bộ cập nhật cũ; nếu thấy lỗi lạ thì khởi động lại máy.
  - Dòng "mã phiên bản 1.0.4" (VERSION đã là 1.0.4 từ a5e28a9c).
- Ý "trên macOS, cả khi mở thẳng HST Sheets hoặc mở tệp từ Finder" lấy theo S0 và báo cáo debugger-261123-0728 (đường dự phòng Trang bắt đầu của macOS trong app.cxx). Chưa có ảnh macOS sau khi sửa.
- Kiểm lại: check-doc-links ok; test_fill_update_manifest_hashes, test_license_policy, test_hst_own_policy_paths, test_update_check, test_privacy_links, test_update_outcome, test_update_helper đều OK; HTML cân thẻ.

## Bổ sung theo main 113ee898 (rc/1.0.4-writer)
- Nhánh @eeb8019c: gộp origin/main (735ed4fd) rồi thêm 1 commit.
- Mục mới "Chia cột và giãn dòng như Word" trong `v1.0.4.md` và thẻ Điểm mới:
  - Chia cột theo vùng chọn: `hst-sw-columns-apply-to-selection` có trong series; báo cáo fullstack-261123-1115-writer-columns-selection.
  - Giãn dòng "Nhiều" theo số dòng: `hst-line-spacing-multiple-like-word` có trong series; báo cáo fullstack-261123-1115-line-spacing-multiple.
- Tên hộp thoại ghi là "hộp Đoạn văn" theo báo cáo, không theo chữ "Định dạng đoạn" trong tin nhắn S0. Nhãn "Thêm tùy chọn" và "Áp dụng cho" lấy theo ảnh thử trong báo cáo, chưa đối chiếu với tệp po.
- check-doc-links ok; 3 test unit OK; HTML cân thẻ.

Status: DONE_WITH_CONCERNS
Summary: Đã soạn `docs/releases/v1.0.4.md` và thẻ 1.0.4 "Sắp phát hành" trên trang Điểm mới (nhánh docs/release-notes-1.0.4, 2 commit, đã push, chưa merge). Mọi mục đều đối chiếu với mã trên 05741462, liên kết và test liên quan đạt. Lo ngại: một số mục chưa kiểm trên máy thật macOS/Windows; câu giấy phép theo đúng LICENSE (MPL, LGPL, GPL) nên rộng hơn đề bài.
