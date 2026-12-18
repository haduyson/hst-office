# Phase 14 — Đợt D: hộp thoại chung toàn ứng dụng

Executor: **Claude worker** — có hộp thoại lớn và nhạy (Tùy chọn có cây trang và trang HST; Tìm và thay đã có tab Word; chữ ký số; xuất PDF), cần đọc `.cxx` và giữ hành vi.
Phụ thuộc: 10 đã gộp; danh sách đợt D được duyệt. Ước lượng: 3,5 ngày (~20–25 hộp thoại).

## Quy trình
Như "Quy trình chung cho mọi đợt 11–14" trong [phase 11](phase-11-dot-a-writer.md).

## Phạm vi (sơ bộ)
Tìm và thay, Kiểm chính tả, Từ đồng nghĩa, Siêu liên kết, Ký tự đặc biệt, Dán đặc biệt, Tự sửa, Tùy chọn (khung + Chung, Ngôn ngữ, Lưu, Bảo mật), Chữ ký số, Thuộc tính tài liệu, Mẫu, Kiểu mới, Chọn macro, Tùy biến, Thu phóng, Đi tới trang, Xuất PDF (thẻ Chung), Mật khẩu, Lưu thay đổi?, Sửa từ điển, Chèn đối tượng, Định dạng số, In cổ điển.

## Tệp sở hữu
- `.ui` (45 tệp; danh sách chính xác của phase 09 cho các hộp thoại đợt D trong [dialog-list.md](dialog-list.md), sinh từ `reports/dialog-inventory.json` — đổi danh sách thì sinh lại; trang dùng chung chỉ đợt sở hữu sửa, đợt khác chụp và báo):
  - `cui/uiconfig/ui/{aboutdialog,accelconfigpage,customizedialog,eventsconfigpage,hyperlinkdlg,hyperlinkdocpage,hyperlinkinternetpage,hyperlinkmailpage,hyperlinknewdocpage,macroselectordialog,menuassignpage,objecttitledescdialog,optgeneralpage,optionsdialog,optlanguagespage,optpathspage,optsavepage,optsecuritypage,optuserpage,optviewpage,pastespecial,securityoptionsdialog,specialcharacters,spellingdialog,thesaurus}.ui`
  - `desktop/uiconfig/ui/extensionmanager.ui`
  - `filter/uiconfig/ui/{pdfgeneralpage,pdflinkspage,pdfoptionsdialog,pdfsecuritypage,pdfsignpage,pdfuserinterfacepage,pdfviewpage}.ui`
  - `sfx2/uiconfig/ui/{custominfopage,descriptioninfopage,documentfontspage,documentinfopage,documentpropertiesdialog,securityinfopage,templatedlg}.ui`
  - `svx/uiconfig/ui/{compressgraphicdialog,findreplacedialog}.ui`
  - `sw/uiconfig/swriter/ui/statisticsinfopage.ui`
  - `xmlsecurity/uiconfig/ui/{digitalsignaturesdialog,selectcertificatedialog}.ui`
- `.cxx` chỉ khi cần, liệt kê trong báo cáo.
- `tests/runtime/data/dialog-layout-d.json`
- Patch: `patches/libreoffice/hst-ui-coat-dialogs-d.patch`
- Lưu ý: `optgeneralpage.ui` từng bị hst-document-tabs.patch sửa (công tắc tab tài liệu) — giữ nguyên điều khiển đó. Panel In HST thuộc phase 03, không thuộc đợt này.

## Kiểm tra
- Đỏ/xanh `hst_dialog_layout_check.py`; gla11y; `check-access-keys.py` (phím truy cập không trùng) đạt; UITest cui/svx (find-replace, options, hyperlink, special characters) đạt; luồng ký số và xuất PDF chạy thật một lần trên Windows (không chạm USB token: dùng chứng chỉ thử).

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Tùy chọn quá cao ở 1366×768 | Cao × Trung bình | Trang cuộn trong khung; kiểm từng trang thuộc danh sách |
| Tìm và thay có hai chế độ (tab Tìm/Thay) đổi chiều cao động | Trung bình × Thấp | Đo cả hai tab |
| Hộp thoại ký số trên Windows chạm thiết bị | Thấp × Cao | Chỉ chứng chỉ thử; không USB token |

## Hoàn tác
Revert `hst-ui-coat-dialogs-d.patch`.
