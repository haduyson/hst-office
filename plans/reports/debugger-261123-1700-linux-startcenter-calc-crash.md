# Debug: Linux 1.0.4, ô "Bảng tính" không mở Calc và Writer thoát ở hộp Đoạn văn (23/11/2026)

## Kết luận

- **Đã tái hiện và tìm ra nguyên nhân gốc.** Hai lỗi 1 và 2 của tester cùng một nguyên nhân. Đây không phải hồi quy của
  1.0.4: gói 1.0.3 chính thức hỏng y hệt. Nó cũng không liên quan cf998cf7, welcome_dialog hay nhóm tab.
- **Nguyên nhân:** `patches/libreoffice/hst-gtk-ui-translation-c-locale.patch` (commit ab42395d, 19/11, đã có trong v1.0.3),
  tệp `vcl/unx/gtk3/hstuitranslate.cxx`. Hàm đưa cho `Translate::Create` một `string_view` trỏ vào giữa nội dung tệp .ui.
  `Translate::Create` của upstream lại chuyển `aPrefixName.data()` cho boost::locale như một chuỗi C (kết thúc bằng NUL).
  Vì thế boost đọc tên domain là `cui">\n  <requires lib="gtk+" version="3.24"` và lấy toàn bộ phần XML sau dấu `/` làm
  bảng mã. Catalog "cui" lưu trong cache bị hỏng. Boost đi kèm được build không có iconv, nên mọi lần tra một chuỗi gốc có
  ký tự ngoài ASCII đều ném `boost::locale::conv::invalid_charset_error`. Ngoại lệ này không được bắt trong
  `Scheduler::CallbackTaskScheduling`, nên tiến trình gọi `std::abort`, và crash handler ghi "Signal 11".
- **Khi nào xảy ra:** chỉ với gtk3, và chỉ khi `LC_MESSAGES` của tiến trình là C, POSIX hoặc C.*. Đó là trường hợp LANG
  bằng C.UTF-8, hoặc LANG trỏ tới một locale chưa cài (setlocale khi đó lùi về C). VM103 và máy chủ dev đều không có locale
  `vi_VN.UTF-8`. Catalog "cui" được tạo lần đầu bởi chính đoạn code này khi mở hộp thoại cui đầu tiên trong phiên:
  - "Mẹo của ngày" (Tip of the Day) hiện cùng tài liệu đầu tiên trong ngày. Bấm ô "Bảng tính" ngay sau khi mở profile mới
    là đúng trường hợp này.
  - Định dạng → Đoạn văn (cui).
- **Chặn phát hành?** Không phải hồi quy, nên 1.0.4 không tệ hơn 1.0.3. Tuy vậy đây là crash thật cho người dùng Linux
  chạy trong locale C hoặc thiếu locale. Bản sửa chỉ đổi một dòng, rủi ro thấp, và đã kiểm đỏ/xanh. **Đề nghị gộp
  fecb7d1b vào 1.0.4 rồi phát hành**. Nếu không gộp thì lỗi này không đủ để chặn, vì 1.0.3 đã có. Windows và macOS không
  bị ảnh hưởng, vì patch chỉ nằm trong `vcl/unx/gtk3`.
- **Lỗi 3 (giãn dòng, xoá gần đây, tab):** bị chặn hoàn toàn bởi crash này. Cần kiểm lại trên gói có bản sửa, hoặc trên
  VM103 với LANG bằng một locale đã cài (en_US.UTF-8, hoặc tạo vi_VN.UTF-8).

## Dòng thời gian (giờ Asia/Saigon)

| Giờ | Sự kiện |
|---|---|
| 17:13 | Host Xvfb, không có WM, deb 1.0.4 giải nén, profile mới: Start Center → Esc → ô "Bảng tính" → hộp "Khôi phục tài liệu" ("Không tên 1"). `last-session.err`: abort trong `Scheduler::CallbackTaskScheduling+0x66a`, giống tester. |
| 17:16 | Cùng kịch bản với deb 1.0.3 chính thức (sha 9a53f0ad… khớp SHA256SUMS): **cùng crash, cùng offset +0x66a**. |
| 17:20–17:28 | gdb `catch throw` trên 1.0.4: ngoại lệ cuối cùng là `boost::locale::conv::invalid_charset_error`, ném trong `Translate::get` ← libcuilo ← `SfxDispatcher::ExecuteList` ← `SfxBroadcaster::Broadcast` ← Scheduler. Break tại ExecuteList: slot 5407 = `SID_TIPOFTHEDAY`. |
| 17:31 | Container ubuntu:24.04 + openbox, deb 1.0.4 cài bằng apt, không có vi_VN: crash. |
| 17:36 | Cùng container, sau khi tạo `vi_VN.UTF-8` bằng localedef: Calc mở bình thường kèm "Mẹo của ngày: 1/20". |
| 17:38 | Writer trên host (locale C), dispatch `.uno:ParagraphDialog`: `RuntimeException: C++ code threw ...invalid_charset_error: Invalid or unsupported charset: UTF-8 or >\n  <object class="GtkDialog" id="TipOfTheDayDialog">…`. Bảng mã "nguồn" chính là phần XML của tệp .ui. |
| 17:41 | Break `Translate::Create`: lần gọi đầu tiên cho "cui" đến từ libvclplug_gtk3lo, có `len=3` và trỏ vào `cui">\n  <requires lib="gtk+"…`, không có NUL. Disassembly cho thấy đoạn code tìm `<interface`, `>` và `domain`. Grep chuỗi `<interface` dẫn tới hst-gtk-ui-translation-c-locale.patch. |
| 17:45 | Đối chứng trên host với `LC_ALL=en_US.UTF-8` (locale đã cài): cả 1.0.3 và 1.0.4 đều mở Calc và hiện "Mẹo của ngày". |
| 17:56–18:04 | Hàng đợi q261123-175640-ae96 (`--no-package --modules Library_vclplug_gtk3`, vm103:2): đạt, ra overlay. |
| 18:05–18:10 | Chép riêng `libvclplug_gtk3lo.so` mới vào bản sao cây 1.0.4. Check runtime mới đạt (PASS). Start Center → ô "Bảng tính" chạy 2/2 lần mở Calc, có lưới và hộp "Bạn có biết?" tiếng Việt, `last-session.err` rỗng. |

## Bằng chứng

- **Đoạn code lỗi** (hstuitranslate.cxx trong patch):
  ```cpp
  const std::string_view aDomain = attribute(std::string_view(aUi).substr(...), "domain");
  const std::locale aCatalog = Translate::Create(aDomain, rUILanguage);
  ```
  Upstream `unotools/source/i18n/resmgr.cxx:149`: `gen.add_messages_domain(aPrefixName.data());`. Khoá cache
  (`sIdentifier + aPrefixName`) vẫn đúng là "vi_VN.UTF-8cui", nên lần tạo đầu tiên quyết định catalog cho cả phiên.
- **Boost 1.91** (`boost/locale/gnu_gettext.hpp:62-71`): tên domain dạng "name/encoding" được tách tại dấu `/`.
  `shared/message.cpp:487`: cần chuyển bảng mã cho khoá khi bảng mã của locale khác bảng mã của domain. LO
  `external/boost/boost.noiconv.patch`: không có bộ chuyển nào, nên luôn ném `invalid_charset_error`.
- **Ảnh** trong `plans/reports/assets/linux-startcenter-calc-261123/`:
  - `c-locale-104-red-tile.png`: 1.0.4, hộp khôi phục.
  - `c-locale-103-red-tile.png`: 1.0.3, giống hệt.
  - `vi-locale-104-tile.png`: 1.0.4 khi có locale vi_VN, chạy đúng.
  - `c-locale-104-fix-tile.png`: bản sửa, lưới và Mẹo của ngày tiếng Việt.
- **Check runtime** `tests/runtime/check-gtk-ui-catalog-c-locale.py` (LC_ALL=C.UTF-8, gtk3, mở Tip of the Day và hộp Đoạn
  văn):
  - Gói 1.0.4: FAIL, cả hai lệnh ném `invalid_charset_error`, không có cửa sổ tiếng Việt.
  - Có bản sửa: PASS.

## Giả thuyết đã loại

| Giả thuyết | Kết quả |
|---|---|
| cf998cf7 (dispose canvas, Invalidate frame) | Loại. 1.0.3 chưa có cf998cf7 mà vẫn crash y hệt. Khi có locale, 1.0.4 chạy đúng, và sau bản sửa lưới vẽ đầy đủ. |
| Hồi quy giữa v1.0.3 và 113ee898 (gtk3 frame offset, start-center, nhóm tab) | Loại. Hai gói crash cùng offset và cùng ngoại lệ. Patch gây lỗi đã có từ v1.0.3. |
| Do openbox hoặc Xvfb | Loại. Crash cả khi không có WM lẫn khi có openbox. Yếu tố quyết định là locale: thêm vi_VN.UTF-8 hoặc dùng en_US.UTF-8 thì hết. |
| welcome_dialog, startup_prompts (XModel3) | Không phải nguyên nhân của crash: tất cả các lần chạy của tôi đều không có dòng XModel3 nào. Xem câu hỏi còn mở. |

## Bản sửa

- Nhánh `fix/linux-startcenter-calc-1.0.4` @ **fecb7d1b**, tách từ origin/main d03d820c (không khác 113ee898 về patches/), đã
  push, chưa merge.
  - Trong patch, tên domain được chép sang một `OString` (kết thúc bằng NUL) trước khi gọi `Translate::Create`. Thêm một
    đoạn ghi chú vào header patch, và sửa số dòng của hunk.
  - Thêm `tests/runtime/check-gtk-ui-catalog-c-locale.py`.
- Hàng đợi: q261123-175640-ae96 đạt. Overlay chỉ dùng để thử. Gói phát hành phải là bản build đủ, có fecb7d1b.

## Ngăn tái diễn

- Ma trận kiểm Linux cần chạy cả với LANG=C.UTF-8 (hoặc một locale chưa cài) **và** với một locale đã cài. Lượt kiểm
  hôm nay chạm locale C một cách tình cờ, nên trước đó không ai thấy lỗi.
- Đưa check runtime mới vào bước kiểm Linux.
- Khi review: không truyền `string_view` lấy từ giữa một buffer vào API upstream nhận `std::string_view` rồi gọi
  `.data()` (ở đây là `Translate::Create`). Có thể làm cứng upstream bằng `std::string(aPrefixName)` trong resmgr.cxx, nhưng
  việc này không cần cho 1.0.4.

## Môi trường đã dọn

- VM103 **không bị đụng tới**: không cài, không chạy gì trên đó ngoài job hàng đợi build do dispatcher đưa vào slot vm103:2.
  Baseline 679 gói vẫn nguyên.
- Đã dừng Xvfb :91, các tiến trình `scdbg.bin` và gdb. Đã xoá container `dbg-sc104` và thư mục `/data/hst-agents/sc-calc-104`.
  Đã xoá worktree `/home/wt/linux-startcenter-calc`; nhánh vẫn còn trên origin. Không đụng HST1, HST4. Không build gói trên
  máy dev.

## Câu hỏi còn mở

- Traceback `XModel3` trong `home5-hst-office.log` (09:51:02Z) xuất hiện khi `welcome_dialog.execute()` trả về: có một
  lượt nạp tài liệu chạy trong vòng modal của welcome và `SfxBaseController::ConnectSfxFrame_Impl` (sfxbasecontroller.cxx:1189)
  không lấy được model. Tôi chưa tái hiện được: đã thử bấm ô khi welcome đang mở, nâng Start Center lên trên welcome, và
  mở xlsx qua IPC. Phiên đó sau đó vẫn crash vì lỗi locale. Cần biết chính xác tester đã làm gì lúc 09:51 trong phiên AppImage.
- Có nên kiểm thêm trên một máy desktop Linux thật mà LANG là locale chưa cài (ví dụ Deepin, Mint đặt tiếng Việt) để ước
  lượng số người dùng 1.0.3 bị ảnh hưởng không?

Status: DONE_WITH_CONCERNS
Summary: Lỗi ô "Bảng tính" và lỗi hộp Đoạn văn cùng do hst-gtk-ui-translation-c-locale.patch truyền tên domain không kết thúc NUL, nên catalog cui hỏng và văn bản không phải ASCII làm office abort khi locale là C. Lỗi có từ 1.0.3, không phải hồi quy. Bản sửa fecb7d1b đã kiểm đỏ/xanh; đề nghị gộp vào 1.0.4. Traceback XModel3 vẫn chưa giải thích được.
