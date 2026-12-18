# Phase 08 — Phần chuyển sang 1.0.3 và 1.1

Mỗi mục là một phase con khi tới lượt; ở đây chỉ chốt phạm vi, tệp chính và điều kiện. Phụ thuộc chung: 1.0.2 đã phát hành và có phản hồi người dùng.

## 1.0.3 (ước lượng 25–32 h agent + 1 lượt CI)

### 8A. Tra cứu trực tuyến chỉ khi bấm (DOI, ISBN, PubMed ID, arXiv ID) — 8–10 h
- Nút "Tra cứu" trong ô nhập; không bấm thì không có yêu cầu mạng nào; mất mạng → báo và vẫn nhập tay được.
- Tệp: `citation_lookup.py` (dựng yêu cầu, chuyển kết quả → CSL-JSON, thuần), `citation_lookup_http.py` (tiến trình riêng, một GET có thời hạn, không cookie, User-Agent `HSTOffice/<bản>`, như `error_report_http.py`; chạy qua `banner_fetch._run`, cách `error_report_send.py:64-75`).
- Sửa `scripts/extension_content.py`: thêm `citation_lookup_http.py` vào nhóm được phép import HTTPS (`:37`, `:133`) và các máy chủ vào `HOST_ALLOW` (`:16`) — danh sách chốt theo báo cáo nghiên cứu mục 5 (doi.org/Crossref, Open Library, NCBI E-utilities, arXiv).
- `docs/PRIVACY.md`: mục mới — gửi gì (chỉ mã DOI/ISBN/PMID/arXiv người dùng gõ), tới đâu, khi nào (chỉ khi bấm), cách tắt hẳn (khóa cấu hình quản trị như cập nhật). Cập nhật `docs/EXTENSION_CONTRACT.md` dòng "Không có: mạng".
- Thứ tự: DOI qua doi.org (Accept CSL-JSON; Crossref làm dự phòng) > PubMed ID > arXiv > ISBN qua Open Library. Không dùng Google Books (cần khóa, khi thử không khóa thì bị từ chối vì hết hạn mức). Kết quả đi qua bước "sửa tên Việt" của phase 02.
- Rủi ro: sách Việt (978-604) ít có trong Open Library (khoảng 4 152 bản ghi có tiền tố 978604) → báo "không tìm thấy, hãy nhập tay"; dịch vụ đổi API → lỗi rõ, không treo.

### 8B. Đọc trích dẫn của tài liệu tạo ở nơi khác — 8–10 h
- Zotero (`ADDIN ZOTERO_ITEM CSL_CITATION {…}`, `ADDIN ZOTERO_BIBL`), Mendeley Desktop (`ADDIN CSL_CITATION {…}`): đã là fieldmark `UNHANDLED` khi mở .docx (`DomainMapper_Impl.cxx:8850-8877`); lệnh "Chuyển trích dẫn sang HST" đổi mã, giữ `itemData`.
- Trích dẫn gốc của Word (`CITATION Tag \l 1066`): mở thành trường thư mục chỉ còn Identifier/Title (`DomainMapper_Impl.cxx:8779-8798`); đọc nguồn `b:Sources` từ `InteropGrabBag["OOXCustomXml"]` (`WriterFilter.cxx:244`), ghép theo `b:Tag`, thay bằng fieldmark HST.
- Trường thư mục gốc LibreOffice (`.odt` cũ): đọc `Fields` của `SwAuthorityField` → CSL-JSON.
- EndNote (`ADDIN EN.CITE`) để 1.1 (dữ liệu nằm trong `fldData`/XML riêng).

### 8C. Xuất và nhập thêm — 4–5 h
- Xuất thư viện hoặc các mục của tài liệu ra RIS, BibTeX, CSL-JSON.
- Nhập EndNote XML và PubMed `.nbib` (thứ tự ưu tiên theo báo cáo mục 4).
- "Bỏ liên kết trích dẫn" (đổi thành chữ thường trước khi nộp bản cuối, có cảnh báo).

### 8D. Thêm kiểu — 5–7 h
Harvard (Cite Them Right), Chicago 18 tác giả–năm, MLA 9 (danh sách cuối cùng theo báo cáo mục 3).

## 1.1

- Kiểu chú thích (Chicago notes–bibliography): dùng `Wrapper="Footnote"` của `.uno:TextFormField` (`textfld.cxx:887-904`), "Sđd", "Tlđd" (ibid) theo vị trí.
- ISO 690 (số và tác giả–năm), kiểu riêng của tạp chí Việt Nam, kiểu tùy biến (sửa tùy chọn → lưu thành kiểu của người dùng); nhập tập con CSL 1.0.2 từ tệp `.csl` người dùng tự chọn (CC BY-SA: không đóng gói sẵn, hoặc đóng gói kèm ghi công nếu owner muốn).
- Dán một dòng tài liệu tham khảo đã định dạng → tách trường (offline theo mẫu; trực tuyến qua Crossref chỉ khi bấm).
- Panel thanh bên "Nguồn" (danh sách trích dẫn trong tài liệu, nhảy tới, đếm số lần trích).
- Tự nhận `[3]` khi gõ (bộ nghe phím) — chỉ sau khi đo độ trễ gõ trên Windows/macOS.
- Tùy chọn ghi kèm `b:Sources` (customXml) khi lưu .docx để trình quản lý nguồn của Word thấy danh sách.
- Nhiều danh mục (theo chương).

## Cập nhật 13/11/2026 — owner đưa toàn bộ phạm vi vào 1.0.2; phần bộ máy (Python thuần) đã làm ở nhánh `feat/citations-engine`

Chi tiết và API: [phase 02](phase-02-data-model-library-import.md), [phase 03](phase-03-formatting-engine-styles.md), [báo cáo](../reports/fullstack-developer-261113-1220-citations-engine.md).

| Mục | Phần bộ máy (xong) | Còn lại (UNO/giao diện, phase 04–07) |
|---|---|---|
| 8A Tra cứu | `citation_lookup_ids.py` (DOI/PMID/arXiv/ISBN), `citation_lookup.py` (thứ tự doi.org > Crossref; NCBI; arXiv; Open Library; giãn cách 3 s arXiv, 0,34 s NCBI, 1 s Open Library; `LookupConfig(enabled, contact, version, proxy)`; `lookup_reference` = Crossref `query.bibliographic`), `citation_lookup_convert.py`, `citation_lookup_http.py` (tiến trình riêng qua `banner_fetch._run`, chỉ HTTPS tới 8 máy chủ, cả sau chuyển hướng); `extension_content.py` đã cho phép | Nút "Tra cứu" (chỉ khi bấm), khóa cấu hình quản trị `enabled`, giá trị `contact` (câu hỏi owner), `docs/PRIVACY.md` (bản nháp trong báo cáo), `docs/EXTENSION_CONTRACT.md` dòng "Không có: mạng" |
| 8B Đọc trích dẫn nơi khác | — (thuộc phase 04 `citation_codes.py`) | như kế hoạch |
| 8C Xuất/nhập thêm | xuất RIS/BibTeX/CSL-JSON; nhập EndNote XML, .nbib, .enw | lệnh/hộp thoại; "Bỏ liên kết trích dẫn" |
| 8D Kiểu thêm | Harvard, Chicago tác giả–năm, MLA 9 | — |
| 1.1 | Chicago chú thích (bộ máy + hợp đồng chú thích), ISO 690 số/tác giả–năm, "Kiểu của tôi", nhập `.csl` (tập con), dán dòng TLTK → tách trường (offline + Crossref khi bấm), mẫu có tên cho biến thể trường/tạp chí | panel thanh bên, tự nhận `[3]`, nhiều danh mục, `b:Sources`, hộp thoại |
