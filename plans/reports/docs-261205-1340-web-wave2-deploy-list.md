# Danh sách triển khai web đợt 2: HST Office 1.0.5 thành bản hiện hành

Nguồn: nhánh `website/release-1.0.5` (đã đẩy lên origin), commit `4b2216a9917a837bfaf255d573fbeea775793db8`, tách từ `origin/main` a915fa84. Gốc web trong repo: `website/office.hasontech.vn/`. Mọi đường dẫn dưới đây tương đối với gốc web (cũng là gốc site trên máy chủ). Kích thước và SHA-256 tính trên worktree tại commit trên ngày 05/12/2026; trước khi chép, kiểm lại bằng `sha256sum` sau khi checkout đúng commit.

KHÔNG thuộc nhánh này: manifest `update/*` (24 tệp đã ký, `/data/hst-release/1.0.5/upd2/out/`), triển khai riêng ở bước cuối. `docs/releases/v1.0.5.md` có đổi trong nhánh nhưng không phải tệp web.

## Bước 1: bộ cài macOS Intel (TRƯỚC khi đổi .htaccess)

| Nguồn | Đích trên site | Kích thước (byte) | SHA-256 |
|---|---|---|---|
| `/data/hst-release/1.0.5/mac/HSTOffice_1.0.5_macOS_x86_64.dmg` | `tai/1.0.5/HSTOffice_1.0.5_macOS_x86_64.dmg` | 329446834 | `814f70ab695f016574db6e2dc289e1ea1b33067098054ec100a18e8e74a13332` |

Trùng với tệp trên GitHub release v1.0.5 (cùng kích thước) và dòng trong `tai/SHA256SUMS`. Kiểm sau khi chép: `curl -sI https://office.hasontech.vn/tai/1.0.5/HSTOffice_1.0.5_macOS_x86_64.dmg` phải ra 200, Content-Length 329446834 (lúc soạn: 404). Các bộ cài 1.0.5 khác đã có trên site (msi, arm64 dmg, deb, rpm, AppImage, AppImage.asc: 200, đúng kích thước).

## Bước 2: chuyển hướng tải, mã kiểm, cấu hình

| Tệp | Kích thước (byte) | SHA-256 |
|---|---|---|
| `.htaccess` | 5406 | `0d19bca76569236e6dff9ee9fe93e3281c0e6fd6a327a70fc53461318ab4f6e0` |
| `config.js` | 1324 | `bf9631141d489335204e5b5f23fd3fc4a44b65a980f7288e8feb1f7f2b2d3147` |
| `tai/SHA256SUMS` | 1017 | `42a52794513aaeda51542dc61a145e1d5eda36ecbd957c6e723bd73a775a6bb2` |

`tai/SHA256SUMS` cũng phục vụ ở `/tai/sha256` (RewriteRule trong `.htaccess`); nội dung trùng byte với `SHA256SUMS` của GitHub release v1.0.5 (10 dòng). Kiểm: 6 đường `/tai/windows|macos-arm|macos-intel|linux|linux-rpm|linux-appimage` trả 302 về `/tai/1.0.5/HSTOffice_1.0.5_…`; `/tai/sha256` trả 10 dòng 1.0.5. Lúc soạn, site đang chuyển hướng Windows/Linux/macOS arm sang 1.0.5 nhưng macOS Intel còn 1.0.4 và `config.js` còn 1.0.4.

## Bước 3: các trang

| Tệp | Kích thước (byte) | SHA-256 |
|---|---|---|
| `index.html` | 51679 | `c5cc97a3676202a6c2758fc0f7e1d629d2e31c158c53523f1d81e503acaa2337` |
| `diem-moi/index.html` | 107170 | `6edf019fead2d432bdb8026ba5dfe04dc69bbb6203bae48ac1349fd252ac121c` |
| `cai-dat/index.html` | 42946 | `1b65bc493901b8d13b0e9619aab4dd9376655de0a2b5ee213f00d825d86dd77f` |
| `cai-dat/go-loi/index.html` | 51507 | `7193b066551492934be1b926622f43776f8449b5ab6b10b39d9b9b0ffe3d4e86` |

## Bước 4: hướng dẫn và sitemap

| Tệp | Kích thước (byte) | SHA-256 |
|---|---|---|
| `huong-dan/bang-tinh-co-ban/index.html` | 25305 | `8e382c77a00fa4e13181cbddf4f4fef55d291b873f9aad52cb0cd406c5b295c5` |
| `huong-dan/bang-tinh-cong-thuc/index.html` | 21458 | `0b10c686e30012df73f19a175d89911cadecd54fc8114f4cbe3ec058b69aac06` |
| `huong-dan/bang-tinh-csv/index.html` | 20588 | `c27061954c95dcd86c6b8778502b790e663c6cbf89c5ceef034b2bc0744d5a32` |
| `huong-dan/bang-tinh-dinh-dang/index.html` | 21238 | `5ee081462467dd7c7843b10ecbcf8c57836fa398dbb532e7496ec850abd4205a` |
| `huong-dan/bang-tinh-in/index.html` | 23787 | `74a195923b1909090c9730af737feabeb5d80370c7b5c5c43ae6ee8d0950b560` |
| `huong-dan/bang-tinh-so-dang-van-ban/index.html` | 23781 | `cd5d5029a6336af4190994bd0cfbbee6fabd8213d300db483fb5050c942d2920` |
| `huong-dan/bat-dau/index.html` | 25027 | `a78861f4ac2bedd3e39d8685a4d5614d7e53e7564a64108de427952a62492c6f` |
| `huong-dan/cap-nhat/index.html` | 38081 | `74183ec47f20209c7cb8ab7a6fef39b0a196624d4fc123d8e324b239715a68b3` |
| `huong-dan/chuyen-ma/index.html` | 23410 | `aaa586047ec0d5d20d350f3ee4e8b8039828203e699e727501c2d4ec521a3c36` |
| `huong-dan/cong-thuc-toan/index.html` | 26023 | `ac597a8f043b716d187cdeea8688738a0261025ecb2680807a72a386409d6a78` |
| `huong-dan/dinh-dang-office/index.html` | 23968 | `658947f9c2b554aa541a982081bd530c0d8cb3926b23e19a7723ef2f1956a075` |
| `huong-dan/giao-dien/index.html` | 48740 | `71c154c66ecaf269f87339cabf449d0bdcfb8e0d3b07b2cb21632d231d7685b8` |
| `huong-dan/index.html` | 22514 | `112b11a75433bae48408eb63ec9fcbae4c698ae5d383d4cd1352194d12d53516` |
| `huong-dan/khoi-phuc-tai-lieu/index.html` | 32111 | `622072375a50239420e6d7b4130dfefbf92f39307375d2d194884d2111ae9fb7` |
| `huong-dan/kiem-tra-chinh-ta/index.html` | 20801 | `56fd3cf56f940783f067835b81a4d740d4f72ea9f7cb7172704d45b401901e22` |
| `huong-dan/ky-so-usb-token/index.html` | 35436 | `b5993d95427f3e3486b81e7c32e3a27c9134340cb9761476772877ea87ab7277` |
| `huong-dan/lam-viec-voi-pdf/index.html` | 35378 | `6c7fa52e78b390fdfd53ea6f5c35040ae1a1eb1c2a2d14fe93ef5f30e43f5cd8` |
| `huong-dan/lenh-quen-thuoc/index.html` | 30328 | `3a8d216afdf8543d4a56ea25e26f7d3ef670476c6df79d34b6d30addaaf0c8df` |
| `huong-dan/lien-he/index.html` | 21977 | `b22df429c66952d784e85ddc098887554b887434fc5c0fea51eb08405fbc87a2` |
| `huong-dan/macro-vba/index.html` | 34744 | `c845d1dc61a3738b9095ce6e7f56236bc92a539c466cdbe2f018c9713136ce7e` |
| `huong-dan/meo-hay/index.html` | 26757 | `d4d574a67c91aa92fa8900094b4f8a90b0c303a42db078dbba52a62c46750317` |
| `huong-dan/nd30/index.html` | 33072 | `006ef9b316eedd2ac9ae3cde08fc46f390252a1211ccc34d62aa9c7be417c0e6` |
| `huong-dan/nha-phat-trien/index.html` | 27649 | `4366caab34655be70bb72390a06d0831f38e9e92ad761f2bf14768ae1c4a2d33` |
| `huong-dan/nhap-mau/index.html` | 27023 | `cbaefe19cd6821667e268b4d4860175c7db64a90885b0ecd3b4658d69e1719cd` |
| `huong-dan/phan-mo-rong/index.html` | 21654 | `e07de5d0cd8bf99be428ccda17f6f70650a088326d37517c68664f531468ae69` |
| `huong-dan/phim-tat/index.html` | 39442 | `afa700b34812b1c4af546ec810cf57403785863158292f56f21298d8ef8840fd` |
| `huong-dan/tien-ich-tieng-viet/index.html` | 33736 | `a44ccd96e353e1a6cc2d9a70efbebc8372896cb8b8932f02a165b2766f7e2e03` |
| `huong-dan/trich-dan/index.html` | 26920 | `d363d4aaf6430068d73a5bedfc40a10aa9fa1ec91fd4da803f7541f8851d3467` |
| `huong-dan/trinh-chieu/index.html` | 19793 | `5d60e821e6b04c9c6ff96ba5e9124920ce92e044306ca878ef9bbdf235e78270` |
| `huong-dan/tro-ly-ai/index.html` | 27637 | `14ce38d32b43f765ab20143c5a383014f37e9012518c67b895fc301d72c25c49` |
| `huong-dan/tron-thu/index.html` | 32003 | `af20763a570e4930631d267afb6ccfa0eef6495d8d2d8b80ee1e9ff9497eec62` |
| `huong-dan/van-ban-bang-hinh/index.html` | 25032 | `3cef6957b614c72c52f0377cead402c6073b4060a4b5bd31cc2a07aa071d0818` |
| `huong-dan/van-ban-soan-thao/index.html` | 24068 | `768831409aaf8ca52b53d9416a8d0442d84d6ee626e329ef033cc24dc82d5acf` |
| `huong-dan/van-ban-trang-in/index.html` | 22477 | `df62940e23cbb9efa4fcf2a0354c2ab2a025e7c039086059f7e01ff9f8accd21` |
| `sitemap.xml` | 5324 | `8e3684d2e22906cb64e78b6941ac1ee219fc04c272f793337f6711b8c5aa7424` |

Không có tệp ảnh hay tệp mẫu mới trong `huong-dan/` (sync-help chỉ đổi 34 trang HTML).

## Bước 5: manifest cập nhật (cuối cùng, ngoài nhánh này)

24 tệp đã ký tại `/data/hst-release/1.0.5/upd2/out/`, theo danh sách riêng của phiên điều phối.

## Kiểm sau triển khai

- 200: `/`, `/diem-moi/`, `/cai-dat/`, `/cai-dat/go-loi/`, `/sitemap.xml`, `/config.js` (có `version: "1.0.5"`), các trang `huong-dan/*` ở trên.
- `/diem-moi/#v1.0.5` hiện “Bản hiện hành”, 6 nút tải; 1.0.4 thu gọn “Xem chi tiết”.
- Xóa bộ nhớ đệm CDN/máy chủ nếu có cho `.htaccess`, `config.js`, các trang trên.
