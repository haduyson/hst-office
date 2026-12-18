# Pha 2: ribbon theo bản chốt v3 (Claude)

Cập nhật: 19/11/2026 18:25 (Asia/Saigon). Worktree `/home/wt-103-ribbon`, nhánh `feat/ribbon-1.0.3`, tip 8bb4d586 (không
force-push); rc cuối `rc/1.0.3` eff0a946 (525 patch áp fuzz 0) có đủ ribbon tới 1b2ec337 và bản sửa Draw 33bd03a9. Bằng chứng: `/data/hst-agents/ribbon-103-impl/evidence/`.

## Đã làm

| Phần | Nội dung |
|---|---|
| Dữ liệu, bộ sinh .ui | `data/ribbon/ribbon-v3.json` (82 thẻ, 334 nhóm, 1.633 mục); `hst-ribbon-v3-ui.patch` sinh bởi `generate-ribbon-v3-ui.py`: mỗi lệnh một ô lưới, đúng thứ tự/loại v3 |
| Bộ xếp nhóm | `HstRibbonV3Pack.hxx`: port C++ của `packItems/packRun` của mockup, khớp 1.336/1.336 ca (`test_ribbon_v3_pack.py`) |
| Bố cục VCL | `HstRibbonV3Layout.cxx`, `HstRibbonV3MergedBox.cxx` (`fit()` của mockup: lấp nhóm, nới tới 96, nút lớn cùng bề rộng 52–96, thang M→S→C, "»"); dump JSON khi có `HST_RIBBON_DUMP_LAYOUT` |
| Banner | 360–960 × 96, không bao giờ ẩn; chừa 22 px cho nút ˄ thu gọn như `.collapse` của mockup |
| Nhãn đo theo paint | `HstRibbonMenuButtonMetrics.cxx` (mới, proprietary): paint báo số đo chữ, bố cục dùng đúng số đó (ở 125 % Windows chữ 125 % mà hệ số DPI 1); nút L thu khoảng ảnh–chữ; dump báo cả cắt dọc |
| Lỗi #11 | Thân ribbon = max(106, trang cao nhất); nhãn M nối dòng gốc; toolbox giữ dấu cách ở chỗ xuống dòng gốc; danh sách tô của Bảng (Slides) vừa hàng 24 px; mép dưới tên nhóm gập theo dải (Sheets Trang đầu 1280/1366) |
| Lỗi #9 | `hst-ribbon-contextual-keep-tab.patch`: giữ thẻ ngữ cảnh qua loạt ngữ cảnh trung gian của một lệnh |
| Hội tụ bố cục | Bỏ vòng style qua lại giữa Ladder và V3Layout (nhãn M). Bộ đếm lượt fit trong dump; test `check-ribbon-layout-converges.py` (≤ 4 lượt mỗi cửa sổ nghỉ, ≤ 5 % CPU) + 7 unit test |
| Nhãn theo chủ sở hữu | "Ghi chú" (cước chú); "Hộp kiểm" cho `.uno:InsertCheckboxContentControl` (b387e30c); nút cập nhật ở nhóm Trợ giúp đọc **"Cập nhật HST Office"** cả 4 app, kèm tooltip và tên truy cập (c08b9865) |
| Thứ tự nhóm | Nhóm do patch tính năng thêm không có `position` nên hiện đầu thẻ (Draw › PDF; Sheets ngữ cảnh Định dạng ảnh, Định dạng hình dạng, Đối tượng, Đa phương tiện). Bộ sinh đánh số mọi nhóm theo thứ tự thiết kế (1b2ec337); luật dump thứ 14 `order` (8bb4d586). Tìm ra nhờ ảnh cạnh mockup ở 1920 (`evidence/side-by-side-1920/`, 38 thẻ) |
| Pha 4b | Xem `phase-4b-ribbon-attach.md` (AI, bảng Sheets, Tự điền nhanh, công thức, banner, chấm cập nhật) |

Luật thin-hook: logic mới nằm trong file HST (`SPDX-License-Identifier: LicenseRef-HST-Proprietary`); hook trong file
LibreOffice giữ ngắn (`button.cxx` 1 dòng cho số đo nhãn, `toolbox.cxx` 3 dòng, `NotebookbarTabControl.cxx` chừa ˄).

## Kiểm tĩnh và build

- Series áp fuzz 0 lên cây sạch 4 tarball 26.8.3.1 (rc cuối: 525 patch); gla11y 0 lỗi; layout v3 0 lỗi; parity 0 lỗi;
  KeyTip 432 lệnh / 39 thẻ 0 lỗi; phím truy cập 0 lỗi strict; `hst-ribbon-custom-hooks.patch` vẫn fuzz 0.
- Unit: `test_ribbon*` (389 test), KeyTip, tooltip, `test_vi_*`, `test_windows_contextual_keep_tab` (13), hội tụ (7) đạt.
- Windows: MSI 4c5d61e2 (`q261119-090020-26fc`), rc 9f2c (5a0e7ac5 + c08b9865), rc cuối d2ae (eff0a946). macOS: chỉ build RC sau 18:00.
- Linux GitHub: 44441091749 (4c5d61e2) kẹt ở bước coexistence (apt tải LibreOffice của Ubuntu, `Ign:` từ mirror; HST chưa
  chạy) → huỷ; 44478305548 kẹt ở cài Pillow (mạng) → huỷ; 44495878573 (abb8b4c0) đang chạy. CI nay có
  `timeout-minutes` cho mọi bước mạng và apt/curl thử lại (1b705a53, 3118ad45).

## Đo app thật

- **#11 ma trận HST5** (MSI 4c5d61e2; độ phân giải đổi bằng `tests/runtime/windows_display_mode.py`):

| Độ phân giải | 100 % | 125 % | 150 % |
|---|---|---|---|
| 1366×768 | 0 (38 dump) | 0 (38) | Windows không cho 150 % |
| 1600×900 | 0 (38) | 5 = Help Sheets 112 px | 0 (38) |
| 1920×1080 | 0 (38) | 5 = Help Sheets 112 px | 0 (38) |

  Help Sheets 112 px do nhãn dài "Kiểm tra cập nhật HST Office"; sau đổi nhãn (c08b9865), rc 9f2c 1920×1080 125 %: nhóm
  Trợ giúp Sheets/Slides/Draw 5 nút 96 px, Writer nút M không cắt, **0 vi phạm cả 4 app**. HST5 tối đa 1920×1080: 2560×1440
  và 4K không đo được trên Windows; 2560 có trong ma trận Linux (100 %). Cố gắng thêm (rc 9f2c): 1920×1080 175 % Writer 0 vi phạm (10 dump); Sheets/Slides/Draw lỗi harness (chụp màn hình, cổng UNO quá 180 s) khi HST5 đang build MSI; 200 % Windows không cho ở 1920×1080.
  `evidence/hst5-matrix-4c5d61e2/`, `evidence/hst5-rc9f2c/matrix/`.
- Linux cuối có số đo: 40035fca (6 bề rộng + ngữ cảnh 1920); các sửa sau đó (chevron, mép tên nhóm, danh sách tô) đã kiểm
  trên HST5. Ma trận Linux ở SHA cuối: **chờ** run 44495878573.
- **#9 thẻ ngữ cảnh giữ sau lệnh, HST5** (`check-windows-contextual-keep-tab.py`, trạng thái MSAA 0x2, không nhấp chuột):
  Writer ảnh/bảng/hình, Sheets bảng tổng hợp/**bảng thật** (vùng dữ liệu có kiểu bảng)/ảnh/hình/biểu đồ, Slides
  ảnh/bảng/hình: **đạt mọi mục ở 100 %**; ở 125 % (rc 9f2c) Writer, Sheets, Slides **47/47 đạt**, đóng sạch. Draw: rc cuối
  d2ae **13/13** cả khi dispatch từ luồng UNO lẫn luồng chính (trước bản sửa 33bd03a9: treo, xem dưới).
- **rc cuối d2ae, 1920×1080 125 %**: 4 app 38 dump **0 vi phạm 14 luật** (gồm `order`, Help 96 px); thẻ ngữ cảnh
  Sheets/Draw: thứ tự nhóm đúng. `evidence/hst5-rc-d2ae/`.
- Draw treo trên Windows (đã sửa): deadlock AB/BA giữa SolarMutex và mutex ViewShellManager của sd khi
  `XSelectionSupplier::select` chạy từ luồng UNO; WM_NULL không trả lời, 4 minidump (`evidence/hst5-rc9f2c/ctx-100-draw*/`)
  → a11ycrash-103 giải, sửa 33bd03a9 (DrawController::select chạy trên luồng chính). Lỗi sản phẩm với mọi client UNO.
- Hội tụ: trước khi bỏ vòng style (probe 40035fca + bộ đếm): 0 lượt fit trong 42/42 cửa sổ nghỉ (vết cắt cũ chỉ là
  tạm thời, không phải vòng lặp vô tận như commit 919dcb54 ghi); CPU nghỉ cao nhất 10,5 % ở cửa sổ đầu sau khởi động.
  perf: phần đó là khởi động (kiểm chữ ký manifest banner bằng ed25519 Python thuần trong `banner_verify.py`), không phải
  ribbon (0 lượt fit); chạy lại 0,2 %. CPU nghỉ 30 s HST5 (rc 9f2c, ribbon hiện, sau 45 s khởi động): Writer 0,6 %/0,5 %, Sheets 1,0 %/0,7 % ở 100 %/125 %.

## Concerns

- **Ô "Kiểu tô" ở thẻ ngữ cảnh** (Draw/Sheets ảnh, hình, bảng; HST5 1920): ở 100 % chữ và khung ô **nguyên vẹn**
  (ô danh sách xin 23 px, hàng 24 px). Checker đã nới: ô chỉ xin cao hơn hàng ≤ 4 px logic thì không tính cắt nhãn
  (fee808c1, có test đỏ/xanh). Ở 125 % chữ vẫn đủ nhưng **mất 4 px đáy khung** của ô danh sách và ô spin bên dưới.
  - Bản sửa 75388afa (vẽ khung VCL thay khung gốc) **không hết cắt**: đo lại cho thấy cửa sổ ô cao 24 px nhưng chỉ hiện
    khoảng 20 px, tức là khung chứa cắt (toolbox đặt cửa sổ item ở dưới mép trên của nó), không phải theme gốc. Đã có
    trong rc (e03e0ba4) và cả MSI 2846.
  - 98d6b741 bỏ phần vẽ VCL. Dump giờ báo `box_clip`: chiều cao ô, phần hiện, cửa sổ cắt. Luật v3 đánh trượt khi ô hiện
    thiếu (test đỏ/xanh).
  - **Đã sửa, xanh** (nhánh `fix/ribbon-125-on-rc` từ rc b1b94421, tip 4dce1afb; bản sao trên `feat/ribbon-1.0.3`).
    `hst-ribbon-item-window-fits-toolbox.patch` làm hai việc:
    - Kẹp cửa sổ item vào chiều cao toolbox; cửa sổ đã nằm trong thì giữ nguyên.
    - Toolbox ribbon bị đổi chiều cao làm cắt một cửa sổ item thì format lại. `ToolBox::Resize` không tự format
      lại, nên Graf giữ 26–27 px trong toolbox 24 px.
  - **Kiểm** (`native_cut` thành thông tin; ô chỉ xin cao hơn mà khung gốc vừa hàng cũng không tính cắt):
    - Đỏ d601: Graf hiện 22/26–27 px, FillStyle bảng 21/24.
    - Xanh q261120-195239-3ea1, HST5 tiếng Việt: 0 vi phạm ở 100 % và 125 % (Sheets, Draw). Ở 125 % mọi ô font,
      FillStyle, Graf, Thiết kế bảng đủ 4 cạnh khung và nút thả xuống; "Ỗng Ửng Ặc Ẫy" đọc rõ.
    - 100 % so rc a902: bố cục nhóm giống hệt. Chỉ khác ở khung gốc của các ô (bỏ 75388afa theo S0) và ô "Mặc
      định" của Graf nay nguyên (rc cắt 1 px).
    - Bằng chứng: `evidence/ribbon-125-fit-3ea1/`.
- **Harness Windows** (chỉ script scratch của tôi, đã sửa; check trong repo chạy soffice cùng image nên không dính): python của một image làm lộ URE_BOOTSTRAP/UNO_PATH/
  PYTHONHOME/PYTHONPATH/PATH sang soffice của image khác, sinh tiến trình lai và crash lúc khởi động đầu. Không phải lỗi
  build: chạy với môi trường sạch thì 002e/ce92/f02c/fb9d/cff7 đều mở trong 3–8 s trên HST1 và HST5.
- Bố cục Đoạn văn (Writer): mockup có chữ trong ô spin, VCL không; Kiểu ở trạng thái S/M giữ danh sách 3 hàng.
- Hộp thoại Cước chú và trợ giúp web vẫn ghi "cước chú" (đổi tên chỉ áp ribbon, lệnh, tooltip, tìm kiếm).
- Snapshot phím truy cập chỉ dựng lại được trên cây đã vá đủ (cây tạm cho 147 vấn đề cũ, không ghi đè).
- Tooltip cập nhật lấy tên từ bảng tiêu đề ribbon; tiêu đề lệnh trong `Addons.xcu` (của worker updater) vẫn
  "Kiểm tra cập nhật HST Office" cho menu.

Status: DONE_WITH_CONCERNS
Summary: v3 trên app thật 4 app; HST5 ma trận 1366–1920 × 100/125/150 % và rc cuối 0 vi phạm 14 luật; #9 đạt cả 4 app (Draw sau bản sửa 33bd03a9); thứ tự nhóm đúng; CPU nghỉ ≤ 1 %.
Concerns/Blockers: ribbon 125 % đã xanh trên 3ea1, chờ S0 quyết vào rc thứ hai; ma trận Linux ở SHA cuối chờ run GitHub 44495878573; macOS chỉ ở RC; 2560/4K và 175–200 % chỉ một phần.
