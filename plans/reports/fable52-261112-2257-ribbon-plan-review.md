# Thẩm định kế hoạch sửa ribbon/menu HST Office

Kế hoạch của GPT 6 Astra chẩn đoán đúng phần lớn, nhưng đánh giá nhẹ nguyên nhân chính và đặt sai thứ tự ưu tiên. Tôi chỉ đọc mã nguồn và ảnh chụp, không chạy ứng dụng. Tệp đo khoảng trống `debugger-261112-2134-ribbon-group-gaps.md` không tồn tại, và cả 24 ảnh chụp đều là tab "Trang đầu". Vì vậy kết luận về tab "Chèn" là suy luận từ mã nguồn, cần xác nhận lại trên bản chạy thật.

## Kết luận: nguyên nhân chính

1. **Cơ chế co giãn biến nút lớn thành biểu tượng nhỏ lẻ loi.** Khi thiếu chỗ, nhóm bị đổi sang biểu tượng 16 px không chữ, nhưng khung nhóm, chiều cao và tên nhóm vẫn giữ nguyên. Nhóm chỉ có một nút ("Phần mở rộng", "Chú thích", "Phương tiện") còn lại một biểu tượng nhỏ giữa ô rộng bằng tên nhóm. Đây rất có thể chính là "khoảng trống như chờ icon" anh/chị thấy. Ảnh Sheets và Slides ở 1485 px đã cho thấy hiện tượng này ở nhóm "Chỉnh sửa", "Trang chiếu", "Bảng tạm".

2. **Chỉ tab "Trang đầu" của Writer, Sheets, Slides có kịch bản thu gọn riêng.** Mọi tab khác dùng quy tắc mặc định: co lần lượt từ phải sang trái. Kết quả là nhóm bên phải đã co, nhóm bên trái còn nguyên, nên trông chắp vá.

3. **Banner chiếm khoảng 25% bề ngang ở màn hình phổ biến.** Từ 1280 px trở lên banner rộng 360 px. Ở 1485 px, vùng lệnh chỉ còn khoảng 1100 px, nên ribbon đã phải co ngay ở kích thước cửa sổ thông dụng nhất.

4. **Ribbon đang lẫn hai thế hệ nhóm.** Khoảng 25–30% nhóm đã được HST chỉnh (tên nhóm chữ đứng, lề 4/2). Phần còn lại vẫn là nhóm gốc (chữ nghiêng, lề 3/6). Draw chưa được chỉnh nhóm nào.

5. **Thân nhóm chỉ có 2 hàng.** Bộ office thương mại quen thuộc xếp 3 lệnh nhỏ chồng nhau; ở đây mẫu "1 nút lớn + 2 nút nhỏ" để lại lỗ khi số lệnh lẻ. Một số nhóm cũng thưa sẵn: Trình quản lý phần mở rộng xuất hiện 3 lần trong Writer, nhóm "Phương tiện" chỉ có 1 lệnh.

6. **Draw mặc định mở bằng thanh công cụ cổ điển, không phải ribbon.** Slides còn hiện thêm thanh vẽ dưới ribbon, trùng với nhóm "Bản vẽ".

## Phương án khuyến nghị theo giai đoạn

| Giai đoạn | Làm gì | Người dùng thấy | Rủi ro | Thời gian |
|---|---|---|---|---|
| 0. Xác nhận | Chụp và đo mọi tab của 4 ứng dụng ở 1920/1485/1366/1100 px; thử tắt công tắc `CollapseLadder` để kiểm chứng nguyên nhân 1; chốt quyết định banner | Chưa thay đổi | Không | 1–2 ngày công |
| 1. Sửa lõi dùng chung | Nhóm một nút lớn không bao giờ co thành biểu tượng trơ trọi; bỏ bước co nào tiết kiệm quá ít; tab chưa có kịch bản thì thu thành nút "tên nhóm ▾" thay vì co nham nhở; đồng bộ lề và kiểu chữ tên nhóm bằng script; banner gọn khi nhóm chưa đủ chỗ (nếu được duyệt) | Hết phần lớn "ô trống" trên mọi tab của Writer, Sheets, Slides; các nhóm đều nhau | Đụng mã co giãn đã vá nhiều lần; cần chạy lại bộ kiểm thử thu gọn | 5–8 ngày công |
| 2. Sắp xếp lại nhóm | Gộp nhóm thưa (Phương tiện vào Minh họa, bỏ nhóm Phần mở rộng trùng trên "Chèn"); thêm nhóm "Chỉnh sửa" cho Tìm/Thay thế; đưa Sắp xếp/Lọc về đúng chỗ; viết kịch bản thu gọn cho các tab dùng nhiều; xử lý khối trình đơn ở cuối mỗi tab | Lệnh nằm đúng chỗ quen thuộc, ít nhóm vụn | Đổi vị trí lệnh làm người dùng hiện tại bỡ ngỡ; phải sửa tệp giao diện 20.000 dòng | 9–14 ngày công |
| 3. Draw, Slides, bàn phím, menu | Quyết định và thực hiện ribbon cho Draw; ẩn thanh vẽ trùng ở Slides; phím tắt Alt ổn định khi nhóm thu gọn; thống nhất thuật ngữ menu và ribbon | Bốn ứng dụng nhất quán | Draw gần như làm mới từ đầu; tôi cho rằng ước tính 5–8 ngày của kế hoạch gốc là thấp | 8–12 ngày công |
| 4. Tùy chọn | Điều khiển thời lượng/xem trước cho Chuyển tiếp và Hoạt hình; chỉnh các tab ngữ cảnh; kiểm thử Windows/macOS | Slides đầy đủ hơn | Cần viết mã điều khiển thật, không chỉ thêm nút | 10–15 ngày công |

Giai đoạn 0–1 (khoảng 1,5 tuần) loại bỏ phần lớn cảm giác rời rạc. Toàn bộ là khoảng 33–51 ngày công, tương đương ước tính 32–52 của kế hoạch gốc, nhưng tôi đảo thứ tự: sửa lõi trước, bản đặc tả máy đọc và tái cấu trúc engine để sau.

## Tiêu chí nghiệm thu đo được

- Ở 1485 và 1366 px, không nhóm nào trên bất kỳ tab nào hiển thị dưới dạng biểu tượng đơn lẻ không chữ nằm trong ô rộng hơn 2 lần biểu tượng.
- Trừ nhóm thư viện kiểu, bề ngang thừa của mỗi nhóm không quá 12 px và 15% so với nội dung (hoặc tên nhóm, lấy giá trị lớn hơn).
- Ở 1485 px, "Trang đầu" của ba ứng dụng không có nhóm chính nào bị thu thành nút.
- Chiều cao ribbon không đổi theo bề ngang cửa sổ.
- 100% tên nhóm cùng kiểu chữ và cùng lề.
- Mọi lệnh bị thu gọn vẫn mở được sau tối đa một lần bấm.
- Không chuỗi giao diện nào chứa tên sản phẩm của hãng khác.

Tôi đề nghị bỏ tiêu chí "khảo sát 90% người dùng hoàn thành tác vụ" của kế hoạch gốc khỏi điều kiện phát hành; nên coi nó là việc tham khảo.

## Những điểm cần chủ dự án quyết định

1. **Banner:** cho phép dùng banner gọn 160 px khi các nhóm chưa đủ chỗ ở kích thước đầy đủ (trả lại khoảng 200 px), hay giữ nguyên 360 px từ 1280 px? Tôi khuyến nghị cho phép. Banner vẫn luôn hiển thị, nhưng diện tích quảng bá nhỏ hơn ở màn hình dưới khoảng 1600 px.
2. **Thân nhóm 2 hay 3 hàng:** 3 hàng giống bộ office quen thuộc nhất nhưng làm ribbon cao hơn và phải vẽ lại banner (đang cao 104 px). Tôi khuyến nghị giữ 2 hàng trong giai đoạn 1–2, rồi thử nghiệm 3 hàng sau.
3. **Draw:** chuyển sang ribbon mặc định ngay, hay giữ giao diện cổ điển đến giai đoạn 3? Tôi khuyến nghị để giai đoạn 3.
4. **Khối trình đơn cuối mỗi tab** (ví dụ nút "Chèn ▾" kèm 2 biểu tượng): bỏ hay giữ?
5. **Thuật ngữ:** kế hoạch gốc dùng "Thanh trình đơn" trong khi sản phẩm đang dùng "Thanh menu". "Phương tiện" và "Đa phương tiện" đang dùng lẫn. Các tên mới đề xuất ("Chỉnh sửa", "Chú thích đối tượng", "Nhóm và tổng phụ") cần anh/chị duyệt.
6. **"Thanh menu" anh/chị muốn sửa là gì:** hàng tên tab phía trên, hay menu cổ điển (đang ẩn mặc định)? Phạm vi giai đoạn 3 phụ thuộc câu trả lời này.

---

# Appendix (English, for implementers)

## Claim verification

W/S/P/D are the Writer/Sheets/Slides/Draw `notebookbar.ui` files, as in the plan.

| Plan claim | Verdict | Notes |
|---|---|---|
| Sparse groups (`W:5046`, `5126`, `5326`) | Confirmed | Single-command groups. `.uno:ExtensionManager` appears at `W:4442`, `5089`, `20390`. |
| Mixed compositions (`W:5077`, `5153`, `5243`) | Confirmed | `both` + `icon_size 3` + `valign center` versus `both-horiz` spanning two rows with no valign. |
| Collapse changes presentation, not topology (`HstRibbonLadder.cxx:36`, `117`) | Confirmed, understated | `SetGroupState` only walks toolboxes. Small state sets `SYMBOLONLY`; grid, row spans and caption are untouched. Visible in the Sheets and Slides Home shots at 1485. |
| Ladders only for three Home tabs (`HstRibbonLadders.hxx:36`) | Confirmed | Match is by exact ordered ID list (`PriorityMergedHBox.cxx:327–335`). Other tabs get `defaultLadder`, right to left, with no group-button state (`aCollapsible` all false). |
| Caption spacer sets minimum width (`W:3377`) | Partly | The 18 px pad exists (`W:3387`), but only in 46 launcher groups (W 26, S 10, P 10), which are wide anyway. Low impact. |
| Empty `AddonCommand` host (`W:20725`) | Confirmed structurally, overweighted | It is a trailing expand child on the Extension tab only, with no caption or separator. No other empty groups are evidenced. |
| Engine does not separate hiding from folding (`PriorityMergedHBox.cxx:235`, `136–141`) | Confirmed | True, but only matters if groups are hidden semantically; not needed for the main fix. |
| Gallery width uses `106 × DPI` (`:375–383`) | Confirmed | `W:4200` hexpand not checked. |
| Mixed spacing and caption style | Confirmed, quantified | Italic versus upright captions: W 74/24, S 62/27, P 69/17, D 57/0. |
| Collapsed group button is text + arrow (`:271`; `DropdownBox.cxx:105`) | Confirmed | |
| Banner budget (`HstBannerGeometry.hxx`) | Confirmed | 360/160 at lines 35–36, 1280 threshold at line 41, 8 px gap at line 95. 372/1485 ≈ 25%. |
| Draw module gate (`NotebookbarTabControl.cxx:405–424`) | Confirmed | Search, banner and key tips are created together for swriter/scalc/simpress only. |
| Draw `Active=Default` (`ToolbarMode.xcu:802`) | Confirmed in config | Writer/Calc/Impress are `notebookbar.ui`. `SfxNotebookBar.cxx:264–291` reads `Active`. Runtime default not verified. |
| Scorecard misjudges chevron (`tests/runtime/ribbon_scorecard_scoring.py:86`, `98`) | Confirmed | The plan cites the file without its `tests/runtime/` path. |
| Parity check is tab-level only (`check-office-parity.py:35`) | Confirmed | Actual lines are 37–38. |
| Key tips reassigned after collapse (`HstRibbonKeyTips.cxx:262`, `HstKeyTipTable.hxx:91`) | Confirmed | Only visible windows are collected; push buttons get an empty preferred tip. |
| File tab intercepted by backstage (`hstbackstage.cxx:110–153`) | Confirmed | |
| HST menu via `Addons.xcu`, no Draw context | Confirmed | |
| No size groups; `homogeneous` irrelevant (`builder.cxx:2905`, `layout.cxx:939`) | Unverifiable here | Upstream tree not read. |
| Menubar line numbers, `hstbackstage.ui:140–321`, `pdfviewerwindow.cxx:544` | Not checked | The PDF viewer files exist. |

## What the plan missed or got wrong

- **Root-cause ranking.** The default ladder plus the Small state is the likely direct cause of the Insert-tab complaint. A single `both` button is wider in Medium (icon + label on one line), so that step is skipped as non-shrinking and the group goes straight to Small. The plan's remedy, authored ladders for every normal and contextual page, is expensive; a better default rule is cheap.
- **Evidence gap.** There are no non-Home screenshots and no live gap data. Phase 0 must capture both before any `.ui` work.
- **Two-row body.** The grids are three rows including the caption. The plan's "three stacked small commands" template contradicts its own height criterion (164 px) and the 104 px banner art, and it is not raised as a decision.
- **Per-tab trailing menu block.** Blocks like `Insert-Menu` (`W:5899`, a `priority-1` DropdownBox with a menu button and two icons) sit at the end of most non-Home tabs. They are not inventoried as a source of inconsistency.
- **Font name box width.** It is roughly 210 px in the shots and never shrinks. The plan notes it but schedules nothing.
- **Slides drawing toolbar.** Flagged but assigned to no phase.
- **Terminology.** "Thanh trình đơn" conflicts with the shipped "Thanh menu". "Phương tiện" (`labelInsertMedia`) and "Đa phương tiện" (`labelMedia`) coexist. `l10n/vi-overrides.jsonl` has many entries marked UNVERIFIED.
- **Phase 2 over-engineering.** The eligibility/state split, content fingerprints and a machine-readable spec for all tabs are not needed for the visible fix.
- **Draw effort.** Zero HST-edited groups, no banner/search/key-tip path, classic default. Bundling it with menu and key-tip work at 5–8 days is optimistic.
- **Maintainability.** The series already has about 60 ribbon patches against four 13–20k-line `.ui` files, and the plan adds at least seven more. Prefer generator-driven edits (`scripts/patches/generate-ribbon-*.py`) and squash the ribbon `.ui` patches per application at the next upstream rebase.

## Suggested Phase 1 engine rules

All of these sit in `HstRibbonLadder.cxx` and `PriorityMergedHBox.cxx`.

1. Extend the `mbHstKeepLarge` idea: a toolbox authored Large that is the only toolbox in its group never goes to `SYMBOLONLY`.
2. In `select()`, skip a step whose gain is below a threshold (for example 24 px × DPI). When a group's Small width equals its caption width, the step is pointless.
3. For boxes without an authored ladder, mark every group collapsible and use the order Medium, then group button, then chevron; skip Small entirely.
4. Banner mode: choose Compact when `HstFullWidth()` of the current page exceeds the room beside the wide slot, instead of the fixed 1280 threshold. This needs the owner's decision and updates to `test_ribbon_banner_geometry.py` and `test_ribbon_banner_compact.py`.
5. Normalise caption style and margins with a script pass over the four `.ui` files, not by hand.

Fix scorecard checks "a" and "c" before using the scorecard as a gate, and extend `check-ribbon-scaling.py` beyond the Home tabs.
