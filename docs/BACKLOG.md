# HST Office — backlog

**Pivot của owner: 2026-10-29 12:34.** HST Office là bộ ứng dụng **standalone**, build **LibreOffice từ source**, mang thương hiệu HST Office / HST Writer / HST Sheets / HST Slides. Quyết định này thay lựa chọn engine trong brief và ADR 0001. Codex plan/review; Claude implement; push trực tiếp `main`, không PR.

Nguồn thực thi: [kế hoạch standalone](../plans/261029-1234-hst-office-libreoffice-standalone/plan.md). Main hiện tại `577f620` có audit/brand assets; chưa có source build LibreOffice hay installer HST đã kiểm thử. Nhánh `archive/onlyoffice-plugin-first` tại `e0517d71c813535087c401b2683bec0784d71fd8` giữ implementation ONLYOFFICE để tra cứu thuật toán, không dùng làm runtime mới. Giữ [đặc tả NĐ30](VIETNAMESE_OFFICE_SPEC.md), logo gốc và generator hiện có.

`planned` = phải triển khai; `blocked` = vẫn thuộc scope nhưng thiếu điều kiện; `superseded` = cách triển khai cũ đã bị thay; `later` = ngoài đợt Linux đầu. P0 = dữ liệu/crash/điều kiện bắt buộc; P1 = tương thích/khả năng dùng quan trọng; P2 = tiện ích. Không coi blocker hoặc test chưa chạy là PASS.

## Audit, source build và nhận diện

| ID | P | Công việc và nghiệm thu | Phụ thuộc | Trạng thái / phase |
|---|---|---|---|---|
| LO-AUD-01 | P0 | Audit nguồn tại tag; ADR 0002 thay 0001; ghi pivot vào kiến trúc/brief, giữ lịch sử | — | planned · 00 |
| LO-AUD-02 | P0 | Khuyến nghị 26.8.1; pin tag/SHA/archive/hash thật, so 26.2.6; không tự nâng phiên bản | LO-AUD-01 | planned · 00 |
| LO-LEG-01 | P0 | Đọc COPYING, COPYING.MPL, license.xml và notices sinh theo build; MPL cho file chịu MPL, mã HST độc lập theo giấy phép độc quyền `LicenseRef-HST-Proprietary` từ 1.0.4 (AGPL-3.0 cho 1.0.0–1.0.3); kiểm điều kiện tương thích và third-party | LO-AUD-02 | planned · 00 |
| LO-LEG-02 | P0 | Kiểm TDF trademark policy; bỏ dấu hiệu TDF/LibreOffice khỏi nhận diện sản phẩm, giữ “based on LibreOffice” và notices/source đúng | LO-LEG-01 | planned; policy tự động bị chặn · 00/02 |
| LO-LEG-03 | P0 | Giữ nguồn NĐ30; kiểm hiệu lực, provenance bảng mã, font và dictionary trước claim/phân phối tương ứng | LO-LEG-01 | planned; hiệu lực NĐ30 chưa xác nhận · 00/05 |
| LO-BLD-01 | P0 | Fetch source/companion deps theo lock; Ubuntu 24.04 toolchain/config có provenance; source build thật trên VPS | LO-AUD-02 | planned; cần quyền/network · 01 |
| LO-BLD-02 | P0 | Measure CPU/time/RSS tổng/disk liên tục, giữ ≥10 GiB; thử 4 jobs, ccache 2 GiB; envelope 40 GiB phải đo | LO-BLD-01 | planned · 01 |
| LO-BLD-03 | P0 | Có executable tham chiếu upstream và HST, smoke ba module; không dùng binary đổi vỏ để nhận source-built | LO-BLD-02 | planned · 01/02 |
| LO-BRD-01 | P0 | Giữ logo gốc/generator; sinh đủ intro/about/logo/module/OS icons, không fallback sang TDF marks | LO-LEG-02 | planned; asset cũ đã kiểm · 02 |
| LO-BRD-02 | P0 | HST app/module/title/Start Center/About/splash/desktop/package; profile riêng; credits/version/SHA/contact đúng | LO-BRD-01, LO-BLD-03 | planned · 02 |
| LO-BRD-03 | P0 | Help offline/HASON TECH; thay marketing/update URLs; không tạo endpoint giả hoặc xóa license attribution | LO-BRD-02 | planned · 02/03 |

## Mặc định, tốc độ và tính năng Việt

| ID | P | Công việc và nghiệm thu | Phụ thuộc | Trạng thái / phase |
|---|---|---|---|---|
| LO-CFG-01 | P0 | Tabbed mặc định cả ba module; chuyển classic/English và lưu lựa chọn qua restart/upgrade | LO-BRD-02 | planned · 03 |
| LO-CFG-02 | P0 | UI vi-VN khi OS Việt; A4/TNR defaults; ND30 20/20/30/15 mm; font thiếu được báo, không bundle font thương mại thiếu phép | LO-CFG-01 | planned · 03 |
| LO-CFG-03 | P0 | Không telemetry/crash upload/update TDF/extension fetch tự động; trace cả attempted DNS/connect và chạy offline | LO-CFG-01 | planned · 03/08 |
| LO-PERF-01 | P0 | Nghiên cứu bug tracker, xác minh fix ancestry; Linux baseline/HST đo input→menu visible p50/p95/p99/raw samples | LO-BLD-03 | planned · 04 |
| LO-PERF-02 | P0 | Mac harness CGEvent/AX/frame capture, profiler, cold/warm/context/long-session matrix; tách physical/synthetic gestures | LO-PERF-01 | planned harness; execution blocked: chưa có Mac · 04 |
| LO-PERF-03 | P0 | Sửa bằng config an toàn/upstream backport/source patch theo trace; đo trước/sau và giữ chức năng menu | LO-PERF-01, LO-PERF-02 | blocked cho claim sửa lỗi Mac · 04 |
| LO-EXT-01 | P0 | Spike Python-UNO OXT thật: bundled discovery, dialog, insert/Undo/save/reopen; extension HST không cần hạ macro security (mức mặc định nay là Vừa, xem mục macro VBA beta.5) | LO-BLD-03, LO-CFG-01 | planned · 05 |
| LO-EXT-02 | P0 | Wizard 7 loại NĐ30; port data/layout/validation từ archive, preview/Cancel/Undo, A4/margins/styles, fields do user nhập | LO-EXT-01, LO-LEG-03 | planned · 05 |
| LO-EXT-03 | P1 | TCVN3/VNI→Unicode có mapping/vector độc lập, chọn encoding, preview, stale-selection guard, Undo giữ format | LO-EXT-01, LO-LEG-03 | planned · 05 |
| LO-EXT-04 | P0 | VND/dd/mm/yyyy/percent qua UNO; giá trị/công thức/date serial không bị đổi | LO-EXT-01 | planned · 05 |
| LO-EXT-05 | P0 | CSV UTF-8 native defaults và tool preview; BOM/quotes/newlines/5.000 rows; leading zeros/formula text an toàn, Cancel/Undo/overwrite guard | LO-EXT-01 | planned · 03/05 |
| LO-EXT-06 | P1 | Autotext NĐ30 dùng chung data; vi/en, keyboard/focus/accessibility; help offline | LO-EXT-02 | planned · 05 |
| LO-EXT-07 | P1 | Spellcheck vi-VN với aff/dic pin và license cho phép; đúng/sai/suggestion có test | LO-LEG-03, LO-EXT-01 | planned; license/source chưa xác nhận · 05 |
| LO-TPL-01 | P0 | 7 OTT: công văn/thông báo/quyết định/tờ trình/báo cáo/giấy mời/biên bản | LO-EXT-02 | planned · 06 |
| LO-TPL-02 | P0 | 6 OTS: chấm công/lương/dự toán/thu chi/thống kê/danh sách; typed cells/formulas/print settings | LO-EXT-04 | planned · 06 |
| LO-TPL-03 | P0 | 5 OTP: họp cơ quan/báo cáo đơn vị/giảng dạy/hội nghị/báo cáo doanh nghiệp | LO-EXT-01 | planned · 06 |
| LO-TPL-04 | P0 | Catalog offline/Template Manager; mở bản mới; 18 mẫu edit/save/reopen/export OOXML/PDF, normalized rebuild hashes trên build tree | LO-TPL-01, LO-TPL-02, LO-TPL-03 | planned · 06; final installed QA ở LO-QA-02 |

## Packaging, QA, CI và bàn giao

| ID | P | Công việc và nghiệm thu | Phụ thuộc | Trạng thái / phase |
|---|---|---|---|---|
| LO-PKG-01 | P0 | Bộ .deb x86_64 từ source, HST package/version/path/deps/icons/profile, bundled OXT/templates/notices/source | LO-BRD-02, LO-CFG-03, LO-TPL-04 | planned · 07 |
| LO-PKG-02 | P0 | Container Ubuntu 24.04 sạch: install/launch/upgrade/uninstall/purge/reinstall, hashes tài liệu và profile giữ nguyên | LO-PKG-01 | blocked execution: Docker socket denied hiện tại · 07 |
| LO-QA-01 | P0 | Fixture recipe/provenance/hash; DOCX/XLSX/PPTX open/edit/save/reopen headless + GUI Xvfb; no P0 crash/data loss | LO-PKG-02 | planned · 08 |
| LO-QA-02 | P0 | Test thật wizard/converter/CSV/18 mẫu/Undo/recovery/offline; version/backend/font/locale/screenshot có evidence | LO-QA-01 | planned · 08 |
| LO-QA-03 | P1 | Writer/Sheets/Slides feature và legacy-format matrix; limitations rõ, không claim Office 100% | LO-QA-01 | planned · 08 |
| LO-QA-04 | P1 | Microsoft Office roundtrip, IME/print/multi-monitor thực; không thay bằng scripted Unicode | LO-QA-01 | blocked: chưa có máy/license/thiết bị · 08 |
| LO-QA-05 | P0 | Native Windows/macOS compatibility và Mac latency before/after | LO-QA-01, LO-PERF-02 | blocked: chưa có máy · 04/08/09 |
| LO-CI-01 | P0 | Quality push-main thật: tests/assets/licenses/OXT/docs, actions pinned, permissions/retention hữu hạn | LO-EXT-01 | planned · 09 |
| LO-CI-02 | P0 | Đo Linux GitHub runner feasibility theo peak/time thực; fail preflight nếu thiếu disk, dùng VPS đã đo khi phù hợp | LO-BLD-02, LO-PKG-01 | planned; API connectivity/quota chưa xác minh · 09 |
| LO-CI-03 | P0 | Windows/macOS manual skeleton + config/toolchain/package/signing prerequisites; invocation fail BLOCKED, không artifact giả | LO-AUD-02 | planned skeleton; native build blocked · 09 |
| LO-DOC-01 | P0 | README/docs index/BUILD/RELEASE_CHECKLIST/COMPATIBILITY_MATRIX đúng standalone và evidence; ADR/brief cũ rõ superseded | LO-QA-01, LO-CI-01 | planned · 10 |
| LO-DOC-02 | P0 | Codex review, Claude sửa, scoped conventional commit/push main không PR/force; theo CI đúng SHA | LO-DOC-01 | blocked publication: Git metadata read-only/network hiện tại · 10 |
| LO-REL-01 | P0 | Linux artifact reviewable: checksum/source/license/clean-install/runtime evidence, platform blockers công khai | LO-PKG-02, LO-QA-02, LO-DOC-01 | planned · 07–10 |
| LO-REL-02 | P1 | Public release/tag và signed native installers sau máy/build/QA/credentials và release authority | LO-REL-01, LO-QA-05 | blocked; không tự publish trong lượt lập kế hoạch |

## Các mục ONLYOFFICE đã superseded và phần được giữ

Bảng cũ được lưu tại Git main `577f620`, [plan plugin-first](../plans/261029-1118-hst-office-phase0-plugin-first/plan.md) và nhánh archive. Các tiêu chí nhắc Asc/CEF/GUID `.plugin`, upstream nguyên bản hoặc “không build engine” không còn là yêu cầu hiện hành.

| ID cũ | Trạng thái sau pivot | Thay thế / phần giữ |
|---|---|---|
| AUD-01/02/04/05, LEG-04 | **superseded — ONLYOFFICE engine/license/rebrand gate** | LO-AUD/LEG; owner đã chọn source-built LibreOffice, không hỏi lại đường A/B |
| AUD-03, LEG-01/02/03 | carried forward với engine mới | Resource measurements, notices/source, ND30/mapping provenance qua 00/01/05 |
| SDK-01/02/03/04/05 | **superseded — ONLYOFFICE SDK/iframe/bridge/.plugin** | LO-EXT-01 và native UNO contract; vẫn giữ offline/Undo/install safety |
| WRT-07, BRD-02, TPL-02 | **superseded — plugin-only UI/About/catalog** | Native wizard, app About và Template Manager; data/algorithm tham khảo được giữ |
| WRT-01–06/08/10; SHT-01–07; SLD-01–03/05; UX-01/02; QA-01–07 | carried forward | UNO features và real-runtime QA 03–08; giới hạn Office/IME/phần cứng vẫn phải báo |
| WRT-09, SHT-08, SLD-04, TPL-01 | carried forward, native templates | Đủ 7/6/5; OTT/OTS/OTP và OOXML roundtrip, shared-data generation |
| BRD-01 | giữ bằng chứng baseline | Asset/generator đã kiểm; mở rộng cho standalone ở LO-BRD-01 |
| BRD-03/04, REL-01 phần Linux | **superseded — cấm standalone/installer ở lượt cũ** | Nay là scope bắt buộc LO-BRD/PKG/REL; không còn ONLYOFFICE legal gate |
| CI-01/02/03/04; REL-01 phần Windows; REL-02 | **superseded — plugin artifact/ONLYOFFICE build workflow** | Quality/native OXT/Linux source CI; Win/Mac skeleton vẫn BLOCKED vì máy, không vì engine choice |
| LEG-05, CI-05, REL-04 | carried forward theo phạm vi release mới | Inventory/notices/source/checksums hiện tại; public tag và đa nền tảng cần release gates |
| WRT-11, SHT-09/10, UX-03, REL-03 | later | Kiểm thể thức nâng cao, cảnh báo tương thích nâng cao, UX sâu, RPM/AppImage; không tự mở scope |

## Kế hoạch theo phiên bản (chủ dự án, 2026-10-30)

- **v1.0.0-beta.2:** khóa phạm vi — chỉ hoàn tất và build các phần đang làm (tab tài liệu, nút × đóng tất cả tab, 18 mẫu HST, sách F1 offline, kiểm tra cập nhật, trình cài tiếng Việt, icon mới, bản dịch). Không thêm việc mới.
- **v1.0.0-beta.3:** banner Start Center — mỗi nhãn giải pháp (AIOS, eChatbot, Zalo Mini App, HST SEO, HST Post, AI Dễ Lắm) bấm được riêng, mở URL trong `data/hst/solutions.json` kèm UTM `utm_medium=start-center` (chuyển nhãn từ chữ trong ảnh sang nút thật). Sửa tồn đọng từ beta.2:
  - `ProductName` trong version resource Windows (`include/default.rc`, hiện ở Properties → Details của `soffice.exe`) vẫn là "LibreOffice" → "HST Office".
  - Menubar cổ điển đôi khi hiện lại khi chuyển tab giữa Calc/Impress trên GTK3 (cosmetic; sửa trong vcl GTK menubar/sfx2), xác minh trên desktop thật và Windows.
  - Crash GTK3 hiếm (menubar/clipboard) khi mở tài liệu ngay sau khi đóng tài liệu ẩn dưới Xvfb, xảy ra cả khi tắt tab; xác minh trên desktop thật.
- **Đã làm (beta.5):** *HST ▸ Thiết lập USB Token* trên Linux/macOS: nhận diện driver PKCS#11 đã cài, đăng ký vào đúng kho NSS qua `modutil` hoặc `pkcs11.txt` khi không có công cụ NSS; nhãn và kết quả luôn tiếng Việt. Ưu tiên VNPT-CA Token Manager trên macOS (`libvnptca_p11_v8.dylib`) cho Feitian ePass2003Auto của chủ dự án, vì OpenSC không đọc được token đó. Có nhận diện Feitian, SafeNet, Bit4id, OpenSC, MISA/EasyCA macOS và đăng ký p11-kit trên Linux; không đoán tên thư viện Viettel/BKAV/FPT khi chưa có bằng chứng. Không kèm/cài driver, không hỏi PIN trong thiết lập. Kiểm thử SoftHSM2 cả hai cách đăng ký; GUI macOS đã đạt trên máy Mac arm64 của GitHub; vẫn cần thử token VNPT thật. [Báo cáo](../plans/reports/codex-usb-token-setup.md).
  - **Đã làm (beta.4):** Lối tắt đổi ngôn ngữ giao diện (chủ dự án duyệt 2026-10-31; `patches/libreoffice/hst-language-selection.patch`, kiểm tra `tests/runtime/check-language-selection.py`): menu *HST ▸ Ngôn ngữ giao diện ▸ Tiếng Việt / English / Theo máy* (nhãn luôn tiếng Việt), ghi `UILocale` của người dùng, hỏi "Khởi động lại ngay?" và mở lại các tài liệu đang mở. Chỉ là lối tắt tới *Công cụ ▸ Tùy chọn ▸ Ngôn ngữ và vùng ▸ Chung ▸ Giao diện người dùng* đã có sẵn. Khởi động lại phải mở lại **mọi** tài liệu đang mở, kể cả chưa lưu/chưa đặt tên (dựa trên cơ chế khôi phục phiên; không dùng quiet-quit vì xóa cờ "đã sửa"). Kèm các sửa an toàn từ đợt rà soát ngôn ngữ ([báo cáo](../plans/reports/codex-language-selection-261031-0943-audit-design.md)): giá trị `en`/`en-GB` bị xóa về Mặc định lúc khởi động; Tùy chọn không khóa ô ngôn ngữ khi quản trị đã khóa và không báo lỗi khi ghi thất bại; gói tiếng Việt thiếu một phần cho giao diện lẫn lộn. Quy tắc "chọn English thì các phần luôn-tiếng-Việt chuyển sang tiếng Anh" đã bị chủ dự án bỏ (2026-10-31): các phần đó vẫn luôn tiếng Việt.
- **v1.0.0-beta.4 (bổ sung, chủ dự án 2026-10-31: gom toàn bộ việc dự kiến cho 1.0 vào beta.4, trừ chuyển repo):**
  - Chuyển mã TCVN3/VNI → Unicode trong Bảng tính (hiện chỉ có trong Văn bản).
  - Rà và sửa phím tắt Alt+chữ bị trùng trên ribbon/menu tiếng Việt (KEY-01/02 của đợt rà soát UX).
  - Kiểm tra độ tương phản chế độ tối của các hộp thoại HST (cần ảnh từ máy thật).
  - Lỗi nhỏ tồn từ beta.3: mẫu "Japanese normal" hiện tên tiếng Anh; khung định dạng trang chiếu ở thanh bên trống khi giao diện tiếng Anh.
  - **Đã làm (beta.5):** Công cụ USB Token nhận diện driver hãng token (Feitian, SafeNet, Bit4id) và OpenSC; hướng dẫn chọn driver tương thích khi thiếu. OpenSC chỉ dùng cho token được hỗ trợ, không mặc định thay thế driver VNPT ePass2003Auto.
  - Khóa cấu hình kiểm tra cập nhật qua `.xcd`/registry (đưa schema vào lõi).
  - Gói Linux cho Ubuntu 22.04, Debian 13 và Ubuntu 26.04 (build riêng hoặc gói Python kèm theo).
  - Trang "Điểm mới" riêng cho nút "Xem điểm mới".
  - ~~Ký số bộ cài Windows~~ — hoãn vô thời hạn (chủ dự án 2026-10-31). macOS đã ký Developer ID + notarize (chạy thử được chấp nhận, chủ dự án mở được trên M2).
  - Mở tab mới (+) rất chậm trên Mac M2 (chủ dự án 2026-10-31): đo và sửa trên cả 3 hệ điều hành.
  - Đóng tab bằng phím tắt hoặc chuột không được làm ứng dụng bị ẩn/thu nhỏ: tab kế bên (hoặc Start Center) hiện lên và được chọn.
  - Khởi động chậm sau khi đóng hộp chào mừng: Start Center phải sẵn sàng ngay khi đóng hộp.
  - Ribbon sáng trắng cho Writer/Sheets/Slides (chữ tối dễ đọc; màu riêng của ứng dụng chỉ còn ở đường nhấn dưới thẻ đang chọn và icon) trên cả 3 hệ điều hành.
  - **"Cập nhật ngay"** (đã làm, xem [UPDATE_INSTALL.md](UPDATE_INSTALL.md); chưa thử trên máy Windows/macOS thật) (chủ dự án 2026-10-31): nút trên thanh báo phiên bản mới thay cho "Tải về" — HST Office tự tải bộ cài cho đúng hệ điều hành, kiểm tra SHA256 (và chữ ký manifest Ed25519), **hỏi người dùng** "Đóng HST Office để cập nhật?", lưu/hỏi lưu tài liệu, chạy bộ cài (Windows msiexec — UAC; Linux cài `.deb` qua pkexec/PackageKit; macOS thay `HST Office.app` đã ký Developer ID, kiểm tra chữ ký trước khi thay) rồi mở lại. Không bao giờ cài ngầm; luôn còn lựa chọn "Tải về" thủ công; quản trị viên tắt được.
  - Chuyển tab tài liệu mượt như trình duyệt trên cả 3 hệ điều hành (chủ dự án 2026-10-31): trên macOS mỗi lần chuyển tab trông như chuyển sang màn hình khác; tìm nguyên nhân (mỗi tab là một cửa sổ riêng bị ẩn/hiện) và sửa cho chuyển tab tức thì, không hiệu ứng, cùng vị trí/kích thước.
- **v1.0.0-beta.5 (chủ dự án 2026-11-04: không phát hành beta.4.1; mọi sửa lỗi sau beta.4 và các việc dưới đây vào beta.5):**
  - Ribbon theo Microsoft Office: thẻ và nhóm của Writer, Sheets, Slides theo Word, Excel, PowerPoint (đã làm, `hst-ribbon-tabs.patch`, `tests/runtime/check-ribbon-tabs.py`; chỉ thử trên gtk3 Linux, Windows/macOS chưa thử). Chuyển tiếp và Hiệu ứng mở bảng bên, chưa có bộ sưu tập hiệu ứng ngay trên ribbon.
  - Chưa rõ nguyên nhân: một lần soffice dừng (signal 6) trong `SfxDispatcher::QueryState` khi ribbon được dựng từ `SwDocShell::GetState` lúc đang nạp tài liệu (báo 2026-11-05). Không tái hiện được: 0/450 lần khởi động có mở tài liệu (thêm 180 lần khởi động thường chưa chắc đã qua hộp thoại chào mừng). `hst-writer-ribbon-own-view.patch` là chốt phòng thủ, chưa chứng minh là sửa đúng; mở lại nếu gặp lần nữa.
  - Thẻ theo vùng chọn (bảng, ảnh, biểu đồ, hình vẽ; `hst-ribbon-contextual.patch`, `tests/runtime/check-ribbon-contextual.py`) và Mẹo phím Alt (`hst-ribbon-keytips.patch`, `tests/runtime/check-ribbon-keytips.py`): đã làm, chỉ thử trên gtk3 Linux. Chưa thử Windows/macOS; Option trên macOS và bộ gõ tiếng Việt (IBus, Unikey) có thể chặn phím, chưa thử.
  - *Sửa lỗi sau beta.4 (đã làm):*
  - macOS: nút "+" → "Mở tệp" → chọn tệp làm ứng dụng treo lâu rồi màn hình trắng; phải dùng Tệp tin ▸ Mở trên thanh menu mới mở được. Kiểm tra cùng đường đi trên Windows/Linux và thêm vào bài kiểm tra tab.
  - Ribbon: nền trắng + viền mảnh màu nhạt theo ứng dụng (giống hình writer-home.png trên Linux) trên cả 3 hệ điều hành.
  - Kiểm tra chính tả tắt sẵn khi mới cài; sửa gạch đỏ sai chữ tiếng Việt (NFD + hai cách bỏ dấu); trang F1 "Kiểm tra chính tả" và "Làm việc với PDF".
  - Menu "+" dùng nhãn "HST Writer — Văn bản / Document"… như cột Tạo ở Start Center.
  - Số phiên bản đầy đủ trong tên tệp tải về và trong Get Info (macOS) / Properties (Windows) / thông tin gói (Linux).
  - Hậu tố phím tắt kiểu "Thêm (_A)" trong bản dịch tiếng Việt (hoãn từ beta.4.1, đã làm): chữ phím tắt nằm trong từ ("_Thêm", "Đó_ng", "Trợ g_iúp"), không trùng trong cùng hộp thoại. Trước: 556 mục `.po` (446 cặp khác nhau, kể cả "_Yes" của `framework`; 556 chuỗi trong `.mo` đã build), cui 308, sd 129, chart2 59, extensions 18, sfx2 15, filter 10, basctl 7, sc 4, dbaccess 2, wizards 2, framework 1, sw 1. Sau: 0 trong `.po` và `.mo`. `l10n/vi-overrides.jsonl` thêm 625 dòng, sửa 3 dòng: 555 chuỗi có hậu tố và 73 chuỗi gốc đổi chữ phím tắt để nhường chữ cho nút chuẩn trong cùng hộp thoại hoặc vì phím hỏng như "Dư_owng"; "Đồng ý (_Y)" của `framework` thành "_Có" bằng `hst-framework-stock-yes-vi.patch` (sau `hst-document-tabs.patch`). `check-access-keys.py` kiểm tra thêm từng hộp thoại `.ui` khi có cây nguồn ([thuật ngữ](L10N_GLOSSARY.md#phím-truy-cập-altchữ-trong-menu-và-ribbon)).
  - Phần còn lại của phím tắt và dấu thanh (đã làm, chủ dự án 2026-11-04 yêu cầu làm hết trong beta.5): phím trong ngoặc chứa từ tiếng Anh ("(_Watermark)", "(_lossless)") 2 → 0, nay là "_Ký bằng hình mờ", "Nén không mất _dữ liệu"; dấu thanh kiểu cũ trên oa/oe/uy (Xoá, hoà, huỷ, Tuỳ…) 941 mục `.po` (476 giao diện, 465 trợ giúp) → 0, sửa tự động khi build; phím trùng trong hộp thoại do bản dịch gốc 293 → 37 (20 trùng y như tiếng Anh, 17 hộp thoại hết chữ ASCII) cộng 12 ngoại lệ ở Tìm và thay thế/Nhập CSV; phím không phải ASCII 158 → 3 (nhãn ">>", "<<", "..."). Nút chuẩn Apply mọi module: "Á_p dụng".
  - Phím tắt theo Microsoft Office (chủ dự án 2026-11-04, đã làm): Tìm và thay thế dùng thuật ngữ và phím của Word/Excel tiếng Việt, 0 phím trùng giữa các điều khiển Writer hoặc Calc cùng hiện (trước: 11 ngoại lệ); "Tùy chỉnh" thay "Tùy biến"; lý do/nguồn từng dòng ghi trong `reason` của `l10n/vi-overrides.jsonl`.
  - *Việc mới (chủ dự án 2026-11-04):*
    - Tìm tính năng trong HST Office bằng phím tắt (gõ để tìm, có tìm không dấu).
    - Hộp Giải pháp HASON TECH: hiện mô tả ngắn cạnh tên từng giải pháp.
    - Tệp nặng nhiều công thức/hình (Toán, Lý, Hóa): mở chậm, công thức/hình không hiện hoặc hiện sai. *Đã làm:* xuất PDF/in công thức MathType/ChemDraw dạng vector (xuất PDF bộ 27 tệp mẫu 217 s → 30 s); chữ TCVN3/VNI (.VnTime, VNI-Times) trong công thức WMF/EMF, .doc và .docx hiện đúng; font Euclid của MathType cũ; mũi tên phản ứng dài liền nét trên Linux (font URW Standard Symbols PS, gói .deb phụ thuộc fonts-urw-base35); công thức OMML theo cỡ chữ của đoạn như Word. Còn: khoảng cách quanh dấu trong OMML, kiểm tra Windows/macOS. [Báo cáo](../plans/reports/stem-docs-261104-mathtype-previews-pdf-vn-fonts.md).
    - Giống Microsoft Office (đã làm): phím tắt Word/Excel/PowerPoint, phím Microsoft thắng khi trùng phím LibreOffice ([bảng đối chiếu và danh sách phím bị thay](SHORTCUTS-MSOFFICE.md)); lưu mặc định `.docx`/`.xlsx`/`.pptx` không hỏi giữ định dạng, tệp `.doc`/`.xls`/`.ppt` vẫn hỏi; lề Writer 2,54 cm; phông Sheets/Slides Calibri hoặc Carlito.
    - Viết/sửa macro VBA cho Writer và Sheets (đã làm: "Macro VBA" ở menu HST, thẻ Công cụ, Alt+F11; Alt+F8 mở hộp thoại macro ở cả Writer và Sheets; trang F1 `macro-vba.html`; báo cáo [vba-261104](../plans/reports/vba-261104-1224-vba-authoring-writer-sheets.md)).
      - **Bảo mật macro mặc định = Vừa** (chủ dự án duyệt 2026-11-04, thay ghi chú cũ "không hạ macro security"): luôn hỏi trước khi chạy macro trong tệp từ nguồn chưa tin cậy, không bao giờ chạy ngầm. Macro tự viết trong tài liệu mới chạy ngay.
      - Alt+F8 trong HST Writer mở hộp thoại macro như Word, thay phím chọn mở rộng (vẫn có ở ô chế độ chọn trên thanh trạng thái); Alt+F11 mở trình soạn VBA (chủ dự án duyệt 2026-11-04).
      - Word VBA trong beta.5: mục tiêu ≥20/24 trường hợp của `tests/runtime/vba_cases.py`; dự án VBA có mã chữ Việt mà bảng mã cũ không chứa được tự chuyển sang Windows-1258 khi lưu.
    - Trình xem PDF nhẹ, nhanh, giao diện phổ thông, có ký số PDF (thiết kế chủ dự án duyệt trước). *Đã làm (chờ chủ dự án duyệt ảnh):* HST PDF mở PDF 50/300 trang trong ~0,1 s (Draw 3–17 s), tìm, chép, in, ký số bằng USB Token có khung chữ ký, lưu bản sao. Còn: kiểm Windows/macOS. [Báo cáo](../plans/reports/pdf-viewer-261104-architecture-decision.md).
    - Ô banner quảng cáo giải pháp HASON TECH, luân phiên 10 giây, bên phải ngang notebookbar (thiết kế chủ dự án duyệt trước). Artwork 6 giải pháp + feed ký riêng/cache/UNO đã có: [giao diện tích hợp](BANNERS.md), [preview](design/banners-preview.png). Widget C++ trong ribbon Writer/Sheets/Slides đã có (`hst-ribbon-banner.patch`, [ghi chú triển khai](BANNERS.md#ribbon-widget), `tests/runtime/check-ribbon-banner.py`). Còn kiểm tra trên Windows/macOS (HiDPI, trình đọc màn hình).
- **v1.0.0:** chuyển repo sang tổ chức `hasontech` trước bản chính thức.
- **v1.0.5 (chủ dự án 2026-12-01, chốt 2026-12-02):** giao diện mặc định là **sáng** cho mọi người, kể cả người đã chọn Tối (thay ghi chú cũ "người đã tự chọn Tối không bị ép đổi"). *Đã làm (nhánh `feat/light-default-1.0.5`, chờ duyệt):* hồ sơ mới mặc định Sáng; lần chạy đầu của 1.0.5 đặt mọi hồ sơ (Tự động, Tối, Sáng) về Sáng một lần trước khi hiện cửa sổ nào; cờ `HstLightAppearanceApplied` trong hồ sơ giữ mọi lựa chọn sau đó (`hst-light-appearance-default.patch`, `tests/unit/test_light_appearance_default.py`, `tests/runtime/check-light-appearance-default.py`). Người dùng chọn lại Tối bằng nút Giao diện ở thẻ Xem hoặc Công cụ ▸ Tùy chọn ▸ HST Office ▸ Diện mạo ([F1](../extensions/hst-vietnamese-tools/help/giao-dien.html#sang-toi), [nháp ghi chú phát hành](releases/v1.0.5-appearance-notes-draft.md)).

## Blockers và câu hỏi còn mở

- Môi trường: cấp Git/network/apt/Docker cho Claude; phiên lập kế hoạch có 53.5 GiB free, 18 GiB RAM available, Docker socket denied, `gh api` lỗi kết nối. Chỉ dọn cache ONLYOFFICE do dự án sở hữu khi cần; giữ ≥10 GiB.
- Mac: cần máy/OS/version/gesture/tài liệu tái hiện và GUI permissions; Windows cần builder riêng. Linux không chứng minh Mac hết delay. Signing/notarization chưa được cấp.
- Pháp lý/nội dung: cần policy TDF đầy đủ, dictionary license, nguồn bảng mã và trạng thái hiệu lực NĐ30; không tự thay license owner đã chọn hay bundle font thiếu quyền.
- Release: chưa có artifact/CI run đo thật; không công bố PASS hoặc link tải giả. Không telemetry, cloud/login. Trình xem PDF nhẹ là yêu cầu của chủ dự án 2026-11-04 (thiết kế duyệt trước).
