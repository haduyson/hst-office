---
title: "Trộn thư (mail merge) UI/UX for Vietnamese users"
status: in-progress
created: 2026-11-13
owner-request: "chức năng Trộn thư nên fix lại UI UX để phù hợp với người Việt sử dụng" (13/11/2026)
branch: feat/mail-merge-ux (worktree /home/wt-mail-merge, base origin/rc/1.0.2-batch4)
---

# Trộn thư — redesign

## Outcome
A Vietnamese office worker makes giấy mời / phiếu lương / giấy chứng nhận / thông báo from an Excel (.xlsx),
.ods or CSV list in four clicks on the "Gửi thư" tab: choose list → insert fields → preview → finish, with
Vietnamese number/date formatting, and one PDF/DOCX per person named from fields. No "database" concepts.

## Audit (1.0.2-batch4 build, Linux, screenshots in `audit/`)
1. Ribbon mixes "phối thư"/"trộn thư"; buttons "Nguồn sổ địa chỉ", "Nguồn dữ liệu" are database jargon; the record
   box has no label; nav buttons stay disabled until the wizard ran; "Email" is English; "Đổ bóng trường".
2. Wizard step 1 starts with "Đổi cơ sở dữ liệu" and "Nguồn dữ liệu … chưa được đăng ký" (a02).
3. Step 3 assumes a Western address block: "<Tuổi tác>" (mistranslated Title), <Tên> <Họ>, Mã bưu điện, Quốc gia;
   Vietnamese headers show "< chưa khớp >" and "Tiếp theo" stays disabled until fields are matched (a07-step3).
4. Step 4 greets "Thưa ông <Họ>" (Vietnamese address people by given name) and blocks "Tiếp theo" again (a07-step4).
5. Adding a CSV opens "Thiết lập kết nối văn bản" (separator, charset "Hệ thống") — users cannot answer it (a05).
   "Tạo" list dialog has US fields (Mã bưu điện, Quốc gia, "Tuổi tác") (a04).
6. "Cơ sở dữ liệu Exchange" (untranslated), shows "Bibliography" (a11). "Trường" opens the generic Fields dialog
   on the Tài liệu tab: inserting a column takes 5 clicks (a12).
7. Merged values: 1500000 (no grouping), dates 07/03/85 (2-digit year); no "đọc thành chữ".
8. Output dialog (a15): data-browser toolbar, "Bibliography", file names from one column only, PDF needs
   format list; saving without format gave `.tmp` files in the UNO merge.
9. Phone numbers / CCCD from CSV lose leading zeros when the driver types the column as number.

## Design (mockups in `mockups/`)
Gửi thư tab groups keep the familiar order (Tạo, Bắt đầu, Chèn trường, Xem trước, Hoàn tất; ribbon audit
fable52-261113-1224). Mockup 01. Dialogs: 02 recipients, 03 insert field, 04 finish.

Data handling is invisible: HST reads the chosen file in a hidden Sheets document, writes a typed staging
copy (.ods: text stays text, dates are dates, computed "bằng chữ" and file-name columns, only checked
recipients, chosen order) under the user profile and registers it as data source "HST Trộn thư <id>".
The document remembers the list (user-defined property `HSTMailMerge`, JSON) and re-connects itself on another
machine as long as the source file is reachable. The LibreOffice engine (`com.sun.star.text.MailMerge`) does
every output; fields carry vi-VN number formats (`#.##0`, `DD/MM/YYYY`, `"ngày "DD" tháng "MM" năm "YYYY`),
verified to survive ODF save and engine merge. Preview writes the record's formatted values into the
fields (`Content`), so no wizard is needed.

## Scope (owner 13/11: the whole redesign ships in 1.0.2)
| Item | Round 1 (a6c65ba) | Round 2 |
|---|---|---|
| Recipients: file (.xlsx/.xls/.ods/.csv, UTF-8/cp1258, sheet choice), list dialog ☑, search, sort by given name | ✔ | |
| Chọn người nhận ▾: Nhập danh sách mới (editor → .xlsx/.ods), Chọn từ danh bạ | | ✔ |
| Bắt đầu trộn thư ▾ (Thư, Phong bì, Nhãn, Thư điện tử, Văn bản thường, full wizard) | | ✔ |
| Chèn trường trộn (dialog, 7 formats) | ✔ | ▾ column list + Định dạng trường |
| Khối địa chỉ (Vietnamese order, no postcode), Dòng chào (Ông/Bà/Anh/Chị, given name) | | ✔ |
| Quy tắc ▾: Nếu…Thì…Khác, Bỏ qua bản ghi nếu, Hỏi, Đặt số thứ tự | | ✔ |
| Preview, Bản ghi đầu/trước/sau/cuối, "Bản ghi n / N", Tìm người nhận | ✔ | |
| Kiểm tra lỗi (empty fields, missing columns, bad e-mail, same file name, no field) | | ✔ |
| Hoàn tất và trộn ▾: edit, print, e-mail, PDF/DOCX per person (pattern `{Cột}`) | ✔ | ▾ items |
| Full wizard vi strings (Danh xưng, Kính gửi bà <Tên>, Đổi cơ sở dữ liệu, trộn thư) | | ✔ (l10n/vi-overrides.jsonl) |

Design for round 2: the address block, greeting and every rule are computed columns of the staging copy
(multi-line values render as lines, verified), so preview and engine output stay identical; "Bỏ qua bản ghi
nếu" filters rows. ▾ menus: GenericPopupToolbarController + a Python PopupMenuController (Controller.xcu).

## Phases
| # | Phase | File | Status |
|---|---|---|---|
| 1 | Data: read source, staging, data source, document metadata | [phase-01](phase-01-data-and-staging.md) | in progress |
| 2 | Fields, formats, preview | [phase-02](phase-02-fields-and-preview.md) | in progress |
| 3 | Dialogs: recipients, insert field, finish | [phase-03](phase-03-dialogs.md) | in progress |
| 4 | Output: merge, print, PDF/DOCX per person, email | [phase-04](phase-04-output.md) | in progress |
| 5 | Commands + Gửi thư ribbon patch + help + tests | [phase-05](phase-05-ribbon-help-tests.md) | in progress |
| 6 | Full redesign: ▾ menus, new list, address book, block, greeting, rules, check, wizard strings | [phase-06](phase-06-full-redesign.md) | in progress |

## Constraints
- Reuse the LibreOffice engine; Python UNO in `extensions/hst-vietnamese-tools`; no C++ in the MVP.
- ≤199 lines per authored file; vi + en-US texts; no Microsoft names in UI; no trailing "…" on vi labels.
- Terminology: "Trộn thư" (never "phối thư"); "Tô nền trường"; record box label "Bản ghi".
- Ribbon change in its own patch appended to `series`; .ui/.po hunks against pristine tarballs.

## Acceptance
- From a blank document: choose `danh-sach.xlsx` → insert "Họ và tên", "Số tiền" → preview shows
  "1.500.000" → "Xuất PDF riêng cho từng người" with pattern `Giấy mời - {Họ và tên}` gives one PDF per checked
  person with that name.
- Unchecked recipients never appear in preview or output; leading zeros of phone numbers survive.
- Unit tests for the pure logic pass; fresh-apply of the series exits 0; access-key check strict passes.

## Risks
- DOCX save of formatted merge fields: format switches may not round-trip (engine export) — documented.
- Python preview writes values into fields; "Xem trước" off restores `<Cột>`; saving while previewing keeps the
  values (as in the reference app).
- Email depends on the user's SMTP settings (Tùy chọn ▸ HST Writer ▸ Trộn thư điện tử).
