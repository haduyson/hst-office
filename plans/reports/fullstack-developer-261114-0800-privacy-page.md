# Trang Quyền riêng tư — office.hasontech.vn

**Kết quả:** trang `/quyen-rieng-tu/` đã xong và đã đẩy lên nhánh. **Chưa deploy, chưa đẩy main.**

- Worktree: `/home/wt-privacy-page`
- Nhánh: `website/privacy-page`, tạo từ `origin/main` (be1fec1), đã đẩy lên `origin`
- Commit: `129879a feat(website): add HST Office privacy page`

## Thay đổi

- `quyen-rieng-tu/index.html` (mới): phần head lấy từ `diem-moi/` (gtag, font, `style.css?v=31`, `config.js?v=8`, `main.js?v=8`, og, JSON-LD WebPage + Breadcrumb), header/footer do `site_chrome` dựng.
  - Title: "Quyền riêng tư của HST Office – Dữ liệu ứng dụng gửi đi và cách tắt"
  - Có meta description; canonical là `https://office.hasontech.vn/quyen-rieng-tu/`
  - Nội dung lấy từ bản đã duyệt: tiêu đề, lead, dòng "Áp dụng cho… Cập nhật: 14/11/2026 · HASON TECH", mục 1–7 và "Thay đổi chính sách". Chỉ bỏ ghi chú xem trước viền đứt.
  - Đã so sánh tự động phần chữ (đã bỏ thẻ) với bản duyệt: **giống hệt**.
  - Định dạng chỉ dùng CSS sẵn có của site, **không sửa style.css** nên không phải tăng `?v=`.
    - Chữ dùng `.guide-body` (giống trang hướng dẫn); cột chữ dùng `.release-list`.
    - Các dòng "Tắt: …" dùng `.note`; dòng ngày cập nhật dùng `.release-meta`.
    - Thẻ `<b>` đổi thành `<strong>`.
- `scripts/site_chrome.py`: thêm "Quyền riêng tư" vào `FOOTER_NAV`, khóa `privacy`. Trên chính trang này, link có `aria-current`.
- `scripts/apply-chrome.py`: thêm trang mới, và giờ script làm mới khung của các trang `huong-dan/**/index.html` đang có (khóa `guide`).
  - **Không chạy lại `sync-help.py`**, để giữ nội dung hướng dẫn đang được ghim ở commit be1fec1 (giữ hướng dẫn DOCTIEN cho đến khi 1.0.2 phát hành).
  - Sau này chạy `sync-help.py` vẫn có link mới, vì script đó cũng dùng `site_chrome`.
- Đã chạy lại `apply-chrome.py`. Ở 27 trang cũ, diff chỉ là đúng một dòng `footer-nav`. Chạy lần hai: 28/28 trang "không đổi".
- `sitemap.xml`: thêm `https://office.hasontech.vn/quyen-rieng-tu/` (lastmod 2026-11-14), nằm ngoài vùng `<!-- huong-dan -->` nên `sync-help.py` không xóa mất. XML hợp lệ.

## Danh sách tệp cần deploy (đường dẫn so với gốc site `website/office.hasontech.vn/`)

```
quyen-rieng-tu/index.html        (mới — tạo thư mục quyen-rieng-tu/)
sitemap.xml
index.html
404.html
diem-moi/index.html
huong-dan/index.html
huong-dan/bang-tinh-co-ban/index.html
huong-dan/bang-tinh-cong-thuc/index.html
huong-dan/bang-tinh-csv/index.html
huong-dan/bang-tinh-dinh-dang/index.html
huong-dan/bat-dau/index.html
huong-dan/cap-nhat/index.html
huong-dan/chuyen-ma/index.html
huong-dan/dinh-dang-office/index.html
huong-dan/giao-dien/index.html
huong-dan/kiem-tra-chinh-ta/index.html
huong-dan/ky-so-usb-token/index.html
huong-dan/lam-viec-voi-pdf/index.html
huong-dan/lien-he/index.html
huong-dan/macro-vba/index.html
huong-dan/meo-hay/index.html
huong-dan/nd30/index.html
huong-dan/phan-mo-rong/index.html
huong-dan/phim-tat/index.html
huong-dan/tien-ich-tieng-viet/index.html
huong-dan/trinh-chieu/index.html
huong-dan/van-ban-bang-hinh/index.html
huong-dan/van-ban-soan-thao/index.html
huong-dan/van-ban-trang-in/index.html
```

Tổng cộng 29 tệp. Không đổi CSS, JS, ảnh hay `.htaccess`. Hai tệp `scripts/*.py` chỉ là công cụ trong repo, không cần tải lên.

## Kiểm tra

- Chạy `python3 -m http.server` tại 127.0.0.1:18431, đã tắt sau khi kiểm tra.
  - `/quyen-rieng-tu/` → 200
  - `/quyen-rieng-tu/?utm_source=hst-office&utm_medium=test` → 200
  - `sitemap.xml` và `style.css?v=31` → 200
- Footer có `<a href="/quyen-rieng-tu/">Quyền riêng tư</a>` trên `/`, `/huong-dan/bat-dau/`, `/diem-moi/` và `/404.html`.
- Chụp bằng Chromium headless, không có lỗi console hay request hỏng, không cuộn ngang (`scrollWidth` bằng chiều rộng màn hình):
  - Di động 390px: `/home/office/plans/reports/privacy-page/quyen-rieng-tu-mobile-390.png`
  - Desktop 1440px: `/home/office/plans/reports/privacy-page/quyen-rieng-tu-desktop-1440.png`
  - Ở bản chụp đầu, dòng ngày cập nhật bị chia cột trên di động. Đã sửa bằng một `<span>` bao ngoài, rồi chụp lại.

## Lưu ý khi deploy

- Bản duyệt ghi `office.hasontech.vn/quyen-rieng-tu`, không có dấu `/` cuối. Apache/LiteSpeed (DirectorySlash) sẽ tự 301 sang `/quyen-rieng-tu/`. Link trong ứng dụng nên dùng sẵn dạng có `/` để khỏi qua bước chuyển hướng.
- Sau khi deploy, nên kiểm tra trên site thật: `curl -I https://office.hasontech.vn/quyen-rieng-tu/` và link ở footer.

Status: DONE
Summary: Trang /quyen-rieng-tu/ (nội dung giữ nguyên bản duyệt), link footer trên mọi trang và mục sitemap đã nằm trong commit 129879a trên nhánh website/privacy-page (đã đẩy); đã kiểm tra trên máy với HTTP 200 và bản chụp di động/desktop.
Concerns: Không có lỗi chặn. Cần deploy đủ 29 tệp vì footer thay đổi trên mọi trang.
