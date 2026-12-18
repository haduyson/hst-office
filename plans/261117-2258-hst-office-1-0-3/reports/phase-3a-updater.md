# Pha 3A — Cập nhật (#5, #15, #16, thông báo bản mới)

Nhánh `fix/updater-1.0.3` (worktree `/home/wt-103-updater`, HEAD 8c51fda7, đã push), scratch `/data/hst-agents/updater-103/`.
Cập nhật: 18/11 13:20. Chỉ sửa Python của phần mở rộng, công cụ thử và bộ sinh manifest. Không có bản vá lõi.

## Nguyên nhân gốc (đã chứng minh bằng chạy thật)

Lỗi chung của 1.0.1 và 1.0.2 trên cả 3 hệ điều hành: nếu **có hộp thoại modal đang mở ở một cửa sổ** (hay gặp nhất là
"HST Office chào đón bạn") thì `Desktop.terminate()` thất bại ngay (`SfxViewShell::PrepareClose` trả false khi khung
đang ở chế độ modal). Trình cập nhật bị dừng, một số cửa sổ đã đóng, không cài gì, không mở lại và không báo gì. Đây
chính là triệu chứng #15 và #16.

#5: đúng cờ DETACHED_PROCESS (powershell không có console thì thoát mã 0 mà không chạy `-File`). Lỗi này chỉ có ở máy
khách 1.0.0-beta.4 đến 1.0.1, nên bản mới không sửa được. Cách xử lý là sửa feed (mục Feed).
#15: phần macOS của 1.0.1 và 1.0.2 giống nhau. Helper mac chạy được; lỗi nằm ở bước thoát bị hộp modal chặn.
#16: helper cả 3 hệ điều hành đều mở lại được. Office không mở lại vì helper đã bị dừng, hoặc (Windows 1.0.1) helper
không bao giờ chạy.

## Sửa

- `update_install.install()`: đóng các hộp modal còn mở của phần mở rộng (`dialog_registry.OPEN`, gồm hộp chào mừng),
  đợi chúng ra khỏi vòng modal (có giới hạn), rồi mới thoát. Nếu office vẫn không đóng được thì báo "chưa đóng được nên
  chưa cập nhật" kèm **Thử lại** / **Để sau**, không còn im lặng.
- `update_resume.py` (mới): trước khi thoát ghi `update-pending.json` (from, to, thời điểm, URL tài liệu đang mở). Lần
  khởi động sau thì **mở lại đúng các tài liệu**, kèm thanh "Đã cập nhật lên HST Office X.". Nếu helper không cài gì
  (sau 40 phút) thì báo một lần kèm Tải về. Bản ghi cũ hơn 24 giờ thì bỏ.
- Cửa sổ bật lên báo bản mới (`update_popup.py`, `dialog_modeless.py`): modeless, có 3 nút [Cập nhật ngay] (hoặc [Tải
  về]), [Để sau], [Bỏ qua phiên bản này]. Nhắc tối đa 1 lần/ngày cho mỗi phiên bản. Đợi khi còn hộp modal hoặc tài liệu
  đang tải; không có cửa sổ thì dùng thanh thông tin.
- **macOS, cần mật khẩu (mới, de9317d5):** khi bundle hoặc thư mục chứa nó không ghi được (cùng phép kiểm
  `writable_target` của helper), câu hỏi trở thành: "Đã tải xong HST Office X. Sau khi HST Office đóng, máy Mac sẽ hỏi
  mật khẩu quản trị để thay ứng dụng: hãy nhập mật khẩu, nếu bỏ qua thì bản cập nhật không được cài. Đóng HST Office để
  cập nhật?" (có bản en). Unit: `test_update_install_mac_password.py`.
- `generate-update-manifest.py`: `latest-2.json` không còn bộ cài Windows (`LEGACY_NO_INSTALL`). `latest-3.json` giữ
  nguyên.
- Công cụ thử: `init_profile` (driver Windows/Linux và probe mac) chạy thêm một lần `--convert-to` để kết thúc bước đồng
  bộ phần mở rộng trước khi ghi `Welcome/Shown`. Theo kết quả của worker core-bugs, lần trước hộp chào mừng hiện là do
  công cụ thử, **không phải lỗi sản phẩm**. Nhận xét liên quan #12 trong báo cáo cũ đã bỏ.
- Giới hạn 199 dòng: đã tách `dialog_registry.py`, `dialog_modeless.py`, `update_install_ui.py`,
  `test_update_install_quit.py`, `update-e2e-probe-macro.py`. `ci-quality`: còn 1 lỗi là `test_update_installer.py`
  (493 dòng từ trước, chỉ đổi 4 dòng). Tệp này không tách vì dễ xung đột.
- Commit: 7ffae040, 05544835, de9317d5 (sửa); f5098544, f7ff05ab, 16f068cc, 22eb84be (công cụ thử); 25f39d9b (nháp
  ghi chú). Các cặp commit/revert "ci: … on this branch's pushes" chỉ là trigger tạm cho probe mac; đã gỡ.

## Feed `latest-2.json` (phương án 1a)

Bản `latest-2.json` không có bộ cài Windows (sha256 58d7f6ac…, ký bằng khóa cập nhật, `--verify` PASS) đã được kiểm bằng
code máy khách 1.0.1 và 1.0.2, và **đã được deploy** (19/11: feed live có đúng sha256 này). Tệp gốc nằm ở
`/data/hst-agents/updater-103/feed/`. Nháp ghi chú phát hành: `docs/releases/v1.0.3-update-notes-draft.md`.

## Thử nghiệm E2E (dispatch `org.hst.office.update:Install` trên tài liệu trong office đã cài thật)

| Kịch bản | Kết quả |
|---|---|
| macOS 1.0.1 → 1.0.2, hộp chào mừng mở (CI 44211636456) | `terminate()`=False, không cài (lỗi gốc) |
| macOS 1.0.1 → 1.0.2, đã đóng hộp chào mừng | thay bundle, tự mở lại |
| **macOS dmg nhánh (CI 44212432755, 681d7eb7), hộp chào mừng để mở** → 1.0.2 (CI 44234153376) | thoát sau 3 s, thay bundle (inode đổi), helper "Relaunching", office mới chạy: PASS |
| macOS 1.0.2 + code nhánh (de9317d5), bundle của user (CI 44229601431) | thoát, thay bundle, mở lại: PASS; câu hỏi không nhắc mật khẩu |
| macOS 1.0.2 + code nhánh, bundle thuộc root (CI 44229601431) | **câu hỏi có cảnh báo mật khẩu** (đúng văn bản ở trên); helper dừng ở "Requesting administrator privileges" (CI không có người nhập) |
| Linux .deb code nhánh, hộp chào mừng để mở (`e2e/deb-branch2`) | thoát, apt cài, mở lại, **mở lại tài liệu**, bản ghi đã dùng: PASS |
| Linux .deb code nhánh, profile đã settle, hộp chào mừng ẩn (`e2e/deb-branch3`) | PASS (cùng các kiểm như trên) |
| Linux AppImage 1.0.2 / .rpm 1.0.2 | AppImage PASS. rpm: thoát và mở lại OK; dnf hỏng do shim sudo trong container |
| HST5 1.0.1 → MSI nhánh (u1, UAC=0, đóng hộp chào mừng) | thoát (quit True), helper khởi chạy nhưng không có `update.log`, vẫn 1.0.1, không mở lại: xác nhận #5 |
| HST5 1.0.2 (code đóng gói) → MSI nhánh q261118-101420-a465 (u2, UAC=0) | UAC tự duyệt, msiexec mã 0, ProductCode đổi sang MSI nhánh, office mở lại. 1.0.2 chưa có resume nên không mở lại tài liệu |
| HST5 MSI nhánh → 1.0.2 (u3, UAC=0, **hộp chào mừng để mở**) | hộp tự đóng, thoát, msiexec mã 0, mở lại (bản 1.0.2 cũ không đọc bản ghi) |
| **HST5 MSI nhánh → MSI nhánh (u4, UAC=0, hộp chào mừng để mở)** | thoát, msiexec mã 0, mở lại, **cửa sổ "probe.rtf — HST Writer" mở lại**, bản ghi đã dùng: PASS |

- MSI nhánh q261118-101420-a465 (de9317d5, có `libffi-8.dll`); MSI cũ lỗi libffi đã bỏ (chỉ là đích của u1, không ảnh
  hưởng kết quả). Driver chết (EXIT 93) khi MSI thay Python của office (u2, u3); bằng chứng lấy từ `update.log`,
  ProductCode và phiên console (`/data/hst-agents/updater-103/win/u*.console`).
- UAC HST5: 0x5 → 0x0 (10:10–10:30, 12:09–13:15) → trả lại 0x5 (đã đọc lại). Đã giữ và xóa console lock; không đụng USB token.
- Unit: toàn bộ `tests/unit` OK (2500 test, 14 skip). `check-workflows`, shellcheck và
  `check-extensions` sạch.

## Đợt 2 (19/11)

HEAD `1b3990d7` (merge lo `e35b1353` lúc 15:30, fuzz 0: 451 patch, unit OK), đã push. Train `train/1.0.3-006` (9701b457): **passed** (Linux + Windows, 6 test). Đã merge `origin/feat/lo-26.8.3.1` (5c696fa9, không rebase)
rồi `origin/fix/user-reports-1.0.3` (ca9cf3d7). Xung đột duy nhất là `series` (cuối tệp): giữ cả hai, dòng base trước.
Series áp được fuzz 0 lên cây pristine 26.8.3.1, kèm .po lấy từ tarball translations: 451 patch.

**Xung đột với user-reports: cách giải (nằm trên fix/updater-1.0.3, sau khi merge user-reports):**
- Về text thì không xung đột. Lỗi là về ngữ nghĩa: pop-up (`update_popup.notify`) hiện bản mới mà không gọi
  `update_handler.set_available()`. Vì vậy mục "Cập nhật HST Office" trong bảng Tệp và chấm trên thẻ Tệp không biết có
  bản mới; chỉ thanh thông tin và hộp Kiểm tra mới báo. Thêm nữa, "Bỏ qua phiên bản này" không gỡ chấm.
- Sửa (`9701b457`): `update_popup.notify` gọi `set_available(release)`. Thêm hàm chung `update_handler.skip_release()`
  (lưu SkippedVersion và `set_available(None)`), dùng ở 3 nơi: pop-up, thanh thông tin (`:Skip`), hộp Kiểm tra.
  "Để sau" giữ chấm. Nút pop-up tách thành `update_popup.run_action()` để test được.
- user-reports đã là tổ tiên của nhánh này, nên merge user-reports trước hay sau đều sạch. Lưu ý: nếu user-reports tự
  merge base thì phải giải `series` theo cùng thứ tự (base trước).
- Red/green: 6 test mới (`test_update_popup` Buttons/Notify, `test_update_handler` skip/check dialog) đỏ trước khi sửa,
  xanh sau khi sửa. Toàn bộ `tests/unit`: 2516 OK (14 skip). `check-extensions` PASS.

**Pop-up bản mới: bằng chứng runtime.** Feed giả local (127.0.0.1, ký bằng khóa thật qua script; không đụng feed live):
- Linux (Xvfb :143, .deb train-004 bung ra + gói test của nhánh), `tests/runtime/check-update-popup.py`: **17/17 PASS**.
  Pop-up hiện sau khi cửa sổ sẵn sàng; cửa sổ tài liệu vẫn enabled; gõ phím thật (XTEST) vào được tài liệu khi pop-up
  đang mở; "Để sau" lưu `update-reminder.json`, lần khởi động sau cùng ngày chỉ hiện thanh thông tin; bản mới hơn
  (1.0.9) hiện ngay; "Bỏ qua phiên bản này" lưu SkippedVersion, lần sau không hiện gì (vẫn có request); AutoCheck tắt
  thì không có request; chính sách quản trị (oxt) khóa AutoCheck và không có request. Ảnh:
  `/data/hst-agents/updater-103/popup/run2/shots/`. Chạy lại trên .deb **train-006 thật của nhánh**: 17/17. Probe thêm: khởi động ở Start Center thì pop-up hiện trên Start
  Center và vẫn còn khi mở tài liệu.
- Lỗi harness phát hiện được: `runuser` đặt lại HOME=/home/hstbuild (không ghi được) nên tệp nhắc không ghi được.
  Đã truyền HOME/XDG_CACHE_HOME qua `env`. Đây không phải lỗi sản phẩm (khi cache không ghi được thì pop-up hiện lại
  ở lần kiểm sau, đúng thiết kế).
- Windows HST5 (MSI train-006, image quản trị, feed giả local): **pop-up hoạt động; các lỗi trước đây là lỗi harness.**
  - Probe chế độ đóng hộp thoại chào mừng (15:04, `/data/hst-agents/updater-103/popup/win5/welcome.json`): chào mừng
    mở ở t=14, đóng ở t=20, **"Cập nhật HST Office" hiện ở t=22**. Trả lời câu hỏi của S0: ở lần khởi động đầu thật,
    pop-up hiện ngay sau khi người dùng đóng hộp thoại chào mừng, trong cùng phiên. Đúng với mã: `startup_prompts.run`
    chỉ hiện tối đa một modal rồi mới chạy kiểm cập nhật; `notify()` thử lại mỗi 2 s khi `dialog_registry.OPEN` còn.
  - Lý do các lần trước không thấy pop-up: hộp thoại chào mừng mở suốt (probe 13:57 và 14:58: 295 s; frame nào cũng có
    controller, không action lock; log không có cảnh báo cập nhật), nên pop-up chờ đúng thiết kế. Giá trị seed
    `Welcome/Shown=true` bị mất: lần khởi động `--terminate_after_init` không ghi `extensions/bundled/lastsynchronized`,
    nên lần sau đồng bộ lại extension và bỏ mọi giá trị seed cho schema HST. Đã chứng minh bằng chạy headless qua SSH.
    Harness Linux đã xử lý việc này (`settle_extensions`), harness Windows thì chưa.
  - Sửa harness (chỉ test, `7cd42426`, trước đó là `13a1444e`/`e6170687`): `init_profile` chạy headless `--convert-to`
    tới khi có marker và `.lock` đã mất. Kiểm headless trên HST5: sau khi seed và khởi động thêm một lần, `Shown` và
    `DefaultApps/Ask` vẫn giữ (trước khi sửa thì bị mất). JSON của probe in dạng ASCII (`9045dfc5`).
  - Lần 15:08: kiểm chính sách **3/3 PASS** (0 request tự động, không có pop-up). Drive chính chạy trước khi có
    `7cd42426` nên vẫn vướng hộp thoại chào mừng.
  - **Lần 15:39 (sau sửa, 8 phút): pha 1 PASS 4/4**: pop-up hiện sau kiểm khi khởi động; cửa sổ tài liệu vẫn enabled; gõ
    phím vào được tài liệu khi pop-up đang mở; không có infobar trùng (`/data/hst-agents/updater-103/popup/win7/`).
    **rc 002e (ribbon-103 chạy 23:31): 13/13 PASS** cả Để sau, Bỏ qua, AutoCheck tắt (`.../popup-002e/report-pass.json/`),
    sau 3 sửa harness: phím thật thay a11y (`a81c1e3c`), console cp1252 (`2bbd22d6`), hỏi lưu/soffice.bin sót (`a5f0011b`).

**Runtime update khác** (instdir train-004 + gói test của nhánh; so với base bằng cùng script của base):
- `check-update-lock` 16/16, `check-update-policy` 0 lỗi (mọi template), `check-update-outcome` 13/13,
  `check-update-install` 17/17 (một lần có lỗi click chập chờn ở bước đầu; chạy lại đạt).
- `check-update-install`/`-outcome` hỏng **cả trên base** vì harness: (1) tên `latest.json` buộc schema 1 khi ký, nên ký
  `test-manifest.json` rồi phục vụ dưới tên `/latest.json`; (2) pop-up khởi động trùng tiêu đề với câu hỏi cài đặt,
  nên đặt `LastCheck`=bây giờ (thay đổi hành vi mong muốn của nhánh này; harness đã cập nhật).
- `check-update-notify` 10/11 và `check-update-install-id` 21/22: lỗi **giống hệt trên base** (cùng tên, cùng kiểu
  assert). notify: manifest test chỉ có kênh beta 1.0.0, máy cài 1.0.3 stable nên kiểm tự động không báo; install-id:
  "unticked + OK stores SendInstallId=false". Đây là lỗi harness có từ trước, chưa sửa.

**Bộ sinh manifest 1.0.3** (chỉ chạy trong scratch `/data/hst-agents/updater-103/manifest-103/`, KHÔNG ký, KHÔNG deploy):
- Feed live `latest-2.json` = sha256 58d7f6ac…, đúng bản đã chuẩn bị nên đã được deploy.
- Sinh từ tài sản train-004 với `--tag v1.0.3`. Đọc bằng `update_logic.parse_manifest` + `select_update`:
  1.0.1 và 1.0.2 đều thấy 1.0.3 trong cả 3 tệp. `latest-2.json` chỉ có bộ cài linux (không có windows, đúng thiết kế);
  `latest-3.json` có linux, linux-rpm, linux-appimage, windows. Kênh beta giữ nguyên. Chưa có dmg (macOS build ở RC).

**Việc thêm (S0): kiểm chữ ký banner lúc khởi động.** Đo trên Linux (.deb train-006, hook đo tạm trong bản copy instdir):
mọi lần kiểm chữ ký đều chạy trên luồng `hst-banner-feed`, KHÔNG chạy trên luồng chính. Luồng chính chỉ chạy
`BannerFeed.__init__` 39–65 ms. Profile lạnh: `_refresh` 14,1 s wall nhưng chỉ 0,355 s CPU (thời gian là chờ tải mạng);
toàn bộ verify khoảng 60 ms CPU. Profile ấm: verify khoảng 35 ms. S0 chọn không sửa; nhánh rỗng đã xóa (chưa từng
push). Trace: `/data/hst-agents/banner-verify-103/before1/` (`trace.txt`, `cpu.json`).

**Nhánh C** (chỉ kiểm, không merge vì không xung đột): `feat/misc-1.0.3` và `feat/pdf-preview-1.0.3` merge sạch với lo
`e35b1353`; fuzz 0: 449 và 448 patch. Lần merge base trước (sáng 19/11): misc `3bbdc153`, pdf-preview `0d6ed09a`.

**Còn lại:** nút ribbon/backstage thuộc user-reports (có trong nhánh qua merge). rpm/dnf thật vẫn như đợt 1.
Status: DONE. Pop-up đúng trên Linux (17/17) và Windows rc 002e (13/13); runtime update xanh; fuzz 0; train-006 passed.
