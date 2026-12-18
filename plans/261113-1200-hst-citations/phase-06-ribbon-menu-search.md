# Phase 06 — Dải lệnh "Tham khảo", biểu tượng, tìm tính năng

Ước lượng: 4–5 h (agent) + 1 lần build LibreOffice (chỉ `.ui`, ~0,5–1 h trên máy build dùng chung, `docs/SHARED_BUILD_SLOTS.md`) + 1 lượt Windows/macOS CI (3–4,5 h). Phụ thuộc: tên lệnh của phase 05 (chốt sớm, không cần mã chạy được). Chạy song song: 05.

## Hiện trạng (đã kiểm)

- Thẻ Writer "Tham khảo" (`l10n/vi-overrides.jsonl:3139`) có nhóm gốc LibreOffice `gdReferencesCitations` "Citations & Bibliography" với `.uno:InsertAuthoritiesEntry` và `.uno:BibliographyComponent` (`patches/libreoffice/hst-ribbon-tabs.patch:2660-2751`).
- `data/ribbon/office-parity.json` ghi nhóm Office "Trích dẫn & Danh mục tham khảo": Insert Citation → `InsertAuthoritiesEntry`, Manage Sources → `BibliographyComponent`, **Style = infeasible ("no UNO command")**, Bibliography → `InsertMultiIndex`.
- Thẻ "Tham khảo" không có ladder riêng trong `data/ribbon/scaling-ladders.json` (co theo mặc định phải → trái), nên thêm nhóm không phải sinh lại `hst-ribbon-scale-ladders.patch`.
- Mẫu nhóm nút HST: `patches/libreoffice/hst-ribbon-extensions-tab.patch` (nhãn tiếng Việt cố định trong mọi ngôn ngữ, nút 32 px hai dòng, biểu tượng HST sáng/tối từ `icon-themes-src/hst*/glyphs/stage-1/`).
- `series` chỉ được nối thêm; patch đã commit phải giữ nguyên byte (bài học của kế hoạch 1.0.0).

## Thiết kế

Nhóm mới **"Trích dẫn"** thay chỗ nhóm gốc trên thẻ Tham khảo:
`[Chèn trích dẫn ▾ (lớn)] [Chèn lại trích dẫn] [Danh mục tài liệu tham khảo] | [Kiểu: ▾] [Cập nhật] [Quản lý nguồn]`.
"Chèn trích dẫn ▾" là nút tách: bấm = `CitationInsert`; mũi tên = Thêm nguồn mới…, Nhập từ tệp…, Chèn lại trích dẫn. Lệnh gốc "Mục thư mục" / "Cơ sở dữ liệu thư mục" chuyển vào menu Chèn ▸ Mục lục và chỉ mục (vẫn dùng được cho tài liệu cũ), không còn trên dải lệnh — **cần owner duyệt** (câu hỏi mở 3).

Menu cổ điển: HST ▸ Trích dẫn ▸ (6 lệnh) qua `Addons.xcu` (phase 05). Tìm tính năng (Alt+Q / Shift+Esc): từ khóa trong `FeatureSearch.xcu` (phase 05).

## Tệp (phase này sở hữu)

- Tạo: `patches/libreoffice/hst-ribbon-references-citations.patch` (sửa `sw/uiconfig/swriter/ui/notebookbar.ui`; có thể thêm `sw/uiconfig/swriter/popupmenu/hstcitationinsert.xml` + `Controller.xcu` cho nút tách, như `hstformatdate.xml` của Sheets); nối một dòng vào `patches/libreoffice/series`.
- Biểu tượng: `icon-themes-src/hst/glyphs/stage-1/{citationinsert,citationreinsert,citationbibliography,citationstyle,citationupdate,citationlibrary}.svg` và bản `hst-modern`, sáng + tối, sinh qua `icon-themes-src/hst/generate.py`.
- Sửa `data/ribbon/office-parity.json` (nhóm "Trích dẫn & Danh mục tham khảo" trỏ lệnh HST; "Style" thành feasible).
- Test: `tests/unit/test_ribbon_citations_group.py` (nhóm, nhãn, lệnh, biểu tượng đủ sáng/tối, không trùng với `Addons.xcu`), cập nhật `tests/runtime/check-ribbon-hst-commands.py` (nút chạy đúng lệnh), chạy `scripts/ribbon/check-office-parity.py`, `tests/runtime/check-ribbon-keytips.py` (chữ KeyTip tự cấp không trùng).

## Các bước

1. Viết patch trên cây nguồn đã áp toàn bộ `series` của nhánh rc hiện hành (không phải cây `/home/office/upstream/libreoffice` nếu nó cũ hơn — kiểm `git -C /home/wt-batch4 log -1 -- patches/libreoffice/series` trước).
2. Biểu tượng → sinh theme → build Linux → chạy test runtime ribbon (Xvfb), chụp màn hình 1366 px và 1920 px cho owner.
3. Windows/macOS: một lượt CI cùng đợt với các thay đổi khác của 1.0.2 (không mở lượt riêng nếu tránh được).

## Rủi ro

- Thẻ Tham khảo tràn ở 1366 px, nhóm "Trích dẫn" bị gập sớm (TB×TB) → kiểm ở bước 2; nếu cần thêm ladder thì đó là patch nối thêm mới (`--since`), không sửa patch đã commit.
- Lệch nhánh: patch viết trên cây cũ không áp được (TB×Cao) → bước 1.

## Rollback

Patch đảo (reverse) nối thêm vào `series`, hoặc gỡ dòng của patch khi nó chưa có trong bản phát hành nào. Lệnh vẫn có trong menu HST và tìm tính năng.

## Kết quả thực hiện (13/11/2026) — phần của nhánh `feat/citations` XONG

Theo điều phối: nhóm "Trích dẫn" trên thẻ Tham khảo do agent dải lệnh (`feat/ribbon-ux-rework`) làm trong patch của họ, dùng đúng 6 URL `org.hst.office.vi:Citation*` và biểu tượng `cmd/citation*`. Phần ở đây: menu HST ▸ Trích dẫn (`Addons.xcu`, nút `m3`), Alt+Shift+I → `CitationReinsert` (`Accelerators.xcu`, Writer), từ khóa tìm tính năng (`FeatureSearch.xcu`), 6 biểu tượng (`icon-themes-src/hst` và `hst-modern`, `families.json`; `build-hst-icon-theme.py --require-modern` đóng gói đủ 4 bộ × 3 cỡ). Không sửa `notebookbar.ui`, `office-parity.json`.
