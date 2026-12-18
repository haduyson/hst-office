---
title: "HST Writer: trình quản lý trích dẫn và tài liệu tham khảo"
description: "Trích dẫn kiểu luận văn Việt Nam, APA, IEEE, Vancouver ngay trong HST Writer; thư viện trên máy + bản sao trong tài liệu; chèn lại theo số [3]; khứ hồi .docx/.odt."
status: pending
priority: P1
effort: 55h (1.0.2) + 30h (1.0.3)
branch: rc/1.0.2-batch4
tags: [writer, citations, bibliography, docx, extension, ribbon]
created: 2026-11-13
---

# Trình quản lý trích dẫn của HST Writer

## Kết quả mong muốn

Sinh viên, giảng viên soạn luận văn trong HST Writer chèn trích dẫn `[15, tr. 314–315]` hoặc `(Nguyễn Văn An, 2010)`, chèn lại một nguồn đã dùng **theo số** (`[3` + Alt+Shift+I, hoặc danh sách "Chèn lại trích dẫn"), có danh mục tài liệu tham khảo tự xếp đúng quy ước Việt Nam, tự đánh số lại; lưu .docx (mặc định) hay .odt, gửi cho người khác vẫn sửa tiếp được. Không cần cài thêm gì, không cần mạng.

## Ràng buộc

- Tự làm trong HST (owner, 13/11/2026), không cầu nối Zotero. Mã HST AGPL-3.0-only; mỗi `.py` trong gói có SPDX AGPL và ≤199 dòng, không thư viện ngoài, không import mạng ngoài các tệp được phép (`scripts/extension_content.py:16-39,133-139`).
- Quyền riêng tư: không mạng nền, không theo dõi; tra cứu trực tuyến chỉ khi bấm và phải ghi vào `docs/PRIVACY.md`.
- Giao diện lệnh HST tiếng Việt trong mọi ngôn ngữ (`dispatch.py:2`); không tên sản phẩm Microsoft trong chữ người dùng thấy.
- `patches/libreoffice/series` chỉ nối thêm; ưu tiên extension Python, C++ chỉ khi spike bắt buộc.

## Không làm (non-goals)

Đồng bộ đám mây/tài khoản; chia sẻ thư viện nhóm; cắm vào Zotero/Mendeley/EndNote; trình sửa kiểu CSL; Sheets/Slides.

## Quyết định kiến trúc (bằng chứng trong phase 01)

1. **Trong tài liệu**: fieldmark `UNHANDLED` mã `ADDIN HST_CITATION {CSL-JSON}` + chữ kết quả; danh mục `ADDIN HST_BIBLIOGRAPHY`. Khứ hồi .docx (trường lạ được giữ nguyên mã, `DomainMapper_Impl.cxx:8850-8877`, `wrtw8nds.cxx:2627-2640`) và .odt (`txtparae.cxx:2437-2462`). **Không** dùng trường thư mục gốc vì mở lại .docx chỉ còn Identifier/Title (`DomainMapper_Impl.cxx:8779-8798, 9002-9043`) và xuất .docx không ghi nguồn (`ww8atr.cxx:3218-3229`). Lệnh `.uno:TextFormField(s)` có sẵn (`textfld.cxx:845-1091`).
2. **Thư viện**: `<hồ sơ>/hst-citations/library.json` (CSL-JSON) + `itemData` nhúng trong từng trích dẫn.
3. **Định dạng**: bộ máy Python nhỏ, kiểu là JSON do HST soạn từ hướng dẫn gốc; không citeproc-py (cần `lxml`, vi phạm luật gói), không chép `.csl` (CC BY-SA).
4. **Tên Việt**: mặc định hiện đủ họ tên không đảo, xếp theo tên rồi họ đệm (`vietnamese_text.name_sort_key` có sẵn), danh mục chia nhóm ngôn ngữ (Việt trước). Bộ GD&ĐT **không** quy định định dạng (TT 18/2021, TT 23/2021 để cơ sở đào tạo tự quy định), các trường khác nhau (NEU xếp theo họ, một danh mục; ĐH Cần Thơ đảo tên kiểu APA; Hồng Đức đánh số theo thứ tự trích) → các khác biệt là **tùy chọn của kiểu** (bảng 1.4 của [báo cáo nghiên cứu](../reports/researcher-261113-1200-citation-styles-and-formats.md)).
5. **Cập nhật số**: khi chạy lệnh trích dẫn, nút "Cập nhật", và trước khi lưu (job `OnSave`); không bộ nghe chạy nền.

## Phạm vi 1.0.2 (MVP) và sau đó

| | 1.0.2 | 1.0.3 | 1.1 |
|---|---|---|---|
| Kiểu | Luận văn VN số, VN tác giả–năm, APA 7, IEEE, Vancouver (+ AMA nếu kịp: chỉ là biến thể tham số của Vancouver) | Harvard, Chicago tác giả–năm, MLA 9 | Chicago chú thích, ISO 690, kiểu tạp chí VN, kiểu tùy biến, nhập `.csl` |
| Nhập | nhập tay, RIS, BibTeX, CSL-JSON, bước "sửa tên Việt" khi nhập | EndNote XML, .nbib, .enw; tra DOI > PMID > arXiv > ISBN khi bấm | dán dòng đã định dạng → tách trường |
| Tài liệu | chèn, sửa, chèn lại theo số, danh mục, đổi kiểu, khứ hồi .docx/.odt | đọc trích dẫn Zotero/Mendeley/trích dẫn gốc .docx; xuất RIS/BibTeX; bỏ liên kết | panel thanh bên, tự nhận `[3]` khi gõ, nhiều danh mục, ghi `b:Sources` |
| Giao diện | nhóm "Trích dẫn" thẻ Tham khảo, menu HST, Alt+Q, Alt+Shift+I | | |

## Các phase

| # | Phase | Ước lượng | Phụ thuộc | Phát hành |
|---|---|---|---|---|
| 01 | [Spike cách lưu (cổng)](phase-01-spike-representation.md) | 4–6 h | — | 1.0.2 |
| 02 | [Mô hình, thư viện, nhập tệp](phase-02-data-model-library-import.md) | 6–8 h | — | 1.0.2 |
| 03 | [Bộ định dạng + 5 kiểu](phase-03-formatting-engine-styles.md) | 10–12 h | 02 | 1.0.2 |
| 04 | [Trường trong tài liệu, đánh số, danh mục](phase-04-document-fields-refresh.md) | 8–10 h | 01, 02, 03 | 1.0.2 |
| 05 | [Lệnh, hộp thoại, chèn lại](phase-05-commands-dialogs-reinsert.md) | 10–12 h | 02–04 | 1.0.2 |
| 06 | [Dải lệnh, biểu tượng](phase-06-ribbon-menu-search.md) | 4–5 h + build + CI | tên lệnh của 05 | 1.0.2 |
| 07 | [Kiểm thử, trợ giúp, phát hành](phase-07-qa-docs-release.md) | 6–8 h + CI | 04–06 | 1.0.2 |
| 08 | [1.0.3 và 1.1](phase-08-later-1-0-3-and-1-1.md) | ~30 h (1.0.3) | 1.0.2 | sau |

Song song: 01 ‖ 02 (rồi 03); 05 ‖ 06. Sở hữu tệp: 03 giữ `build-extensions.py`, `extension_content.py`; 04 giữ `hst_office_component.py`, `Jobs.xcu`; 05 giữ `dispatch.py`, `actions.py`, `Addons.xcu`, `Accelerators.xcu`, `FeatureSearch.xcu`; 06 giữ `series`, `notebookbar.ui` patch, `office-parity.json`, biểu tượng.

## Lịch và rủi ro tiến độ (nói thẳng)

- 1.0.2 MVP ≈ 50–60 h agent + 1 build `.ui` + 1–2 lượt CI Windows/macOS (3–4,5 h/lượt) + 2 lượt owner duyệt mẫu kiểu → **khoảng 8–10 ngày lịch** nếu làm liên tục. 1.0.2 đang ở nhánh `rc/1.0.2-batch4`: nếu 1.0.2 cần phát hành trong tuần này thì **không kịp**.
- Phương án: (A, đề xuất) lùi 1.0.2 khoảng 2 tuần, giữ MVP đủ; (B) phát hành 1.0.2 đúng hạn, trích dẫn vào 1.0.3; (C) 1.0.2 bản cắt tối thiểu: chỉ `vn-so` + APA 7, nhập tay + RIS, không hộp thoại quản lý thư viện (≈35 h) — vẫn có chèn lại theo số.
- Rủi ro lớn nhất: spike 01 thất bại (HTML paste làm sai phông, fieldmark nhiều đoạn hỏng khi xuất .docx) → phương án dự phòng trong phase 01, có thể tốn thêm 1–2 ngày hoặc một patch C++.
- Thứ hai: quy ước mỗi trường mỗi khác → làm thành tùy chọn của kiểu; owner/giảng viên duyệt mẫu sớm (cuối phase 03).

## Tiêu chí chấp nhận (1.0.2)

1. Chèn/sửa/chèn lại (danh sách và `[n` + Alt+Shift+I)/xóa/di chuyển → sau "Cập nhật" hoặc khi lưu, số và danh mục đúng theo kiểu; một bước Undo mỗi thao tác.
2. Lưu .docx và .odt, mở lại trong HST: 100 % trích dẫn còn mã và cập nhật được; mở .docx bằng trình soạn thảo khác thấy đúng chữ.
3. Danh mục `vn-so`: nhóm Việt trước, tác giả Việt xếp theo tên, giữ nguyên họ tên; khớp golden test của 5 kiểu.
4. Tệp 200 trang/300 trích dẫn: quét ≤0,5 s, cập nhật ≤2 s (máy build Linux).
5. Không yêu cầu mạng mới; gói qua `check-extensions.py`; test unit/runtime/CI xanh.
6. Tìm được bằng Alt+Q ("trích dẫn", "tài liệu tham khảo", "citation"); nhóm "Trích dẫn" trên thẻ Tham khảo.

## Rollback

Toàn bộ nằm trong extension + một patch `.ui` nối thêm. Gỡ lệnh/menu/ribbon (patch đảo) là tắt tính năng; tài liệu đã tạo vẫn mở được với chữ kết quả. Chi tiết từng phase.

## Câu hỏi cho owner

1. Ngày phát hành 1.0.2? Chọn A / B / C ở trên.
2. Trường/khoa mẫu để chốt kiểu `vn-so` và `vn-tac-gia-nam` (đề xuất: một trường kỹ thuật, một trường kinh tế, một trường y) và ai duyệt mẫu?
3. Bỏ hai nút gốc "Mục thư mục"/"Cơ sở dữ liệu thư mục" khỏi dải lệnh (vẫn còn trong menu Chèn)?
4. Hộp thoại trích dẫn chỉ tiếng Việt như các lệnh HST khác, hay theo ngôn ngữ giao diện (đã chuẩn bị sẵn bảng en-US)?
5. Phím: Alt+Shift+I cho "Chèn lại trích dẫn" được không; "Chèn trích dẫn" có cần phím riêng?
6. Ghi mã trường tương thích Zotero (`ZOTERO_ITEM`) để người dùng Zotero cập nhật tiếp, hay giữ mã riêng `HST_CITATION` (đề xuất: giữ riêng; 1.0.3 đọc được mã Zotero)?
7. Khi theo dõi thay đổi đang bật: chấp nhận việc cập nhật số không bị ghi thành thay đổi?
8. Mặc định của kiểu VN tác giả–năm: một danh mục xếp theo họ (NEU, UEL) hay mẫu nhóm ngôn ngữ xếp theo tên?
9. (1.0.3) Địa chỉ thư/định danh dự án ghi trong tham số `mailto` của Crossref và `tool`/`email` của NCBI (NCBI yêu cầu đăng ký)?
