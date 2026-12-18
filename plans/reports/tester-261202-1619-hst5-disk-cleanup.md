# Dọn D:\hst-test trên HST5 (02/12/2026 16:19-16:21)

Chủ dự án duyệt dọn thư mục thử cũ. Trước khi xoá đã kiểm từng thư mục: không tệp nào sửa trong 48 giờ, không tiến trình nào chạy/giữ tệp từ D:\hst-test (chỉ có icacls của chính script remote), `KEEP-FOR-OWNER-DEMO.txt` không tồn tại, `console-lock.txt` có nhưng không dùng console và không dừng tiến trình nào. `build.lock` của D:\hst-build và D:\hst-build-s2 cũ từ 13/11, không liên quan thư mục xoá.

## Đã xoá (12 thư mục, mỗi cái xoá riêng bằng Remove-Item -Recurse, kiểm Test-Path = False)

| Thư mục | GB | 5 mục lớn nhất (MB) |
|---|---|---|
| batch02 | 1,88 | base 706, new 706, msi 484, logs 16, profiles 9 |
| mt-reg | 1,28 | o103 708, HSTOffice_1.0.3 msi 243, MathType-win-en-7.12.3.470.exe 43, b-many 16, f-one4 13 |
| coat | 1,00 | img 706, HSTOffice_1.0.3 msi 242, work125 31, work100 31, admin-install.log 8 |
| f103 | 1,00 | inst 706, HSTOffice_1.0.3 msi 242, out 61, inst.log 8, repo 4 |
| ribbon-custom | 0,96 | image 704, HSTOffice_1.0.3 msi 241, out 35, rt 2, menus.log 0 |
| features103 | 0,93 | admin 704, HSTOffice_1.0.3 msi 241, admin.log 8, d 4 |
| sc103 | 0,71 | v3 242, v4 242, HSTOffice_1.0.3 msi 242, rc 0 |
| updater-103 | 0,69 | msi 704 |
| popup | 0,51 | HSTOffice_1.0.3 msi 242, m006 241, hst-vietnamese-tools.oxt 11, test-extension.zip 11, test.zip 11 |
| msi-pkg | 0,49 | HSTOffice_1.0.4 msi 243, HSTOffice_1.0.3 msi 243, install-hst5.log 16 |
| mlauncher | 0,28 | HSTOffice_1.0.2 msi 239, install.log 16, install2.log 16, reinstall-102.log 9, uninstall.log 6 |
| misc-103 | 0,03 | tp 19, admin.log 8, runtime 3, rt.tgz 1, win-theme-probe.py 0 (nhánh feat/misc-1.0.3) |

## Giữ nguyên
rust-demo, sdv, sc-demo (theo chỉ định), cùng các thư mục nhỏ không nằm trong danh sách (coat-hover, hst-build-tools, pdfpreview, printspeed, ptsg, rtips, tex-toggle, check-mo-fresh.py). Không đụng gì ngoài D:\hst-test.

## Kết quả
D: trống 11,2 GiB -> 21,1 GiB (`build-queue.sh disk-report --host hst5 --refresh` lúc 16:21). Vẫn dưới ngưỡng 25 GB nhưng trên ngưỡng từ chối 17 GB của hàng đợi. Muốn lên 25 GB cần thêm ~4 GB: ứng viên là rust-demo (8,64 GB) nếu chủ dự án cho phép.

Câu hỏi còn lại: có cho dọn rust-demo hoặc các thư mục nhỏ còn lại không.
