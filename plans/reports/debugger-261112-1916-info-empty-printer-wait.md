# HST4: empty File ▸ Info panel and "Waiting for printer connection" dialog (trial of main 24696ac)

## Outcome

1. **The empty Info panel is an HST layout bug in the File panel, and it is not caused by the new button or by the profile.** I reproduced it with the CI Linux build of 24696ac (gen plugin under Xvfb). Every page except Home is blank: Mới, Mở, Thông tin and Lưu thành. Info stays blank when the "Phiên bản trước" button is hidden in the .ui, and also when the Info page is visible from the start. Cause: the panel is a weld::Popover. On Windows, macOS and gen it is a floating popup (SalInstancePopover) that lays out its content only when it pops up, on Home. `ShowPage` only toggles which page box is visible, so a page shown later never gets laid out. The popover came from `hst-file-dropdown.patch` (series line 151, already in 1.0.1). Since 1.0.1 the only backstage change is `hst-backstage-previous-versions.patch`, so 1.0.1 very likely has the same blank pages. That last point is inferred; I did not run a 1.0.1 build.
2. **"Waiting for printer connection... Please wait for printer connection or cancel connection" is a Windows dialog.** The text is a resource in `C:\Windows\System32\en-US\winspool.drv.mui`. It is not in LibreOffice 26.8.1.1 or its translations, not in our patches or extension, and not in WPS or UltraViewer. winspool shows it inside soffice.bin when LibreOffice calls the default printer and the printer does not answer.
   - Admin's default printer is "Brother DCP-B7640DW Printer". It uses a WSD port and the Microsoft IPP Class Driver at 192.168.1.207, which is unreachable (no answer on TCP 80, 631 or 443, no ping). kiemtra's default is "Microsoft Print to PDF", which is why the tester never saw the dialog.
   - Trigger: upstream code in the DOCX import opens the default printer on every DOCX load. `SectionPropertyMap::ApplyPaperSource` (sw/source/writerfilter/dmapper/PropertyMap.cxx, called unconditionally from `CloseSectionGroup`) sets `PrinterPaperTray`, and that setter calls `getPrinter(true)`. That leads to OpenPrinter, DocumentProperties and CreateIC on the default printer.
   - No HST patch touches this path, so 1.0.1 behaves the same. It has nothing to do with duplex: "In hai mặt" only changes the page style.

## Evidence (HST4, read-only, 19:18–19:40)

- **Processes:** soffice.bin 4220 (Admin, session 1, started 19:14:31 with the tester-profile command line) has these loaded: `WINSPOOL.DRV`, `PrintConfig.dll` and `Print.PrintSupport.Source.dll` (the v4/IPP driver configuration), and `mxdwdrv.dll` (the v4 driver DLL that CreateIC loads). So LibreOffice did open the printer driver in this session. Admin's other HST instance (2480, default profile, 18:06) has the same printer DLLs loaded.
- **Printers:** `Get-Printer` and Win32_Printer list three printers: OneNote, Print to PDF and Brother. All three report Normal, none is WorkOffline, and all are OneSided. The per-user defaults come from `HKU\<sid>\...\Windows\Device`: Admin = Brother, kiemtra = Print to PDF.
- **Print logs:** PrintService Admin and Operational have no events today (the Operational channel is disabled). Application and System logs have no print or soffice errors after 18:00.
- **Dialog owner:** I could not list windows across sessions from SSH, and I did not use the `ui` verb. That winspool.drv owns the text and that 4220 has the printer DLLs loaded is enough to tie the dialog to soffice.bin.
- **Profile `C:\hst-test\tester-profile`:** I ruled out ACLs and extension registration as causes.
  - ACLs: Admin has Modify (inherited) and Authenticated Users has Modify. Files are owned by BUILTIN\Administrators because kiemtra ran elevated.
  - Admin's run wrote to the profile successfully: `registrymodifications.xcu` (19:21:12), `user/hst-office/hst-office.log` (session start 12:14:33Z, version 1.0.1 build 10000), the extension sync under `user/extensions/*` (19:14:32), `hst-banners/impressions.json` (19:20:43), the `.lock` (User=Admin) and a cache of Python bytecode. So the extension runs and the profile is writable.
  - The install contains both buttons: `share\config\soffice.cfg\sfx\ui\hstbackstage.ui` has `infoversions` and `infousbtoken`. The MSI was installed at 16:23 (1.0.1.10000).
- **The documents:** all DOCX files in `D:\hst-test\docs` (written by HSTOffice/1.0.1) have no `w:paperSrc` and no `usePrinterMetrics`. So the printer is opened even when the document never asks for a tray.
- **Linux reproduction:** screenshots are in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/hst4diag/linux/`:
  - `shot-home.png` (Home is fine)
  - `shot-info.png`, `shot-open.png`, `shot-saveas.png`, `shot-new-tab.png` (blank)
  - `shot-A-hidden.png` (new button hidden, still blank)
  - `shot-B.png` (Info visible from the start, still blank)
  - `shot-home2.png` (back to Home, fine)

## Timeline (Asia/Saigon)

| Time | Event |
|---|---|
| 16:23 | Trial MSI installed |
| 18:10 | kiemtra creates the tester-profile headless (default printer Print to PDF) |
| 18:42 | Tester's last session; it was not closed |
| 19:12:31 | Owner runs the command from cmd |
| 19:12:59 | First query box (querybox.png enters the cache) |
| 19:13:29–36 | File panel opened |
| 19:14:29 | Office exits |
| 19:14:31 | Relaunch: pid 4220 |
| 19:21 | Configuration flushed; the office is alive (CPU 2 s, idle) |

## Fixes (prototypes, not pushed, not compiled)

| Branch (worktree) | Patch | Series line to append |
|---|---|---|
| `fix/backstage-info-empty` (/home/wt-bs-info-empty, 398ec9c) | `hst-backstage-page-relayout.patch`: after a page switch while the panel is open, `ShowPage` calls `m_xPopover->resize_to_request()` (except on GTK) | `hst-backstage-page-relayout.patch` |
| `fix/no-printer-wait-on-open` (/home/wt-no-printer-wait, cff2b0a) | `hst-docx-import-no-printer.patch`: `ApplyPaperSource` returns when both trays are 0 (no `w:paperSrc`), so the tray stays "from printer settings" | `hst-docx-import-no-printer.patch` |

Both patches dry-run cleanly on top of the full 264-patch series. They touch different files, so they do not depend on each other.

Risks:
- **Relayout:** I proved the cause on the gen plugin and the fix by reading the code (`resize_to_request` leads to `setOptimalLayoutSize`, which leads to `setPosSizeOnContainee`), but I could not build it here. Verify with the Linux deb of the fix branch using my reproducer (`cycle.sh` and `drive.py` in the linux folder above), then on Windows. If the popover jumps or resizes, use the panel's fixed size request (it is already constant).
- **DOCX:** a document with an explicit non-zero tray still opens the printer, which is correct. With no `paperSrc`, upstream already did nothing on a printer without a matching bin, so the layout does not change. Other ways to the printer remain (printing, the Page Style dialog, Calc and Impress printer metrics). Worth sending upstream.

Other options I considered and do not recommend:
- `SAL_DISABLE_DEFAULTPRINTER` would also break printing.
- Moving printer creation off the main thread is a large change.
- winspool has no flag to suppress this dialog.

## Recurrence prevention

- Add a test that opens each File panel page under gen and Windows and checks that its widgets have a size. The Info patch shipped with "GUI check pending".
- In the Windows smoke test, add a check that opening a DOCX loads no `PrintConfig.dll` or `mxdwdrv.dll` (module list of soffice.bin).
- When a tester profile is set up, record the session user's default printer, because headless and console users differ.

## Workaround for the owner (Vietnamese)

- Hộp thoại "Waiting for printer connection…": đây là thông báo của Windows vì máy in mặc định của tài khoản Admin (Brother DCP-B7640DW, 192.168.1.207) đang tắt/không kết nối được, không phải lỗi HST. Bấm **Cancel** — tài liệu vẫn mở bình thường. Muốn hết hẳn: bật máy in Brother, hoặc vào Cài đặt ▸ Bluetooth & thiết bị ▸ Máy in & máy quét, tắt "Để Windows quản lý máy in mặc định" và đặt "Microsoft Print to PDF" làm mặc định (đổi lại khi cần in).
- Bảng Tệp tin ▸ Thông tin trống: lỗi giao diện của bản thử (mọi trang trừ Trang chủ đều trống), không do hồ sơ. Để tiếp tục kiểm thử Khôi phục ngay: gõ **"khôi phục"** hoặc **"phiên bản trước"** vào ô **Tìm tính năng… (Alt+Q)** trên ribbon rồi chọn "Phiên bản trước"; hoặc bật thanh menu cổ điển và dùng Tệp tin ▸ Phiên bản trước.

## Cleanup

- I stopped my own office and Xvfb (:87), restored the .ui copy I had edited in my extracted build, and deleted my partial gh downloads.
- On HST4, the only thing my probes wrote was the scripts under `C:\hst-test\ps`.
- Not touched: the owner's processes, the owner's windows, any printer, any settings.

## Unresolved questions

1. Does Windows 1.0.1 also show blank pages? Inferred yes, because the same popover code is in 1.0.1. Confirm with a 1.0.1 machine.
2. Did the owner see the printer dialog in both launches (19:12 and 19:14)? The evidence only proves that 4220 opened the driver.
3. Should the DOCX paper-source fix go upstream (Gerrit)? It is general LibreOffice behaviour.
