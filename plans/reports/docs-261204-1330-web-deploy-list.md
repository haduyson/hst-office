# Danh sách tệp đưa lên office.hasontech.vn: ghi chú 1.0.5, Quyền riêng tư, hướng dẫn Edge

Cho phiên remote-f2 (triển khai thủ công). Người soạn không triển khai.

- Nguồn: nhánh `docs/release-notes-final-1.0.5` @ `1e1ea7c644a4fa05e330768fdc6dfe4272045f0b` (đã đẩy lên origin, chưa gộp main).
- Gốc nguồn: `website/office.hasontech.vn/` trong nhánh đó.
- Đích: thư mục `public_html` của office.hasontech.vn (`/domains/office.hasontech.vn/public_html/`, user `hasontech`, theo `docs/UPDATE_CHECK.md`). Giữ nguyên đường dẫn tương đối.
- Lúc soạn (04/12/2026), 5 trang HTML và `sitemap.xml` trên web trùng byte với `origin/main`. 4 ảnh Edge chưa có trên web (HTTP 404).

> **Chú thích 05/12/2026 01:00 (+07), đối chiếu web thật bằng `curl | sha256sum`:**
> - **Đã triển khai: 9 tệp** (nhóm B, C và `sitemap.xml`). Bản trên web trùng SHA-256 trong bảng; `Last-Modified` 04/12/2026 13:38:52 (+07).
> - **CHƯA triển khai: `diem-moi/index.html`.** Web vẫn phục vụ bản của `origin/main` (SHA-256 `3684e099…`, `Last-Modified` 03/12/2026 20:57:21 +07), có thẻ 1.0.5 cũ hơn. Bản `7d0c177d…` trong bảng đã cũ, KHÔNG đưa lên nữa.
> - **Còn lại đúng 1 tệp:** `diem-moi/index.html` từ nhánh `docs/release-notes-final2-1.0.5` @ `1bd1cf1b810c541c29f3b59a7ffca5e9e46e0b35`, 106248 byte, SHA-256 `b2062be2d6daaff7f7ea9ea8eba5ced2b45dd452fde95bd58797971fbb7dcfad`. Thẻ vẫn "Sắp phát hành". Theo điều phối viên: giữ tới lúc phát hành, đưa lên cùng lúc chuyển thẻ sang hiện hành. Liên kết của nó (`/quyen-rieng-tu/#chan-doan-treo`, `/cai-dat/#edge-giu-tep`) đã có trên web.
> - Phần dưới giữ làm hồ sơ lượt triển khai 04/12; cột "Trạng thái" là phần chú thích.

## Tệp cần chép (đúng 10 tệp, không chép cả thư mục site)

| Nhóm | Tệp (tương đối với gốc site) | Byte | SHA-256 | Trạng thái |
|---|---|---|---|---|
| A | `diem-moi/index.html` | 102525 | `7d0c177d94ba2000b3e3732d4d3e773f92b724bf10e8e623a7887ee69bc418f4` | chưa lên; bản này đã cũ, thay bằng `b2062be2…` (xem chú thích) |
| B | `quyen-rieng-tu/index.html` | 45464 | `5245a173d1660528be022a4fb5354105d6acb6941d62e69ee3e39f7a1e5d36d0` | đã triển khai 04/12 |
| B | `en/privacy/index.html` | 41388 | `edaeb4874f3f5953cda343bd142710f6b3aa75631a4879ca2283ded6480559b1` | đã triển khai 04/12 |
| C | `cai-dat/index.html` | 42946 | `ae2db2473e038c07d5ef1d69df78f1172c5f638b30919f58a97ae44f4a1e9b64` | đã triển khai 04/12 |
| C | `cai-dat/go-loi/index.html` | 51507 | `fccdcbaa83b22638a6b1a7576742abc64fab30f8c05d0257b7debc49948b78a6` | đã triển khai 04/12 |
| C (mới) | `cai-dat/images/win-00a-edge-keep.png` | 17771 | `32f8f42b3cc1e17012d0c963ddab2cff46c5ef7257935c00c59018efb804d2a5` | đã triển khai 04/12 |
| C (mới) | `cai-dat/images/win-00a-edge-keep.webp` | 12730 | `dcb87fc3f2683483c8e333c68ccd8165481797795c32d2c284b48d0ddfe38b51` | đã triển khai 04/12 |
| C (mới) | `cai-dat/images/win-00b-edge-keep-anyway.png` | 34118 | `f5da77cb302e4cb9053cd718515ac40f492b5721cb980fa8967f00b814dab81f` | đã triển khai 04/12 |
| C (mới) | `cai-dat/images/win-00b-edge-keep-anyway.webp` | 16492 | `cc0be16eb60b0442d229258bffa833d2328a649dc446eaebff2f51c756672236` | đã triển khai 04/12 |
| Chung | `sitemap.xml` | 5324 | `1c58fe426433ad95467c06d13548f6be03b13f4f16045023a6d963ff35eda8fb` | đã triển khai 04/12 |

Không chép: `scripts/` (nguồn dựng trang, không phục vụ web), `update/`, `tai/`, `stats/`, `.htaccess`, `config.js`, `index.html`.

Ba nhóm phụ thuộc nhau qua liên kết: ghi chú (A) trỏ tới `/quyen-rieng-tu/#chan-doan-treo` (B) và `/cai-dat/#edge-giu-tep` (C). Hãy đưa cả 10 tệp trong cùng một lượt.

## Các bước

1. Lấy đúng bản nguồn và kiểm mã:

   ```bash
   git fetch origin docs/release-notes-final-1.0.5
   mkdir -p /tmp/hst-web-105 && git archive 1e1ea7c644a4fa05e330768fdc6dfe4272045f0b website/office.hasontech.vn \
     | tar -x -C /tmp/hst-web-105
   cd /tmp/hst-web-105/website/office.hasontech.vn && sha256sum <10 tệp ở bảng trên>   # phải khớp bảng
   ```

2. **Sao lưu trước** trên máy chủ (trong `public_html`), ví dụ:

   ```bash
   cd /domains/office.hasontech.vn/public_html
   tar -czf ~/backup-office-web-$(date +%Y%m%d-%H%M%S).tgz \
     diem-moi/index.html quyen-rieng-tu/index.html en/privacy/index.html \
     cai-dat/index.html cai-dat/go-loi/index.html sitemap.xml
   ```

   (4 ảnh Edge chưa có trên máy chủ nên không có gì để sao lưu; gỡ lui chỉ cần xóa chúng.)

3. Chép 10 tệp theo đúng đường dẫn tương đối (theo cách `tar | ssh` hiện dùng; chỉ liệt kê đúng các tệp ở bảng). Giữ quyền tệp như các tệp cùng thư mục.

4. Kiểm sau khi chép:
   - `curl -s https://office.hasontech.vn/<đường dẫn> | sha256sum` cho 5 trang HTML và `sitemap.xml`: khớp bảng (máy chủ đang phục vụ byte nguyên vẹn, như lúc soạn đã đối chiếu).
   - `curl -sI https://office.hasontech.vn/cai-dat/images/win-00a-edge-keep.webp` (và 3 ảnh còn lại): HTTP 200.
   - `curl -s https://office.hasontech.vn/diem-moi/ | grep -c 'id="v1.0.5"'` ra 1; thẻ vẫn "Sắp phát hành", không ngày, không nút tải.
   - `curl -s https://office.hasontech.vn/quyen-rieng-tu/ | grep -c 'id="chan-doan-treo"'` ra 1; `curl -s https://office.hasontech.vn/en/privacy/ | grep -c 'id="hang-diagnostics"'` ra 1.
   - `curl -s https://office.hasontech.vn/cai-dat/ | grep -c 'id="edge-giu-tep"'` ra 1; `curl -s https://office.hasontech.vn/cai-dat/go-loi/ | grep -c 'id="edge-giu-tep"'` ra 1.
   - Mở bằng trình duyệt `/cai-dat/#edge-giu-tep`: hai ảnh hiện; tên bộ cài trong trang vẫn là `HSTOffice_1.0.4_…` (đúng bản đang phát hành).
   - `/tai/windows` vẫn trỏ 1.0.4.

5. Gỡ lui nếu có lỗi: bung lại tệp sao lưu ở bước 2 vào `public_html`, xóa 4 ảnh `cai-dat/images/win-00*-edge-keep*`.

## Ghi chú

- `cai-dat/` dựng bằng `scripts/build-install-guide.py`; tên bộ cài lấy từ `config.js` (1.0.4). Khi phát hành 1.0.5 phải dựng lại hai trang này (README của site) và đưa lên lại.
- Không có thông tin truy cập máy chủ trong tệp này; dùng đường vào phiên remote-f2 đang có.

## Lượt còn lại: `diem-moi/index.html` (chú thích 05/12)

Chỉ khi chủ dự án cho phép; người soạn không triển khai. Làm như bước 1–5 ở trên nhưng chỉ với một tệp:

```bash
git fetch origin docs/release-notes-final2-1.0.5
mkdir -p /tmp/hst-web-105b && git archive 1bd1cf1b810c541c29f3b59a7ffca5e9e46e0b35 website/office.hasontech.vn/diem-moi/index.html \
  | tar -x -C /tmp/hst-web-105b
sha256sum /tmp/hst-web-105b/website/office.hasontech.vn/diem-moi/index.html   # b2062be2d6daaff7f7ea9ea8eba5ced2b45dd452fde95bd58797971fbb7dcfad
```

Sao lưu `diem-moi/index.html` trên máy chủ trước khi chép. Kiểm sau khi chép: `curl -s https://office.hasontech.vn/diem-moi/ | sha256sum` khớp mã trên; thẻ `#v1.0.5` vẫn "Sắp phát hành".
