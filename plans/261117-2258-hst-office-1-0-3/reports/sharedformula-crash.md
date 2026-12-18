# sharedformula-crash: CppunitTest_sc_ucalc_sharedformula SEGV trên rc/1.0.3

Người thực hiện: sfcrash-103 · 19/11/2026 (Asia/Saigon) · nhánh `fix/sharedformula-crash-1.0.3` @ 3b5c7196 (từ rc 727b5872)

## Nguyên nhân gốc

- Crash KHÔNG nằm ở phần chèn/xoá hàng (bcaslot, dừng sớm EndListeningArea) của `hst-calc-shift-rows-end-listening.patch`.
  Nó xảy ra trong `ScDocument::CalcAll()`, khi tính nhóm 20 000 VLOOKUP bằng nhiều luồng (`InterpretFormulaGroupThreading`), tức là
  trước mọi thao tác dời hàng. Bằng chứng: luồng 1 của gdb đứng ở `testSharedFormulaWholeColumnShiftEndListening → CalcAll`, và
  dòng `std::cerr` đo thời gian của test không bao giờ được in.
- Đây là một race có sẵn trong LibreOffice gốc, không phải do patch HST nào:
  - Luồng worker đọc định dạng số của ô (khoá VLOOKUP, `GetCellValueOrZero` → `ScTable::GetNumberFormat` → `ScAttrArray::GetPattern`).
  - Cột chưa có ô định dạng nào sẽ trả về `rDocument.getCellAttributeHelper().getDefaultCellAttribute()`.
  - Cả hai đối tượng này được tạo lười, KHÔNG có khoá:
    - `documen2.cxx:123`: `mpCellAttributeHelper.reset(new CellAttributeHelper)`;
    - `patattr.cxx:157`: `new ScPatternAttr`.
  - Tài liệu của test được tạo bằng `DoInitUnitTest` (không qua `InitNew`), và mọi ô được ghi bằng `SetValue` / `ScDocumentImport`,
    nên không có gì chạm tới định dạng ô trước `CalcAll`.
  - Kết quả: 4 luồng cùng tạo helper một lúc, và một luồng giải phóng helper mà các luồng khác đang dùng.
- Điều này khớp với mọi vị trí crash đã thấy:
  - `SfxItemPool::GetUserOrPoolDefaultItem ← ScPatternAttr::GetNumberFormat` (job 6235);
  - crash ngay trong `ScDocument::getCellAttributeHelper`, và heap hỏng gây crash ở `~ScQueryEntry ← lcl_LookupQuery` (job 45e2).
- Cũng khớp với hai quan sát còn lại:
  - bỏ nhóm patch sheets vẫn crash;
  - nhánh unrepro chạy qua một lần chỉ nhờ may mắn về thời điểm.
- Test này là test đầu tiên của bộ có nhóm VLOOKUP đủ lớn để chạy đa luồng, nên nó chỉ làm lộ race chứ không gây ra race.

## Sửa (thin hook)

- Patch mới `hst-calc-threaded-calc-default-cell-format.patch`, đặt trong series ngay sau `hst-calc-shift-rows-end-listening.patch`.
  Áp dụng với fuzz 0 trên formulacell.cxx đã vá.
- Nội dung trong `sc/source/core/data/formulacell.cxx`: thêm 1 dòng include `<patattr.hxx>`, cộng 3 dòng (2 dòng chú thích và 1 lời gọi) đặt
  cạnh phần chuẩn bị formatter non-threaded có sẵn. Luồng chính gọi
  `rDocument.getCellAttributeHelper().getDefaultCellAttribute()` trước khi đẩy task cho các luồng.
- Hook so với phần HST-owned: 4 dòng trong file LO, 0 dòng trong file mới. Đây chỉ là một lời gọi API LO, không cần file HST riêng.
- Test được giữ nguyên, không bị nới lỏng.

## Kiểm thử và build

| Job | Nội dung | Kết quả |
|---|---|---|
| q261119-134908-bf23 | rc 0e21cf50, build đầy đủ | ĐỎ: SEGV |
| q261119-153858-6235 | rc 727b5872, --modules sc, gdb | ĐỎ: SEGV (backtrace ở trên) |
| q261119-162012-45e2 | rc bỏ nhóm sheets, gdb | ĐỎ: SEGV (vị trí crash khác) |
| q261119-165529-ed19 | rc 727b5872, có Library_merged (đỏ nhất quán) | ĐỎ: SEGV ở ScPatternAttr::GetNumberFormat trong luồng worker |
| q261119-165532-0433 | rc, tắt đa luồng (SC_NO_THREADED_CALCULATION) | PASS (chứng minh cần đường tính đa luồng) |
| q261119-170019-50e5 | XANH: fix 3b5c7196 | PASS cả 4 bộ: ucalc_sharedformula 128 s, ucalc_formula 137 s, filters_test 123 s, subsequent_export_test 214 s |

Lỗi hạ tầng đã gặp:
- Các job --modules sc/svl không relink `libmergedlo`: job 80d7 lỗi link, thiếu `IsHstExcel1900Dates`. Vì vậy kết quả của các job
  --modules sc có thể bị lệch ABI (6235, 45e2).
- Officecfg cũ trong một slot làm hỏng các job a93f, ba32, 4160. S0 đã sửa lỗi này ở infra b047ca62.
- Các job đối chứng cuối cùng dùng `--modules officecfg,Library_merged,sc`.

## Đường người dùng

Kiểm trên deb rc 0e21cf50 (q261119-134859-5888), chạy headless qua UNO với OnMainThread=True:
- .xlsx 2 sheet × 20 000 hàng dạng shared formula: VLOOKUP(…;Cat!$A:$B;2;0) và SUMIF cả cột. Đã chèn/xoá cả hàng trên 2 sheet,
  undo/redo, tính lại cứng, sửa danh mục: KHÔNG crash.
- Tài liệu mới dựng giống test, tính lại cứng 5 lần: KHÔNG crash.
- Lý do: tài liệu thật tạo helper ngay khi `InitNew` hoặc khi mở file. Rủi ro cho người dùng là thấp, nhưng có thật với tài liệu chỉ
  dựng qua API hoặc import (ví dụ dịch vụ FunctionAccess).

Nhánh chẩn đoán đã push (có thể xoá): `diag/sharedformula-crash-nobreak-1.0.3`, `diag/sfcrash-no-sheets-1.0.3`,
`diag/sfcrash-no-largefile-1.0.3`, `diag/sfcrash-no-threads-1.0.3`.

Status: DONE_WITH_CONCERNS
Summary: Crash là race có sẵn trong LO gốc: helper và định dạng ô mặc định được tạo lười trong luồng tính đa luồng. Không phải do patch
HST hay phần bcaslot. Đã sửa bằng hook 4 dòng (hst-calc-threaded-calc-default-cell-format.patch). Đỏ ed19 / xanh 50e5, tip 3b5c7196.
Concerns/Blockers:
- Xanh đến 17:27, trễ mốc 17:15.
- Chỉ chạy 1 lần xanh. Race phụ thuộc thời điểm; đỏ đã lặp lại 4/4 lần trên rc.
- Các job --modules không relink libmergedlo (lệch ABI âm thầm) — cần sửa hạ tầng.
- Chưa tái hiện được từ UI người dùng.
