# Đơn vị đo mặc định: xentimét ở cả 4 ứng dụng (symbol-103, yêu cầu chủ sở hữu 14:35)

Nhánh `fix/measure-unit-cm-1.0.3` (từ `origin/feat/lo-26.8.3.1` e35b1353). Bằng chứng: `reports/evidence/measure-unit/`.

## Nguyên nhân

- Calc, Impress, Draw: `Layout/Other/MeasureUnit/Metric` = 2 (cm), `.../NonMetric` = 8 (inch). Ứng dụng chọn
  Metric hay NonMetric theo hệ đo của locale, nên en-US ra inch.
- Writer và Writer/Web: `Layout/Other/MeasureUnit` không có giá trị mặc định. `SwMasterUsrPref` lấy cm hoặc inch
  theo hệ đo của locale; thước kẻ theo đơn vị này khi `HorizontalRulerUnit`/`VerticalRulerUnit` chưa đặt.
- Không bản vá HST nào trên `feat/lo-26.8.3.1` đổi các khoá này; không có tệp `.xcu` dữ liệu nào ghi đè.

## Sửa

`hst-measure-unit-cm.patch` (cuối series), chỉ là cấu hình, không có mã: NonMetric = 2 cho Calc, Impress, Draw;
MeasureUnit = 2 cho Writer và WriterWeb (Metric vốn đã là 2). Mã nguồn không đổi: 0 dòng hook, 0 dòng mã HST.

Lựa chọn của người dùng vẫn thắng: đơn vị người dùng chọn trong Công cụ › Tuỳ chọn được ghi vào
`registrymodifications.xcu` của hồ sơ, là tầng nằm trên các giá trị mặc định này. Đã kiểm thử ở cả hai locale (xem dưới).

Ngoài phạm vi: tab mặc định của Writer vẫn là 1,25 cm ở mọi locale (`Other/TabStop` = 1250, giữ như cũ).

## Kiểm thử

- Unit `tests/unit/test_measure_unit_cm.py`: xác định khoá mà từng ứng dụng đọc dưới en_US (NonMetric/MeasureUnit) và
  vi_VN (Metric/MeasureUnit), từ phía mới của bản vá, rồi yêu cầu giá trị 2 cho cả 4 ứng dụng và Writer/Web.
  Kiểm thêm rằng bản vá chỉ đổi `<value>`. Đỏ trên e35b1353 (không có bản vá), xanh 4/4 trên nhánh.
- Runtime `tests/runtime/check-measure-unit-cm.py` (headless, hồ sơ mới; locale đặt bằng LANG và
  `ooSetupSystemLocale`; trường hợp "người dùng chọn inch" ghi giá trị 8 vào `registrymodifications.xcu`):
  - deb train 1.0.3-010 (q261119-124630-406c, gốc trước khi sửa): en-US mặc định FAIL (Writer không có giá trị, nên rơi
    về inch theo locale; Calc/Impress/Draw 8); vi-VN mặc định FAIL (Writer không có giá trị); người dùng chọn inch: PASS cả hai.
  - cùng deb, `main.xcd` mang đúng các giá trị của bản vá (mô phỏng, trong lúc chờ build): cả 4 trường hợp PASS. Hai
    trường hợp người dùng chọn inch giữ 8 ở cả en-US và vi-VN: lựa chọn của người dùng thắng.
- GUI Xvfb, LANG=en_US.UTF-8, hồ sơ mới, Writer: TRƯỚC: thước đánh số 1–7 (inch), Định dạng › Trang ghi lề 1.00″
  (`linux-en-us-writer-before.png`). SAU (cùng deb + `main.xcd` mô phỏng): thước đánh số theo cm, lề hiện 2.54 cm
  (`linux-en-us-writer-after.png`). Ghi chú ngoài phạm vi: với en-US, khổ giấy và lề vẫn theo locale (Letter, 1″ = 2,54 cm).
- Bản build rc/1.0.3 cho Linux chưa xong lúc kiểm (q261119-134908-bf23 đang chạy), nên "đỏ" dùng deb mới nhất có sẵn
  (train 010).

## Nhãn tiếng Việt

Danh mục vi của 26.8.3.1 chỉ có một cách viết cho nhãn đơn vị xentimét: "Xenti-mét". Có ở svx `RID_SVXSTR_FIELDUNIT_TABLE`,
svx `rulermenu|cm`, sc `SCSTR_UNIT`, sw `STR_ARR_METRIC`, cùng 2 chỗ trong trợ giúp; văn xuôi trong trợ giúp viết
"xen-ti-mét". `l10n/vi-overrides.jsonl` và các bản vá HST không ghi đè chỗ nào. Bản 1.0.3 đã build (sw.mo, svx.mo, sc.mo)
cũng chỉ có "Xenti-mét". Các nhãn nhất quán với nhau nên theo yêu cầu KHÔNG thêm dòng override.
Cần chủ sở hữu quyết: "Xentimét" là cách viết đúng chính tả (chủ sở hữu viết "Xentimet"). Muốn đổi thì thêm 4 dòng
override (svx 2, sc 1, sw 1), kèm lý do "chính tả chuẩn, không gạch nối".

## Build

- q261119-143608-75a5 (`--modules officecfg,postprocess`): FAILED ở `fcfg_langpack_vi.xcd`, vì danh sách filter chưa được build
  trong lượt build từng module; không liên quan đến bản vá. Đã chứng minh: cả 5 tệp `.xcs` đều qua xmllint; bản vá chỉ
  đổi hoặc thêm `<value>` trong các prop có sẵn (không có `.xcu`, không có `oor:path`); cùng commit đó build lại sạch.
- **q261119-145755-f721** (`officecfg,filter,postprocess`, 440ee22b): XANH, xong 15:12. `main.xcd` của overlay mang mặc định cm.
  Deb train 010 + overlay này: `check-measure-unit-cm.py` PASS cả 4 trường hợp; GUI en_US: thước theo cm, lề 2.54 cm
  (`linux-en-us-writer-after-build.png`).
- **q261119-151312-01cf** (`officecfg,filter,postprocess,sc`, 440ee22b): XANH 8/8 (sc_cond_format, sc_copypaste,
  sc_filters_test, sc_subsequent_export_test 1–5), xong 16:07.
- Train: đang trong train/1.0.3-012 (lúc 16:07 chưa có kết quả).

Status: DONE_WITH_CONCERNS
Summary: Cả 4 ứng dụng và Writer/Web mặc định dùng xentimét ở mọi locale nhờ một bản vá chỉ có cấu hình. Đơn vị người dùng tự chọn vẫn thắng. Đỏ trên deb train 010; xanh trên overlay f721 (runtime + GUI en_US) và 01cf (8 test sc). Nhãn "Xenti-mét" nhất quán nên không thêm override.
Concerns/Blockers: "Đỏ" đo trên deb train 010 vì deb rc/1.0.3 chưa xong lúc kiểm. Kết quả train 012 (gói đầy đủ) chưa có lúc bàn giao. Đổi sang "Xentimét" chờ chủ sở hữu quyết (4 dòng override).
