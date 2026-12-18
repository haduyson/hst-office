/* Cấu hình DUY NHẤT cho bản phát hành phía giao diện.
 * URL GitHub chỉ nằm trong .htaccess; giữ nguyên các đường dẫn /tai/*.
 * HTML là bản dự phòng không JS của bản phát hành hiện tại.
 */
window.HST_OFFICE_CONFIG = {
  version: "1.1.1",
  releaseLabel: "Bản chính thức",
  tag: "v1.1.1",
  platforms: {
    /* Windows 10/11: bộ cài nhỏ của Microsoft Store (Microsoft ký số, không cảnh báo). */
    windows: { available: true, path: "/tai/windows-store", label: "Windows" },
    /* Bộ cài .msi riêng cho Windows 7: bật khi đã tải tệp *_Win7_x86-64.msi lên tai/<phiên bản>/. */
    "windows-7": { available: true, path: "/tai/windows-7", label: "Windows 7" },
    "macos-arm": { available: true, path: "/tai/macos-arm", label: "macOS Apple Silicon" },
    "macos-intel": { available: true, path: "/tai/macos-intel", label: "macOS Intel" },
    linux: { available: true, path: "/tai/linux", label: "Linux" },
    "linux-rpm": { available: true, path: "/tai/linux-rpm", label: "Linux (.rpm)" },
    "linux-appimage": { available: true, path: "/tai/linux-appimage", label: "Linux (AppImage)" }
  },
  checksum: { available: true, path: "/tai/sha256" },
  /* Trang sản phẩm trên các cửa hàng. Mac App Store: để "" thì ẩn nút; khi bản Mac
   * lên cửa hàng, dán URL dạng "https://apps.apple.com/vn/app/hst-office/id<số>" vào đây. */
  stores: {
    microsoftStore: "https://apps.microsoft.com/detail/9PNXXPB75WVF?hl=vi-VN&gl=VN",
    macAppStore: "https://apps.apple.com/vn/app/hst-office/id6844093504?platform=mac",
    /* Ứng dụng di động HST Office (cùng một ứng dụng cho PDF, Docs, Sheets, Slides). */
    googlePlay: "https://play.google.com/store/apps/details?id=vn.hasontech.office",
    appStore: "https://apps.apple.com/app/id6844093504"
  },
  linuxArchive: "HSTOffice_1.1.1_Linux_x86-64.deb"
};

/* Khi ra bản mới:
 * Đổi tag ở trên, cập nhật nhãn phiên bản trong index.html (bản dự phòng không JS).
 * Đổi tag trong các RewriteRule /tai/* của .htaccess và thay tệp tai/SHA256SUMS.
 * Không đổi /tai/windows-store, /tai/windows-7, /tai/windows, /tai/macos-arm, /tai/macos-intel, /tai/linux, /tai/linux-rpm, /tai/linux-appimage, /tai/sha256.
 */
