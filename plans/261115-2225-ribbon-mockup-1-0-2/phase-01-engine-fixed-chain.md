# Phase 1: bộ máy chọn bậc theo chuỗi thuần như hình mẫu

Người làm: Engine (cùng Lead P0). Ước lượng: 6 giờ (code + unit 3 h, mô phỏng 1 h, 1 dựng `--modules vcl`, kiểm 1 h). Phụ thuộc: P0 (số đo).

## Bối cảnh (đã kiểm)

- Hình mẫu chọn bậc bằng `solve()` (spec dòng 568–574): mọi nhóm bắt đầu ở bậc đầu thang, áp lần lượt các bước của thẻ, bỏ bước không đi xuống
  hoặc không tiết kiệm bề rộng, dừng khi vừa. Không mở lại, không ưu tiên theo mức dùng.
- `hst::ribbon::select()` (`F/vcl/inc/HstRibbonScaling.hxx:104-150`) làm đúng như vậy.
- `PriorityMergedHBox::HstApplyLadder` (`F/vcl/source/control/PriorityMergedHBox.cxx:379-656`) làm thêm ba việc trái hình mẫu:
  1. `fitByPriority` thay kết quả khi hàng vừa (dòng 524-537);
  2. cộng 3 × 106 px vào bậc L và 106 px vào bậc M của nhóm `hexpand` (dòng 476-484);
  3. sau khi gập vào », các nhóm còn hiện lại chạy `fitByPriority` (dòng 615-636).
  Ngoài ra `HstMinWidth`/`HstBlockShouldBeBare` (dòng 658-700) cũng gọi `fitByPriority` (dòng 693).
- Trễ 12 px (dòng 540-552) là quyết định G08, giữ nguyên.

## Yêu cầu

1. Thẻ có thang riêng (`bOwnLadder`): trạng thái = `select(aGroups, aSteps, nWidth, nChevron)`. Không gọi `fitByPriority`, không đổi thứ tự khi refill:
   phần refill (dòng 615-636) chỉ giữ `select()` trên các nhóm còn hiện. Gập vào » chỉ khi chuỗi đi hết mà vẫn không vừa (giữ khối dòng 557-612).
2. Thư viện (`hexpand`) không còn cộng ô dự trữ. Bề rộng mỗi bậc là bề rộng thật do P3 trả về (hợp đồng: L = 6 ô, M = 4, S = 3; mỗi ô 96 px,
   cột cuộn 16 px, viền 2 px). Nhóm thư viện không giãn lấp chỗ trống (bỏ ảnh hưởng `hexpand` trong bố trí của box).
3. Thẻ không có thang riêng: giữ hành vi hiện có (`defaultLadder`), không đụng.
4. Cờ an toàn `HSTRibbon/FixedChain` (mặc định `true`) trong `officecfg/registry/schema/org/openoffice/Office/HSTRibbon.xcs`; `false` = hành vi batch5.
   **Lưu ý tệp:** `HSTRibbon.xcs` cũng bị P5/P4 đọc; chỉ P1 được thêm khóa mới trong kế hoạch này.
5. Dữ liệu thang (`data/ribbon/adaptive-ladders.json`, một chủ sở hữu duy nhất là P1):
   - Writer `pmhbInsert`: bỏ bước `["gdInsertText","M"]` để đúng thang `L,S,C` của hình mẫu.
   - Writer `pmhbHome`: giữ nguyên (đã khớp 13/13).
   - Các thẻ khác (D1): **luật chuỗi** – (a) thư viện xuống M rồi S trước; (b) nhóm không định dạng xuống M từ phải sang trái; (c) xuống S từ phải
     sang trái, nhóm định dạng (Phông chữ, Đoạn văn, Căn chỉnh, Số) sau cùng trong lượt S; (d) thu C từ phải sang trái, thư viện trước, nhóm đầu thẻ rồi
     tới nhóm định dạng cuối cùng (Phông chữ là bước cuối như Writer Trang đầu). Sinh bằng một hàm trong `generate-ribbon-adaptive-ladders.py`, để
     yêu cầu thay đổi từ P7 chỉ là sửa dữ liệu.
   - Sinh lại `hst-ribbon-adaptive-ladders.patch` tại chỗ (patch sinh, đã có tiền lệ ở báo cáo g10-menus).
6. Mô phỏng ngoại tuyến: script trong `tests/unit/` đọc số đo P0 (và số đo sau P2/P3/P7 ở P9), chạy `select()` y hệt C++ (qua driver đã có,
   `tests/unit/ribbon_scaling_driver.py`), in vectơ bậc 4 ứng dụng × mọi thẻ × {1280, 1366, 1485, 1920} và lệnh trơ so với train 028
   (`/data/hst-agents/radapt/labels028/results.json`). Đây là cổng trước khi gộp P1.

## Tệp sở hữu

`vcl/source/control/PriorityMergedHBox.cxx`, `vcl/inc/PriorityMergedHBox.hxx`, `vcl/inc/HstRibbonRegrow.hxx`, `vcl/inc/HstRibbonScaling.hxx`
(qua patch mới `hst-ribbon-mockup-chain.patch`); `data/ribbon/adaptive-ladders.json`, `scripts/patches/generate-ribbon-adaptive-ladders.py`,
`patches/libreoffice/hst-ribbon-adaptive-ladders.patch` (sinh lại), `officecfg/.../HSTRibbon.xcs` (chỉ khóa `FixedChain`);
`tests/unit/test_ribbon_regrow.py`, `test_ribbon_grow_order.py`, `test_ribbon_adaptive_scaling.py`, mới `test_ribbon_fixed_chain.py`,
`test_ribbon_chain_monotonic.py` (lấy từ `test_ribbon_regrow_monotonic.py` của `feat/ribbon-regrow-chain`, đổi chuỗi sang chuỗi tác giả).

## Bước

1. Viết unit test trước: hàm thuần (trích từ `HstApplyLadder` vào `HstRibbonScaling.hxx`) nhận bề rộng từng bậc và chuỗi, trả vectơ bậc; kiểm với
   `group_widths` của `reference/mockup-expected.json` phải ra đúng bảng 4.2 của plan ở 1100–1920 (bảng `states`).
2. Sửa `HstApplyLadder`, `HstMinWidth`, `HstBlockShouldBeBare` theo yêu cầu 1–2.
3. Sửa dữ liệu thang, sinh lại patch, chạy `test_ribbon_adaptive_scaling.py`.
4. Mô phỏng với số đo P0; ghi `reports/p1-sim-baseline.md` (vectơ, lệnh trơ, chỗ dùng). Lệnh trơ mới so với 028 chủ yếu do nhóm quá rộng
   ⇒ chuyển cho P2/P3/P7 xử lý, không chỉnh chuỗi để che.
5. fresh-apply, dựng `--modules vcl`, phủ lên gói batch5, chạy `check-ribbon-mockup.py --states-only` (P8) ở Writer Trang đầu/Chèn.

## Kiểm

Unit: vectơ hình mẫu 14/14 (2 thẻ × 7 bề rộng); đơn điệu 58 thẻ × 1100–1920/10 px; chuỗi tối thiểu. Runtime: Writer Trang đầu 1920 không còn "Kiểu ▾"
dù chưa có P3 (thư viện đứng ở bậc M theo bề rộng thật).

## Rủi ro

- Gộp P1 một mình làm mất nhãn (lặp lại regrow-chain) — **không train P1 riêng**; chỉ đi train cùng P2/P3/P7 ở P9.
- Sheets Trang đầu có thứ tự lớn lên riêng (`growths`, dòng 418-428) mà `select()` không dùng: thay bằng thứ tự bước trong chuỗi (Bảng tạm xuống S sau
  Kiểu/Ô/Chỉnh sửa) để giữ ý định quyết định 13/11 (Phông chữ thu C cuối).

## Rollback

Đặt `HSTRibbon/FixedChain=false` (không cần dựng) hoặc gỡ dòng `hst-ribbon-mockup-chain` khỏi `series`; khôi phục `adaptive-ladders.json` bằng git.
