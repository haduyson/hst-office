# Windows: soffice.bin chết ngay ở lần chạy đầu với hồ sơ mới (wininfra-103)

Cập nhật: 19/11/2026 23:53 (Asia/Saigon). Người thực hiện: wininfra-103.

## Kết luận
- **Không có lỗi build.** Giả thuyết "header officecfg cũ do build tăng dần trên slot hst4" bị bác bỏ.
- Nguyên nhân: **harness đo thời gian trên HST5/HST1 làm rò biến môi trường.** Driver chạy dưới
  `C:\hst-test\ribbon103\img\program\python.exe` (image 002e). Trình bao python.exe của LibreOffice đặt
  `URE_BOOTSTRAP`, `UNO_PATH`, `PYTHONHOME`, `PYTHONPATH` và thêm img\program vào `PATH`. Driver khởi chạy soffice.exe
  của image khác mà không lọc môi trường, nên soffice.bin của ce92/f02c bootstrap bằng `fundamental.ini` của 002e và
  nạp `mergedlo.dll` của 002e vào cùng tiến trình. Kết quả là một tiến trình trộn hai bản build, ném ngoại lệ C++.
- 002e "đạt" vì URE_BOOTSTRAP bị rò trỏ về chính nó. Vì vậy f02c (mã nguồn cũ hơn 002e) cũng "hỏng":
  mọi image khác `img` đều hỏng trong harness đó, bất kể commit.

## Bằng chứng (dump WER trên HST5, đọc bằng gói python `minidump` trên server)
| Dump | Image | URE_BOOTSTRAP trong khối môi trường | mergedlo.dll đã nạp |
|---|---|---|---|
| soffice.bin.3628.dmp | img-ce92 | `vnd.sun.star.pathname:C:\hst-test\ribbon103\img\program\fundamental.ini` | img-ce92 (module #27) + **img** (#105, nạp sau cùng) |
| soffice.bin.8676.dmp | img-ce92 | như trên | img-ce92 (#7) + **img** (#105) |
| soffice.bin.30172.dmp | img-f02c | như trên | img-f02c (#7) + **img** (#105) |

- Khối môi trường còn có `UNO_PATH=...\img\program\`, `PYTHONHOME`/`PYTHONPATH` của img và
  `PATH=...\img-ce92\program;C:\hst-test\ribbon103\img\program\;...`.
- Luồng crash: RIP tại `KERNELBASE.dll+0xc569a` (RaiseException, khớp Application Error 1000 mã 0). Nó được gọi
  từ `img-ce92/sal3.dll+0x4822a` ← `img-ce92/mergedlo.dll`, và trên ngăn xếp có khung của `img/mergedlo.dll`.
- Xác nhận ngược (ribbon-103, 19/11 ~23:00): sau khi driver bỏ 5 biến trên, 002e, ce92, f02c, fb9d, cff7 (và 002e
  đặt ở đường dẫn cũ của ce92) đều khởi động bình thường trên HST1 và HST5. Mỗi image chạy 3 lần; cửa sổ và cổng UNO
  có trong 3–8 giây, chỉ có một lần khởi động lại bình thường của lần chạy đầu.

## Builder: lỗ hổng header officecfg trên Windows (chỉ ghi việc cần làm sau)
- Build gói MSI (`hst4-build.ps1` → `trial-build.sh --build`) chạy `make` đầy đủ.
  `gb_LinkTarget__use_custom_headers` (`solenv/gbuild/LinkTarget.mk:2000`) đặt `officecfg/registry` làm điều kiện
  order-only cho headers target của sfx2/svx/vcl, và file .d buộc biên dịch lại khi header đổi. Vì vậy MSI không
  bị ảnh hưởng.
- Nhánh `-Modules` (`scripts/windows/hst4-make-targets.sh`, chỉ tạo overlay TEST ONLY) chưa remake officecfg trước
  như bản sửa Linux b047ca62. Việc sau 1.0.3: thêm `officecfg.build` vào lệnh make đầu tiên của script đó.
  Theo quyết định của S0, không đổi builder đêm nay.

## MSI 1.0.3 cuối: xác minh trên máy thật
- Job **q261119-225231-2846**, commit 582a7e917e (rc/1.0.3 cuối, theo integrator-103), slot hst4, xong lúc 23:49.
  `HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi`, sha256 bắt đầu bằng `f9f1558c41967f01` (khớp SHA256SUMS).
  176 exe/dll mang FileVersion 1.0.3.10000. (Job d39a ở e03e0ba4 đã bị hủy và thay bằng job này.)
- HST1 (máy sạch), giữ khóa console 23:50–23:53. Cài admin image `msiexec /a`. Chạy lần đầu với hồ sơ mới
  (`-env:UserInstallation` riêng, `--norestore`, `--accept=socket`) trong phiên console, với môi trường đã lọc
  (không có URE_BOOTSTRAP/UNO_PATH/PYTHON*, không có đường dẫn hst-test trong PATH). Đạt cả 3 lần:
  | Lần | Cổng UNO | Cửa sổ "HST Office" |
  |---|---|---|
  | 1 | 4,5 s | 4,1 s |
  | 2 | 4,3 s | 4,3 s |
  | 3 | 4,7 s | 4,2 s |
  Không có Application Error 1000 nào. Đã dừng tiến trình của mình, xóa `C:\hst-test\w103` và nhả khóa.
  (Một lượt đo trước đó đã tính cả cửa sổ splash không có tiêu đề, nên được đo lại với điều kiện cửa sổ có tiêu đề.)

## Ghi chú 20/11
- rc/1.0.3 cuối đã đổi thành b1b94421 (integrator-103). MSI Windows mới là q261120-093429-a902 (hst4), thay cho 2846.
  Lần xác minh 3/3 trên HST1 ở trên chỉ áp dụng cho 2846.
- a902 (sha256 d08494070ee11fbc…, khớp SHA256SUMS): chạy trên **HST5** lúc 20/11 12:19–12:22, vì phiên console của
  HST1 là U2U-SEO1\Admin, không phải kiemtra. Giữ khóa console, dùng hồ sơ mới và môi trường đã lọc, như với 2846.
  Đạt cả 3 lần, không có Application Error. Đã xóa C:\hst-test\w103 và nhả khóa.
  | Lần | Cổng UNO | Cửa sổ "HST Office" |
  |---|---|---|
  | 1 | 8,3 s | 8,3 s |
  | 2 | 3,9 s | 3,9 s |
  | 3 | 4,0 s | 3,6 s |

## Phòng ngừa
- Driver/harness khởi chạy soffice.exe phải truyền môi trường đã lọc. Nên kiểm tra thêm: từ chối chạy khi
  URE_BOOTSTRAP/UNO_PATH trỏ ra ngoài image đang thử (ribbon-103 đã sửa driver của mình).
- Khi phân tích crash Windows: liệt kê module trong dump trước; có hai bản `mergedlo.dll` nghĩa là tiến trình
  trộn hai bản build.

Status: DONE
Summary: Crash lần chạy đầu là do harness rò biến môi trường (URE_BOOTSTRAP của image 002e), không phải lỗi build. MSI cuối q261119-225231-2846 (582a7e91) khởi động sạch 3/3 lần trên HST1 trong khoảng 4–5 giây.
Concerns/Blockers: Lỗ hổng officecfg ở nhánh -Modules của Windows (chỉ dùng cho overlay test) để lại làm việc sau 1.0.3. Các số liệu đo thời gian khởi động trước đó của ribbon-103 trên HST1/HST5 đều bị ảnh hưởng, cần đo lại.
