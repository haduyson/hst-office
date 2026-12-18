# Phase 11 — Đợt A: Writer và trang chữ/đoạn/trang dùng chung

Executor: **Claude worker** — đợt nặng nhất, nhiều `.ui` đã bị `hst-dlg-*` sửa theo Word (Phông chữ, Đoạn văn, Trang, Viền, Bảng, Hình, Số trang, Đếm từ) và có `.cxx` tính kích thước động.
Phụ thuộc: 10 đã gộp; danh sách đợt A đã được chủ dự án duyệt (phase 09). Ước lượng: 4 ngày (~25–30 hộp thoại).

## Quy trình chung cho mọi đợt 11–14
1. **Đo trước:** `hst_dialog_layout_check.py` + ảnh trước (`HST_UI_COAT=1`, gói sau phase 10) cho mọi hộp thoại của đợt: Linux/Windows, sáng/tối, 100/125 %, vi_VN và en_US.
2. **Sửa bố cục theo sổ quy tắc** (`reports/layout-rulebook.md`): căn cột nhãn, đồng độ rộng ô số theo cột, khoảng cách nhóm 12, hàng 6, bỏ `height-request`/`width-request` cố định gây cắt chữ, chia thẻ/cuộn khi không vừa màn hình. Chỉ sửa `.ui`; sửa `.cxx` chỉ khi mã đặt kích thước cứng (`set_size_request`, `get_approximate_digit_width()*n` quá nhỏ) — ghi lý do từng chỗ.
3. **Không đổi:** id widget, handler, thứ tự Tab, mnemonic, chuỗi (đề xuất đổi chuỗi ghi vào báo cáo cho phase 15), chức năng.
4. **gla11y** từng `.ui` trước khi gửi build; không suppression mới.
5. **Kiểm đỏ/xanh:** thêm các hộp thoại của đợt vào `tests/runtime/hst_dialog_layout_cases.py` (tệp của phase 09 — mỗi đợt chỉ thêm tệp dữ liệu riêng `tests/runtime/data/dialog-layout-<đợt>.json`, không sửa tệp chung); đỏ trên gói trước, xanh trên gói sau. UITest hiện có của module đạt.
6. **Ảnh sau** cùng bộ với bước 1; ảnh cạnh nhau cho chủ dự án duyệt; mở hộp thoại ≤ +2 % (đo 10 hộp thoại đầu của đợt trên HST1).
7. **Rà chéo** diff bởi Codex Sol (đợt Claude) hoặc Claude (đợt Codex).

## Phạm vi đợt A (sơ bộ; chốt ở phase 09)
Ký tự, Đoạn văn (gồm ô số thụt lề/giãn cách — mục đã biết 3 px), Kiểu trang/Trang (lề — mục đã biết 3 px), Đầu/Chân trang, Cột, Viền và tô, Dấu đầu dòng và đánh số, Chèn bảng, Thuộc tính bảng, Hình/khung/bao quanh, Ngắt, Số trang, Chú thích ảnh, Cước chú, Đếm từ, Mục lục, Đánh dấu, Trường, Đánh số dòng, Phong bì, Nhãn, Trộn thư bố cục, Thư mục tham khảo.

## Tệp sở hữu
- `.ui` (70 tệp; danh sách chính xác của phase 09 cho các hộp thoại đợt A trong [dialog-list.md](dialog-list.md), sinh từ `reports/dialog-inventory.json` — đổi danh sách thì sinh lại; trang dùng chung chỉ đợt sở hữu sửa, đợt khác chụp và báo):
  - `cui/uiconfig/ui/{areatabpage,asiantypography,borderpage,charnamepage,croppage,effectspage,numberingoptionspage,numberingpositionpage,pageformatpage,paragalignpage,paraindentspacing,paratabspage,pickbulletpage,pickgraphicpage,picknumberingpage,pickoutlinepage,positionpage,textflowpage,transparencytabpage,twolinespage}.ui`
  - `sfx2/uiconfig/ui/managestylepage.ui`
  - `svx/uiconfig/ui/headfootformatpage.ui`
  - `sw/uiconfig/swriter/ui/{autotext,bulletsandnumbering,characterproperties,columnpage,dropcapspage,endnotepage,envaddresspage,envdialog,envformatpage,envprinterpage,fielddialog,flddbpage,flddocinfopage,flddocumentpage,fldfuncpage,fldrefpage,fldvarpage,footendnotedialog,footnoteareapage,footnotepage,formattablepage,frmaddpage,frmtypepage,frmurlpage,hstbordersdialog,hstframesizepage,hstpageborderpage,hsttablealtpage,hsttablecellpage,hsttablerowpage,insertcaption,inserttable,numparapage,pagenumberdlg,paradialog,picturedialog,picturepage,tablecolumnpage,tableproperties,tabletextflowpage,templatedialog8,textgridpage,tocdialog,tocentriespage,tocindexpage,tocstylespage,wordcount,wrappage}.ui`
- `.cxx` tương ứng chỉ khi cần (ví dụ `cui/source/tabpages/paragrph.cxx`, `page.cxx`, `chardlg.cxx`, `sw/source/ui/frmdlg/frmpage.cxx`, `sw/source/ui/table/*`), liệt kê trong báo cáo đợt.
- `tests/runtime/data/dialog-layout-a.json`
- Patch: `patches/libreoffice/hst-ui-coat-dialogs-a.patch`
- Lưu ý: `borderpage.ui`, `areatabpage.ui`, `paraindentspacing.ui` cũng xuất hiện trong Sheets/Slides — chỉ đợt A sửa; đợt B/C chụp và báo lỗi cho đợt A.

## Kiểm tra
- Trang và Đoạn văn: khoảng hở giữa ô số ≥ 4 px (mục tiêu 6) ở 100/125 % Linux/Windows — test chạy thật đỏ trước/xanh sau.
- Mọi hộp thoại đợt A: 0 lỗi cắt chữ VI/EN, vừa 1366×768 @100 % và 1920×1080 @125 %.
- `tests/runtime` hiện có cho hộp thoại Word-parity (ví dụ `check-sheets-page-tab.py` không thuộc A; với A: kiểm launcher `check-ribbon-launchers.py` mở đúng thẻ).

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Patch đợt A xung đột với 24 patch `hst-dlg-*` khi rebase lên rc/1.0.3 | Trung bình × Trung bình | Đặt cuối series; `apply-patches.sh --check` mỗi commit |
| Trang dùng chung đổi làm xấu ở Sheets/Slides | Trung bình × Trung bình | Chụp cả ba module cho trang dùng chung |
| Hộp thoại to ra ở 125 % | Trung bình × Trung bình | Quy tắc vừa màn hình; chia thẻ |

## Hoàn tác
Revert `hst-ui-coat-dialogs-a.patch` (độc lập với các đợt khác vì tệp không giao nhau).

## Ghi chú từ phase 10 (S0, 20/11 12:15)
- Sau khi nới khoảng cách, trên Linux gtk3 @100 % Đoạn văn (paraindentspacing.ui) vượt 1366×768 (700 px). Đợt này PHẢI đưa về vừa 1366×768 trước phase 15 (D2 là cổng cứng; phase 10 tạm chấp nhận vượt vì chưa phát hành).
