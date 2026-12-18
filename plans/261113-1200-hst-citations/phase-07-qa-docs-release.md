# Phase 07 — Kiểm thử khứ hồi, trợ giúp, tài liệu, phát hành 1.0.2

Ước lượng: 6–8 h (agent) + CI Windows/macOS (3–4,5 h/lượt) + owner thử. Phụ thuộc: 04, 05, 06.

## Ma trận kiểm thử

| Mức | Nội dung | Công cụ |
|---|---|---|
| Unit (không UNO) | model, tên Việt + sắp xếp, nhập RIS/BibTeX/CSL-JSON, render 5 kiểu (golden), cụm trích dẫn, đánh số, gõ `[3`, mã trường, kế hoạch cập nhật | `python3 -m unittest discover -s tests/unit -p 'test_*.py'` |
| Gói | ≤199 dòng, SPDX, không import mạng, kiểu JSON không cũ | `scripts/build-extensions.py --verify-reproducible`, `scripts/check-extensions.py` |
| Runtime Linux (headless + Xvfb) | chèn / sửa / chèn lại / `[3` / danh mục / đổi kiểu / di chuyển đoạn / xóa / Undo / theo dõi thay đổi / chỉ đọc; lưu .docx và .odt → mở lại; lưu hai lần không đổi gì | `tests/runtime/check-citations-roundtrip.py` (từ spike 01), `check-citations-dialogs.py` |
| Hiệu năng | tệp 200 trang, 300 trích dẫn, 150 mục: quét ≤0,5 s, cập nhật ≤2 s | cùng script, ghi số vào `docs/qa-evidence/` |
| Tương thích | tệp .docx do HST tạo mở bằng Word (owner, máy Windows) và một trình soạn thảo trực tuyến: chữ đúng; Word lưu lại → HST mở → vẫn cập nhật được | thủ công, có ảnh chụp |
| Nền tảng | Windows, macOS (Python đi kèm khác Linux: không dùng gì ngoài stdlib) | CI hiện có (`docs/CI.md`) |
| Ribbon | phase 06 | test ribbon có sẵn |

## Tài liệu (chỉ những chỗ người dùng/hợp đồng thay đổi)

- Trợ giúp: `extensions/hst-vietnamese-tools/help/trich-dan.html` (mới) + mục trong `help/index.html`; không link ra ngoài `hasontech.vn` (`scripts/extension_content.py:108-113`).
- `docs/EXTENSION_CONTRACT.md` (lệnh, job lưu, tệp thư viện), `README.md` (một gạch đầu dòng tính năng), ghi chú phát hành 1.0.2 trong `plans/261112-1815-release-1-0-2/plan.md` và `docs/releases/`.
- `docs/PRIVACY.md`: 1.0.2 **không** thêm truy cập mạng; ghi một câu "thư viện tài liệu tham khảo nằm trong hồ sơ người dùng, không gửi đi". Tra cứu DOI/ISBN (1.0.3) mới cần mục riêng.
- `THIRD_PARTY_NOTICES.md`: không thay đổi (không mã/kiểu bên thứ ba); tệp kiểu ghi "soạn theo hướng dẫn …" ở trường `source`.

## Tiêu chí xong (đo được)

1. Toàn bộ test unit + gói xanh; runtime Linux xanh; CI Windows/macOS xanh.
2. Tệp mẫu luận văn (phase 01) khứ hồi .docx và .odt: 100 % trích dẫn còn mã, số và danh mục giống trước khi lưu.
3. Owner chèn 20 trích dẫn kiểu `vn-so`, chèn lại 5 lần bằng `[n` + Alt+Shift+I và bằng danh sách, đổi sang APA rồi về lại: đúng hết.
4. Không có yêu cầu mạng mới (kiểm bằng `scripts/check-extensions.py` + đọc diff).

## Rollback

Tính năng nằm gọn trong extension + một patch `.ui`. Bản vá khẩn: ẩn lệnh (gỡ khỏi `ACTION_COMMANDS`, menu, ribbon bằng patch đảo). Tài liệu người dùng đã tạo vẫn mở được với chữ kết quả.

## Kết quả thực hiện (13/11/2026)

Trạng thái: kiểm thử tự động xong trên Linux (.deb `9da1777`, hàng đợi `q261113-152859-1d11`, sha256 `1852666a…`, không overlay) và Windows (MSI 0940ee4 + .oxt của nhánh). Còn phần thử tay của owner.

| Kiểm thử | Linux | Windows (HST4) |
|---|---|---|
| Unit (`tests/unit`) | 1544 OK | — |
| Gói: `check-extensions.py`, `check-authored-lines.py` | PASS | — |
| `check-citations-commands.py` (18 mục) | 18/18 (.deb 9da1777) | 18/18 (MSI 0940ee4, giải nén `msiexec /a`, + .oxt của nhánh) |
| `check-citations-fieldmarks.py` (72 mục, gồm khứ hồi .docx/.odt, Undo, sửa, hiệu năng) | 72/72 (.deb 9da1777) | 72/72 |
| `check-citations-dialogs.py` (hộp thoại + phím Alt+Shift+I thật, Xvfb) | 20/20 (.deb 9da1777, Xvfb, giao diện vi) | không chạy: cần phiên console, đang có việc khác trên đó |
| Hiệu năng 300 trích dẫn / 150 mục, trong tiến trình | quét 0,22 s, cập nhật 0,66 s, lưu .docx 0,43 s, mở 2,71 s (máy bận, `nice`) | quét 0,07 s, cập nhật 0,55 s, lưu .docx 0,36 s, mở 1,69 s |

Lỗi tìm thấy và đã sửa (`9da1777`): trên Windows chữ kết quả của trường đọc về có CRLF giữa các đoạn → danh mục luôn bị coi là cũ, job lưu viết lại danh mục ở mỗi lần lưu. `citation_document.scan` chuẩn hóa `\r\n` → `\n`. Script runtime chạy được trên Windows (URL hồ sơ, `fundamental.ini`).

Bằng chứng: `evidence/` cạnh plan này. `docs/qa-evidence/` không tồn tại trong repo nên không tạo mới.

Còn lại: tiêu chí 3 (owner thử tay), khứ hồi qua Word đã được coordinator thử (Word 16) và xử lý ở phase 04; ghi chú phát hành 1.0.2 thuộc người phụ trách phát hành; macOS chưa có bản dựng.

### Cập nhật 13/11 chiều (`39ef7db`)

- Tra cứu trực tuyến (quyết định quyền riêng tư §4.4): đủ năm điều kiện, kiểm bằng `tests/unit/test_citation_lookup_ui.py` (hộp thoại thật qua dialog giả; đã thử đột biến) và hai kiểm runtime (khóa `/org.hasontech.hstoffice.Citations/OnlineLookup` thật trong registry; nguồn đã chèn nằm trong .docx). Proxy của kiểm tra cập nhật được dùng. `docs/PRIVACY.md`: bản rút gọn, chờ chủ dự án duyệt.
- Engine gộp tới `7fbc5de` (không gửi địa chỉ liên hệ mặc định; dịch vụ bận thì dừng 60/30 s; nhãn danh mục `1.`).
- Kiểm hộp thoại trên Windows: `check-citations-dialogs.py --windows` (`citations_dialogs_win32.py`) chạy trong phiên riêng của người kiểm qua `citations-dialogs-own-session.ps1`. Phiên ngắt kết nối không nhận SendInput (lỗi 5), nên phím được gửi bằng thông điệp bàn phím vào cửa sổ cùng trạng thái phím bổ trợ; VCL xử lý như phím thật, kể cả Alt+Shift+I. HST4 (MSI 9da1777 + .oxt nhánh): 20/20. HST5 không dùng được: kiemtra không có phiên, Windows 11 Pro chỉ một phiên tương tác.
- Lỗi tìm thấy nhờ kiểm Windows và đã sửa: hộp thoại nguồn cao 743 px, vượt màn hình 1366×768; nay khoảng 710 px.
- MSI 9da1777 (`q261113-160945-32e0`) trên HST4: lệnh 18/18, fieldmark 72/72 (test của chính commit đó); với .oxt 1e46fd5 và test mới: 20/20, 60/60.
- Bản dựng của `39ef7db`: Linux `q261113-171600-26bd`, Windows `q261113-171602-6bab` (đang chờ).

### QA cuối (`39ef7db`, 14/11/2026)

| Bản dựng | Lệnh | Fieldmark (khứ hồi, Undo, hiệu năng) | Hộp thoại + Alt+Shift+I |
|---|---|---|---|
| Linux .deb `q261113-231840-d0e9` (sha256 `22994c94…`), không overlay | 20/20 | 72/72 (lần đầu 71/72: mốc 0,6 s khi không đổi gì bị trượt, 0,654 s, lúc máy tải 12–16; chạy lại 0,433 s) | 20/20 (Xvfb, vi) |
| Windows MSI `q261113-232223-c156` (sha256 `c3e386d6…`, bản .mo đã sửa), giải nén `msiexec /a` trên HST4 | 20/20 | 72/72 | 20/20 (phiên riêng của kiemtra, giao diện tiếng Việt) |

Bản MSI cũ `q261113-181135-cd84` cũng xanh cả ba nhưng đã bị hủy (bản .mo cũ). Bằng chứng: `evidence/*39ef7db*`, `evidence/windows-c156-screens/`.
