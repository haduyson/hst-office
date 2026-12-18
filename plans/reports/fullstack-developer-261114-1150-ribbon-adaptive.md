# Ribbon thích ứng (1.0.2) và các bản sửa liên quan: báo cáo tiến độ, cập nhật 15/11/2026 12:40

Tác tử: fullstack-developer (banner và ribbon). Đây là bản ghi trạng thái, không phải tài liệu sản phẩm.

## feat/ribbon-adaptive

- ce6fac11 đã gộp vào rc/1.0.2-batch5 (ba7ead07) sau train 020. Ở train 020 trên Windows, Alt, 2 chạy Hoàn tác, Alt, 1 mở Lưu thành, Alt, H, V mở menu Dán.
- Đầu nhánh hiện tại: 64d3e334, gồm batch5 cộng hst-ribbon-qat-keytips-close.patch. KeyTip của thanh truy cập nhanh đóng chế độ KeyTips trước khi chạy lệnh; trước đây Alt, 2 rồi Alt, 3 gõ "3" vào văn bản. Train 021 (bản cũ e5a7ff70) đạt Windows 14/14 và Linux Alt, 2 → Alt, 3. Đang chờ train kế; cổng gộp là home-fit 88/88 cộng kết quả KeyTip.
- G10 (1) "giữ nhãn khi còn chỗ" với quyết định (i): đơn điệu tuyệt đối, chỉ thu nút khi đã hết nhãn, thu theo thứ tự ít dùng. Đã thử trên train 021 và ĐÃ GỠ ở 64d3e334:
  - Writer Trang đầu 1366 px chỉ còn Phông chữ;
  - 1485 px không nhóm nào có nhãn;
  - check-ribbon-labels 25/67 lỗi.
  Đề xuất thay thế: một chuỗi bước cố định cho từng thẻ, tính từ bề rộng đo được, chọn theo tỷ lệ "chỗ tiết kiệm / mức mất mát". Đang chờ chủ dự án quyết.
- G10 (2) (menu ▾): tác tử khác làm trên feat/ribbon-g10-menus. Tệp bàn giao: plans/reports/ribbon-g10-menus-handoff.md.
- G10 (3) Phóng to/thu nhỏ: các nhóm đã khai báo nút có nhãn; chúng mất nhãn chỉ do trạng thái S của thang, nên phụ thuộc vào cách làm (1).
- Bài ghi chuyển thẻ trên Windows dùng MSAA: không có khung trung gian ở 100% và 150% (8/8 mỗi mức).

Việc còn lại:
- Xác nhận train kế (home-fit 88/88).
- Thiết kế lại G10 (1), sau đó làm (3).
- check-ribbon-labels phải nhận ra nút ▾ chỉ còn biểu tượng (rộng hơn 40 px).
- Pha 7: ảnh đối chiếu giữa các ứng dụng.
- Danh sách 1.0.3: thân ribbon cố định 106 px.

## Kế hoạch 1.0.3: bố cục ribbon đơn điệu (feat/ribbon-regrow-chain, tạm gác)

Quyết định của chủ dự án (15/11/2026): bản 1.0.2 giữ thuật toán thu gọn của train 019/028; feat/ribbon-regrow-chain chuyển sang 1.0.3. Nhánh đã được gỡ khỏi train và không gộp. Đầu nhánh b633233f, worktree /home/wt-ribbon-regrow-chain.

Những gì đã có trên nhánh:
- hst-ribbon-regrow-chain.patch: mỗi thẻ có một chuỗi bước cố định, dựng từ bề rộng và mức sử dụng của các nhóm.
  - Mỗi bước đưa một nhóm xuống trạng thái hẹp hơn, được phép nhảy thẳng L→C.
  - Bước được chọn là bước có tỷ lệ "chỗ tiết kiệm / chi phí" cao nhất. Chi phí: L→M 0,2; mất nhãn 1; thành nút 3 cho mỗi 100 px bị ẩn; nhân trọng số sử dụng 1..4.
  - Ở mỗi độ rộng, bố cục là tiền tố ngắn nhất của chuỗi vừa hàng, nên đơn điệu theo cách dựng.
- test_ribbon_regrow_monotonic.py: quét 58 thẻ, 900–1920 px, bước 10 px. Với thuật toán cũ, bài này báo ít nhất 42 vi phạm.

Phát hiện:
- Chính thuật toán 019 KHÔNG đơn điệu. Ví dụ ở Writer Trang đầu, Bảng tạm có nhãn ở 1366 px nhưng không có nhãn ở 1485 px. Mô phỏng 60 046 bố cục ngẫu nhiên cho 9 656 lần lật qua lại. Vì vậy cổng "đơn điệu tuyệt đối VÀ không ít nhãn hơn 019 ở 1366/1485/1920" không thể đạt trọn ở các thẻ mà 019 tự lật.
- "Bao đơn điệu của 019" (trạng thái hẹp nhất của 019 trên mọi độ rộng ≥ w) kém hơn chuỗi. Trên cùng mô phỏng: bao mất 29 832 nhãn so với 019 và không thêm nhãn nào; chuỗi mất 11 204 nhưng thêm 31 113.
- Thử nghiệm "giữ nhãn trước, chỉ thu khi hết nhãn" (train 021) làm Writer Trang đầu ở 1366 px chỉ còn Phông chữ, nên đã gỡ.

Kết quả train 031 (chuỗi; train này còn chứa g10-menus và tooltips). Số lệnh trơ ngoài các nhóm định dạng, cộng mọi thẻ; "trước" = train 028:

| Ứng dụng | px | trước | sau | mới trơ | hết trơ |
|---|---|---|---|---|---|
| Writer | 1920 | 35 | 23 | 11 | 23 |
| Writer | 1485 | 56 | 44 | 20 | 32 |
| Sheets | 1920 | 13 | 6 | 3 | 10 |
| Sheets | 1485 | 65 | 49 | 15 | 31 |
| Slides | 1920 | 10 | 10 | 0 | 0 |
| Slides | 1485 | 30 | 23 | 2 | 9 |
| Draw | 1920 | 10 | 4 | 0 | 6 |
| Draw | 1485 | 25 | 22 | 5 | 8 |

Tổng số lệnh trơ giảm từ 244 xuống 181, nhưng có 56 lệnh mới trơ (khoảng 18 trong số đó là công tắc "Hiện", sẽ vào allow-list). Các lỗi nặng:
- Writer Trang đầu 1920: Bảng tạm, Chỉnh sửa, Tiện ích Việt mất nhãn.
- Sheets Trang đầu 1920: Cắt, Sao chép, Dán đặc biệt mất nhãn.
- Writer Xem lại: Soát lỗi mất nhãn.
- Ảnh 1366: Writer và Sheets Trang đầu mất nhãn Bảng tạm (Writer mất cả Chỉnh sửa) dù còn chỗ trống.
Các cổng còn lại đều đạt: home-fit 90/90, tabs 41/41, chevron 7/7, equal-height 9/9.
Dữ liệu: /data/hst-agents/radapt/labels028/results.json, /data/hst-agents/radapt/layout031/; ảnh trước/sau ở /data/hst-agents/radapt/before028 và /data/hst-agents/radapt/after031; script so sánh: /data/hst-agents/radapt/mine/labels-compare.py.

Kế hoạch (b'), chỉnh trọng số bằng số đo thật (khoảng 1 ngày công cộng 2 train):
1. Bản vá ghi số đo, đã viết sẵn, lưu ở /data/hst-agents/radapt/mine/hst-ribbon-dump-widths.diff: khi đặt biến môi trường HST_RIBBON_DUMP_WIDTHS, PriorityMergedHBox ghi ra stderr, mỗi lần bố trí một dòng "HST_RIBBON_WIDTHS box=… width=… gdX=L,M,S,C … priority=…". Không ảnh hưởng gì khi không đặt biến.
2. Một train, rồi đo bề rộng thật của 58 thẻ ở 100% (và 150%).
3. Chạy lại chuỗi ngoại tuyến với số đo thật để chọn trọng số. Hướng thử: chi phí bỏ nhãn tỷ lệ với số lệnh mất nhãn; chi phí thu nhỏ hơn cho nhóm lớn ít dùng. Mục tiêu: ở 1920/1485, trên mọi thẻ, tập lệnh trơ ⊆ tập trơ của 019; liệt kê riêng các thẻ mà 019 tự lật.
4. Một train xác nhận, kèm bảng trước/sau theo từng ứng dụng ở 1366/1485/1920.

## fix/pdf-toolbar-balance (head c6b69959)

Accepted by the coordinator and handed to the integrator. The two toolbar rows end 0 px apart on Linux (light and dark, 1366 and 1920) and on HST5 Windows, with the banner at 260×75. Shots are in `plans/reports/pdf-toolbar-balance-shots/`.

Later commit (owner request): the button label is now "Sửa tệp PDF", with tooltip and accessible description "Sửa trong HST Draw". The help page and the website guide were updated too. Linux build q261114-170949-8166 is queued, and the balance re-check and the label/tooltip screenshot are waiting for it.

Known issue, deferred by the coordinator: on Windows, switching to dark mid-session keeps HST PDF's content light.

## fix/banner-detach-no-unlock (head acaa625c, from batch5 5bf0f980)

Cause of the nd30 close SIGSEGV: Core::Detach joined the banner workers under a SolarMutexReleaser while a border window was being disposed.

Fix: Detach no longer waits. The workers are joined later by a main-loop event, and at exit by DeInitVCL. Fresh apply exits 0 and the unit test passes.

Next steps:
1. Build q261114-172257-a3f7 (queued).
2. 20 nd30 runs on that build, with the clipboard-fix gtk3 plugin laid over the install.
3. `train add` once those runs are clean.
4. The combined 20-run test, run by a34bd69756fe9ee8f.

## Unresolved

- Quick rows: the owner list with exact Vietnamese labels is still to be read from the running build. `/data/hst-agents/radapt/quick-rows-list.txt` holds approximate labels for now.
- G18: the inch unit on HST5. It needs a check on the test PC before choosing between a data default and a locale rule.
