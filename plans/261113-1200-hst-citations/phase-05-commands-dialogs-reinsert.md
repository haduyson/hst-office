# Phase 05 — Lệnh, hộp thoại, "Chèn lại trích dẫn" theo số

Ước lượng: 10–12 h (agent) + owner thử trên máy thật. Phụ thuộc: 02, 03, 04. Chạy song song: 06 (khác tệp).

## Lệnh (`org.hst.office.vi:*`, đã nằm trong `ProtocolHandler.xcu` wildcard)

| Lệnh | Nhãn | Hành vi |
|---|---|---|
| `CitationInsert` | Chèn trích dẫn | Hộp thoại tìm trong "Thư viện của tôi" + "Trong tài liệu này" (tìm không dấu theo tác giả/nhan đề/năm/DOI), chọn một hay nhiều mục, trang (locator), tiền tố/hậu tố, "chỉ ghi năm" (trích dẫn dạng kể: Nguyễn Văn An (2010)). Con trỏ đang ở trong một trích dẫn → mở để **sửa** trích dẫn đó. Nút "Thêm mới…" mở ô nhập. |
| `CitationReinsert` | Chèn lại trích dẫn | Nếu ngay trước con trỏ là chữ gõ dạng `[3`, `[3]`, `[3, tr. 15]`, `[3–5]`, `[3, 7]` (kiểu đánh số) → thay bằng trích dẫn tới mục số đó. Ngược lại mở danh sách nhanh các trích dẫn **đã có trong tài liệu** theo số: `[3] Nguyễn Văn An (2010), Tên sách…`; gõ số để lọc, Enter chèn, ô "trang" tùy chọn. Kiểu tác giả–năm: danh sách theo thứ tự danh mục, lọc theo chữ. |
| `CitationBibliography` | Chèn danh mục tài liệu tham khảo | Chèn/cập nhật danh mục ở con trỏ (một danh mục mỗi tài liệu ở 1.0.2). |
| `CitationUpdate` | Cập nhật trích dẫn | Chạy phase 04 bước 1–4, báo "Đã cập nhật N trích dẫn". |
| `CitationStyle` | Kiểu trích dẫn | Chọn kiểu + tùy chọn của kiểu cho tài liệu, xem trước 3 mục mẫu; đổi kiểu = cập nhật toàn bộ. |
| `CitationLibrary` | Quản lý tài liệu tham khảo | Danh sách thư viện (tìm, sắp theo tác giả/năm/ngày thêm), Thêm (ô nhập theo loại tài liệu), Sửa, Xóa, Nhập tệp (RIS/BibTeX/CSL-JSON), "Thêm các mục của tài liệu này vào thư viện". |

Phím: `CitationReinsert` = **Alt+Shift+I** (Word dùng phím này cho "Đánh dấu trích dẫn"; trong `officecfg/.../Accelerators.xcu` của 26.8.1.1 và `hst-msoffice-shortcuts.patch` không có `I_SHIFT_MOD2` — kiểm lại với `tests/runtime/check-msoffice-shortcuts.py` trước khi chốt; macOS: Option+Shift+I hoặc Cmd+Option+Shift+I tùy kết quả kiểm). `CitationInsert` không gán phím mặc định ở 1.0.2 (câu hỏi cho owner). Kiểm tra trùng phím bằng `tests/runtime/check-shortcuts.py`.

Gõ `[3` rồi bấm phím là cách "gõ tắt" an toàn: không dùng bộ nghe phím (XKeyHandler) chạy Python ở mỗi lần gõ, vì độ trễ gõ phím là rủi ro đã gặp ở HST (`docs/CONTEXT_MENU_PERFORMANCE.md`). Tự nhận `[3]` ngay khi gõ để dành 1.1, sau khi đo.

## Hộp thoại

- Dựng bằng lớp `Dialog` có sẵn (`extensions/hst-vietnamese-tools/python/hst_office/dialogs.py`, cách `number_words_dialog.py` làm), không thêm C++.
- Ô nhập theo loại: chỉ hiện trường của loại đang chọn; tác giả: bảng nhiều dòng, mỗi dòng chọn "Người Việt (Họ và tên)" / "Người nước ngoài (Họ, Tên)" / "Tổ chức"; xem trước dòng danh mục theo kiểu hiện tại.
- Chuỗi giao diện: tiếng Việt trong mọi ngôn ngữ giao diện, đúng chính sách sản phẩm (`dispatch.py:2`, `utilities_texts.py:2`), đặt trong `citation_texts.py`; có sẵn bảng en-US song song để bật nếu owner đổi chính sách (câu hỏi mở). Từ ngữ trong **kết quả trích dẫn** theo kiểu và ngôn ngữ của từng mục (tr./p., và/and, Nxb), không theo giao diện.
- Từ chối trước khi ghi (như các lệnh HST khác): tài liệu chỉ đọc, con trỏ trong vùng được bảo vệ, có vùng chọn nhiều đoạn (Chèn), không phải Writer.

## Tệp

Tạo: `citation_actions.py` (bảng lệnh → hàm), `citation_texts.py`, `citation_insert_dialog.py`, `citation_reinsert_dialog.py`, `citation_entry_dialog.py`, `citation_entry_fields.py` (trường theo loại), `citation_library_dialog.py`, `citation_style_dialog.py`, `citation_import_action.py` (chọn tệp + báo cáo nhập).
Sửa (phase này sở hữu): `python/hst_office/dispatch.py` (thêm tên lệnh vào `ACTION_COMMANDS`, `:27-30`; tệp đang 198 dòng → gói 6 tên vào một hằng `citation_actions.NAMES` hoặc rút gọn dòng, giữ ≤199), `python/hst_office/actions.py` (`COMMANDS`, `:170-189`, ghép `citation_actions.COMMANDS`), `Addons.xcu` (menu HST ▸ Trích dẫn ▸ …, ngữ cảnh Writer), `Accelerators.xcu` (Alt+Shift+I trong `com.sun.star.text.TextDocument`), `FeatureSearch.xcu` (từ khóa: "trích dẫn, tài liệu tham khảo, danh mục tài liệu, citation, reference, bibliography, apa, ieee, vancouver, nguồn, chèn lại trích dẫn, số trích dẫn").
Test: `tests/unit/test_dispatch_no_document.py` (cập nhật danh sách), `tests/unit/test_citation_actions.py`, `tests/unit/test_feature_search_keywords.py` nếu có sẵn mẫu, `tests/runtime/check-citations-dialogs.py` (mở từng hộp thoại có `--display`, chèn, chèn lại theo `[3`, Hủy không ghi).

## Kiểm tra

Unit + runtime trên bản build Linux; owner thử kịch bản luận văn 20 trích dẫn.

## Rủi ro

- `dispatch.py`/`actions.py` sát 199 dòng (Cao×Th) → gom tên lệnh ở module mới; `check-extensions.py` bắt vượt dòng.
- Danh sách thư viện lớn làm hộp thoại chậm (TB×TB) → lọc trong Python, chỉ đổ tối đa 500 dòng khớp vào listbox.

## Rollback

Gỡ tên lệnh khỏi `ACTION_COMMANDS`/`COMMANDS`, mục menu, phím, từ khóa; module mới để nguyên không hại (không ai gọi).

## Kết quả thực hiện (13/11/2026) — XONG, nhánh `feat/citations`

Lệnh (`citation_command_names.NAMES`, URL cố định cho dải lệnh): `org.hst.office.vi:CitationInsert`, `CitationReinsert`, `CitationBibliography`, `CitationUpdate`, `CitationStyle`, `CitationLibrary`. Xử lý: `citation_actions.py`, `citation_cite_actions.py`, `citation_action_common.py`; `dispatch.ACTION_COMMANDS` ∪ tên lệnh, `actions.COMMANDS` nạp module khi chạy.

Hộp thoại (theo ngôn ngữ giao diện, chuỗi ở `locales/citations-vi.json` / `citations-en.json`; thông báo của bộ máy vẫn tiếng Việt): `citation_insert_dialog.py` (tìm trong thư viện / trong tài liệu, nhiều nguồn, trang, chữ trước/sau, kể tên trong câu, xem trước, sửa trích dẫn tại con trỏ), `citation_reinsert_dialog.py`, `citation_entry_dialog.py` + `citation_entry_form.py` (trường theo loại, tác giả mỗi dòng, tra cứu DOI/ISBN/PMID/arXiv khi bấm qua `citation_lookup_action.py`, tách dòng TLTK đã dán, xem trước), `citation_library_dialog.py` (tìm, sắp, thêm/sửa/xóa, nhập/xuất, thêm nguồn của tài liệu), `citation_transfer_actions.py` (nhập kèm bảng gợi ý "sửa tên Việt", Gộp/Giữ cả hai/Bỏ qua; xuất RIS/BibTeX/CSL-JSON), `citation_style_dialog.py` (12 kiểu + mẫu của trường + 6 tùy chọn hay dùng, xem trước). Quản trị: `citations.xcs` (`LookupEnabled`, `LookupContact`), `docs/PRIVACY.md` mục "Trích dẫn".

Khác kế hoạch: nhãn menu HST giữ tiếng Việt trong mọi ngôn ngữ giao diện (hợp đồng menu, `tests/unit/test_hst_menu_visibility.py`); chỉ hộp thoại theo ngôn ngữ giao diện. Không có nút "Tìm theo dòng đã dán" trực tuyến (Crossref) — chỉ tách offline.

Kiểm tra: `tests/runtime/check-citations-dialogs.py` 20/20 trên Xvfb (6 hộp thoại mở, vừa 1366×768, Esc không ghi gì; phím thật Alt+Shift+I trích nguồn số đã gõ `[1, tr. 5`); ảnh chụp ở `/data/hst-agents/citations/run-dlg/`.
