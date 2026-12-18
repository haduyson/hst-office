# Giãn dòng "Nhiều" (Bội số) theo số dòng như Word

Ngày 23/11/2026, giờ Asia/Saigon. Việc chủ dự án duyệt lúc 11:15 cho 1.0.4. Phương án A của `debugger-261123-1052-writer-columns-line-spacing.md`, Lỗi 2.

## Kết quả

- Nhánh `fix/line-spacing-multiple-1.0.4` @ `a6d3aebe`, tách từ `25d74d35`, đã push. Chưa merge main.
- Patch mới `patches/libreoffice/hst-line-spacing-multiple-like-word.patch`, thêm đúng một dòng cuối `series`. Patch áp sạch ở fuzz 0 lên cây đã áp toàn bộ series.
- Thêm 9 dòng vào `l10n/vi-overrides.jsonl` và 2 tệp test runtime.
- CppUnit `CppunitTest_svx_hst_line_spacing` đỏ trước khi sửa và xanh sau khi sửa. Test runtime UITest đỏ trên gói cũ và xanh trên overlay. Đã thử thật bằng gtk3 trên Xvfb.
- S0 đã được báo ngay khi có test xanh.

## Thay đổi

1. **Bộ chuyển đổi dùng chung.** Tệp `svx/source/dialog/hstlinespacing.cxx` và `include/svx/hstlinespacing.hxx` (SPDX LicenseRef-HST-Proprietary).
   - Giá trị của ô là phần trăm, với `digits=2`. Vì thế 130 hiển thị là 1,30 dòng, còn thuộc tính `SvxLineSpacingItem` vẫn lưu 130%.
   - Số trơn được hiểu là số dòng: "1,3", "1.3" và "1,30" đều ra 130%. Số có "%" được hiểu là phần trăm: "130%" và "130 %" ra 130%.
   - Nhận cả "," lẫn "." làm dấu thập phân, cùng dấu thập phân của locale.
   - Làm tròn half-up về một phần trăm (0,01 dòng). Văn bản không phải số thì bị bỏ, ô giữ giá trị cũ.
   - Phạm vi 0,06–132 dòng (6–13200%), bước 0,5 dòng như Word. Ô hiển thị 2 chữ số thập phân theo dấu thập phân của locale.
   - Theo đúng Word, "130" không có "%" là 130 dòng, nên bị kẹp về 132.
2. **Hộp Đoạn văn (cui, `paragrph.cxx/.hxx`, `paraindentspacing.ui`).**
   - Ô `spinED_LINEDISTPERCENT` chuyển sang `weld::SpinButton` và dùng bộ chuyển đổi trên.
   - Các phép đọc và ghi (Reset, FillItemSet, LineDistHdl) dùng thẳng phần trăm.
   - `.ui`: adjustment đổi sang 0,06–132, bước 0,5, `digits` 2.
3. **Popup Giãn dòng (svx `ParaLineSpacingControl`, `paralinespacingcontrol.ui`).** Popup này dùng chung cho ribbon và thanh bên.
   - Ô giá trị tùy chỉnh dùng cùng bộ chuyển đổi.
   - Thêm hai nút 2,5 và 3,0 (Mode PROP 250 và 300), cùng phong cách nút và biểu tượng `lc_spacepara2`.
   - Thêm mục "Tùy chọn giãn dòng" (biểu tượng `lc_paragraphdialog`) ngay dưới các nút nhanh, như thứ tự của Word. Mục này gửi `SID_PARA_DLG` ở chế độ async. Trước đó nó đặt trang được khôi phục là "indents" cho cả ba hộp Đoạn văn: Writer, Calc và Draw/Impress.
   - Mục này bị tắt khi lệnh không dùng được.
   - Bố cục cũ giữ nguyên: khung "Giá trị tự chọn" vẫn nằm dưới cùng.
4. **Tiếng Việt.**
   - Ba chuỗi mới nằm trong hunk `translations/source/vi/svx/messages.po`: "Giãn dòng: 2,5", "Giãn dòng: 3,0" và "Tùy chọn giãn dòng". Theo quy tắc của chủ dự án ngày 06/11 (`vi_ellipsis.py`), nhãn tiếng Việt không có dấu "…".
   - Thêm override cho các nút cũ: "Giãn dòng: 1,0 / 1,15 / 1,5 / 2,0". Trước đây có nút chỉ hiện "Giãn cách: 1".
   - Danh sách chế độ trong popup đổi theo tên ở hộp Đoạn văn: Nhiều, Tối thiểu, Cộng thêm, Chính xác. Bản dịch gốc ghi sai "1,5 dòng" cho mục 1.15 Lines; nay sửa thành "1,15 dòng".
5. **Định dạng tệp: không đổi.**
   - DOCX `w:line="312" w:lineRule="auto"` mở ra 130%, hiện 1,30, và lưu lại vẫn là 312.
   - ODT vẫn ghi `fo:line-height` theo % như cũ, vì thuộc tính không đổi.

## Kiểm thử

| Kiểm | Kết quả |
|---|---|
| CppUnit ĐỎ, `10f1864c` (cài đặt rỗng), job `q261123-113925-b59c` | 4/5 ca hỏng (Expected 130, Actual -1…) |
| CppUnit XANH, `a6d3aebe`, job `q261123-120423-e03c` (`--modules Library_cui,UIConfig_cui,UIConfig_svx,AllLangMoTarget_svx`) | PASS (5 ca: "1,3", "1.3", "130%", làm tròn, chuỗi sai, phạm vi, hiển thị "1,30") |
| `gla11y-fresh-tree.sh` (8 module UI) + `check-ribbon-layout.py --tree`, large-icons, v3-parity | 0 fatal, 0 lỗi |
| `check-access-keys.py`; unittest `test_check_access_keys`, `test_vi_no_ellipsis`, `test_vi_terms`, `test_vi_tone_placement`, `test_apply_patches_check`, `test_license_policy`; `check-authored-lines.py` | OK |
| `tests/runtime/check-dialogs-writer.py line-spacing line-spacing-others paragraph`, gói 1.0.4 CI (05741462), svp | 14 lỗi: hiện "130%", "1,3" ra 6, "1.3" ra 13 (đỏ) |
| Cùng lệnh, gói đó + overlay `a6d3aebe` | tất cả đạt: Writer, DOCX 312, Impress, Draw và ca `paragraph` cũ |
| Thử tay bằng gtk3 trên Xvfb :93, overlay | Writer: hộp hiện 1,30. Popup hiện 1,30; gõ "1.3" vào popup ra 130%. "Tùy chọn giãn dòng" mở tab Thụt lề và Giãn cách, dù lần trước hộp được đóng ở tab Tab. Calc (chữ trong hình): hộp hiện 1,30; gõ "1.3" ra 130% (gói cũ: "1,3" ra 6%) |

Ảnh trước và sau ở `plans/reports/assets/line-spacing-multiple-261123/`:
- hộp thoại: `before/after-dialog*.png`;
- popup: `before/after-popup-crop.png`, `after-popup-modes-crop.png`;
- Calc: `before/after-calc-*.png`;
- mục Tùy chọn giãn dòng: `after2-dialog-tabpage.png` rồi `after2-options.png`.

Overlay của hàng đợi không mang `.ui` và `svx.mo`. Khi thử, tôi chép các tệp `.ui` từ cây đã vá và tạo `.mo` bằng `msgfmt` từ po đã qua `merge-vi.py` và `apply-overrides.py`. Overlay chỉ dùng để thử; bản giao vẫn phải là bản build đủ.

## Ghi chú

- Calc không có trong test UITest tự động. Trong Calc, hộp Đoạn văn chỉ mở được khi đang sửa chữ trong hình, mà lượt svp/UITest vào được chế độ đó thì office hỏng (abort trong `~SfxTabDialogController` → `get_help_id`). Lỗi này có cả trên gói cũ, không do patch này gây ra. Với gtk3, đường này chạy đúng; Calc đã được thử tay như ghi ở trên.
- Job `q261123-115309-477e` là job tôi gửi nhầm cho commit đỏ. Lệnh huỷ không dừng được job đang chạy, nên nó chạy hết, ra 0 pass và 1 fail đúng như dự kiến cho bản đỏ. Job này không ảnh hưởng gì.
- Job `q261123-115330-f3a3` hỏng ở bước link. Nguyên nhân là `cui.build` chạy song song với `Library_merged`, nên cui link vào libmergedlo cũ. Job gửi lại bằng đích gbuild `Library_cui` thì chạy đúng.
- Dọn dẹp: đã dừng Xvfb :93 và mọi soffice tôi bật. Đã xoá `/data/hst-agents/line-spacing-multiple` và cây nháp. Đã xoá worktree `/home/wt/line-spacing-multiple`.

## Câu hỏi còn mở

- English UI: hai nút mới ghi "Spacing: 2.5" và "Spacing: 3", theo kiểu chuỗi gốc "Spacing: 2". Bản tiếng Việt ghi 1,0 / 2,0 / 3,0 như Word. Có cần đổi cả nhãn tiếng Anh thành 1.0 / 2.0 / 3.0 không?

Status: DONE
Summary: Chế độ "Nhiều" ở hộp Đoạn văn và popup Giãn dòng (ribbon, thanh bên; Writer, Calc, Impress, Draw) giờ hiển thị và nhập theo số dòng như Word: 1,30; nhận "1,3", "1.3" và "130%"; phạm vi 0,06–132. Popup có thêm 2,5, 3,0 và "Tùy chọn giãn dòng". Lưu nội bộ vẫn là %, nên DOCX 312 giữ nguyên. Patch mới đã có trong series, nhánh fix/line-spacing-multiple-1.0.4 @ a6d3aebe đã push. Test đỏ trước khi sửa, xanh sau khi sửa, gla11y và các kiểm ribbon đều sạch.
