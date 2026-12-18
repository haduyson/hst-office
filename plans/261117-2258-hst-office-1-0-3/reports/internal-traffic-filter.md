# Không đếm lượt từ máy nội bộ (internal-filter-103, 20/11 20:10-20:40)

Quyết định của chủ dự án (20/11 20:10): "Chúng ta sẽ không tính lượt tải từ máy nội bộ vào bộ đếm của website và hệ thống nhé".
Báo cáo chỉ ghi số đếm. IP nội bộ được gọi là "IP nội bộ #n", không in giá trị; không có IP hay dữ liệu cá nhân của người dùng thật.

## 1. Danh sách IP nội bộ

Cách lấy: gọi dịch vụ trả IP bên ngoài (`api.ipify.org`, `icanhazip.com`), không gọi máy chủ của mình. Giá trị chỉ giữ trong biến và tệp tạm (mode 600), so khớp bằng script, không in ra.

| Máy | Đường | IPv4 ra Internet | IPv6 |
|---|---|---|---|
| Máy dev này | curl | IP nội bộ #1 | không có |
| VM103 | ssh root (khoá hst-vm103; known_hosts tạm trong scratchpad, không sửa known_hosts của root) | #1 | không có |
| HST1, HST3, HST4, HST5 | `remote.py <host> ps` (Invoke-RestMethod) | #1 | không có |

- Cả 6 máy dùng chung một NAT văn phòng, nên chỉ có **một** IP ra.
- Thêm vào danh sách: IP nội bộ #2 = máy chủ 103.122.221.158 và #3 = máy chủ 103.122.221.239. Hai địa chỉ này đã có trong tài liệu.
- Lưu lượng thử hôm nay trên .158: không có IP nào khác ngoài #1 gửi `HSTOffice/1.0.3*`, tính trên toàn bộ log từ 04/11 (0 IP khác). Không thấy thêm IP văn phòng nào.
- Tệp cấu hình nằm ngoài git:
  - **.158:** `/etc/hst/internal-ips.conf` (root, 600; thư mục `/etc/hst` 700), đã tạo. Định dạng: `HST_INTERNAL_IPS=a.b.c.d/32,...` (có hỗ trợ CIDR và IPv6).
  - **.239:** chưa tạo, vì không có đường vào (xem mục 2b).
  - Máy dev không đếm gì nên không cần tệp này.
- Khi văn phòng đổi IP (nhà mạng cấp IP động), phải sửa tệp trên .158 rồi chạy `docker compose up -d api` trong `/home/system.hasontech.vn`. Làm tương tự trên .239.

## 2a. system.hasontech.vn (.158): ĐÃ TRIỂN KHAI

- Commit `0e25629` trên `main` của repo hst-system, đã push; nhánh `feat/internal-ip-filter`. Triển khai bằng `scripts/deploy.sh`, image `0e25629`.
- IP khách: nginx đặt `X-Real-IP $remote_addr` và xoá `X-Forwarded-For` (snippet `hst-system-proxy.conf`, bản đang chạy trùng md5 với repo). Phía trước không có CDN. API đọc IP qua `deps.client_ip()`.
- Thay đổi:
  - `hst_system/internal_ips.py` (mới): `parse_networks` và `is_internal` (CIDR, IPv6, IPv4 dạng `::ffff:`); mục sai bị bỏ qua và ghi log.
  - `Settings.internal_networks` đọc từ `HST_INTERNAL_IPS`. Compose `api` có `env_file: /etc/hst/internal-ips.conf` với `required: false`, nên thiếu tệp thì API không lọc gì.
  - **Lượt hiển thị banner:** máy nội bộ vẫn được trả 204, nên client xoá số như bình thường, nhưng không ghi vào CSDL. Gửi sai schema vẫn bị trả 400.
  - **Click banner (`/hst-office/go/`):** vẫn chuyển tiếp 302 nhưng không đếm.
  - **Báo cáo lỗi:** không lưu và không báo Telegram. Máy nhận 201 với mã vé cố định `NOI-BO-KHONG-LUU`, để người thử thấy rõ báo cáo không vào hệ thống.
- Phần không xử lý được trên .158: lượt kiểm tra cập nhật, máy đang dùng và lượt tải đều là **bản sao** kéo từ `downloads.json` của .239, và không có IP. Chỉ lọc được ở .239.
- Test:
  - `tests/test_internal_ips.py` có 18 ca: so khớp CIDR, IPv6, IPv4 dạng mapped, mục sai, thiếu biến, và 3 điểm nhận (nội bộ không đếm, bên ngoài vẫn đếm).
  - Cả bộ test: **388 passed**, chạy trên Postgres thử `hst-system-test-db`. Container này đã dừng và đã xoá.
- Kiểm thật sau khi triển khai:
  - Trong container `api` có 3 mạng nội bộ.
  - Từ máy dev (IP nội bộ #1), đi qua nginx công khai:
    - POST impressions → 204, số dòng không đổi;
    - GET feed → 200;
    - `/go/hasontech` → 302, số click không đổi (38 → 38);
    - báo cáo lỗi → 201 `NOI-BO-KHONG-LUU`, số báo cáo không đổi (40 → 40).
  - IP bên ngoài giả lập: `X-Real-IP: 203.0.113.250` (IP tài liệu), gửi thẳng vào `127.0.0.1:8030` trên .158 → 204, **có thêm 1 dòng** (61 → 62).
  - Đã xoá đúng dòng thử đó (release `0.0.0-filtercheck.external`); bản lưu ở `verify-row-removed.csv`. Tổng quay về 61 dòng / 354100 lượt, đúng như trước.
  - Mã HTTP của aios, erp, biz1, edu1 và system: đều 200.
- Bản sao lưu: `/root/backup-hst-system/internal-filter-103-261120-2031/` (700/600), gồm `compose.yaml`, `.env` và `previous-image-tag.txt` (`IMAGE_TAG=b5e520a`). Image `hst-system-api:b5e520a` vẫn còn trên máy.

## 2b. Bộ đếm office.hasontech.vn (.239): CHƯA ÁP, đã có bộ vá sẵn

- Máy này không có đường vào .239 (cổng 22 bị từ chối). Không đọc được `/usr/local/lib/hst/hst-office-downloads.py`, nên không làm được bản diff chính xác.
- Bộ vá nằm ở `reports/internal-traffic-filter-239/`:
  - `hst_internal_ips.py`: chỉ dùng thư viện chuẩn, đọc `/etc/hst/internal-ips.conf` cùng định dạng với .158; thiếu tệp thì không lọc;
  - `test_hst_internal_ips.py`: đã chạy và đạt;
  - `count-internal-log-lines.py`: chỉ đếm, không in IP.
- Các bước cho remote-f2:
  1. Sao lưu: `B=/root/backup-hst-office-stats-$(date +%Y%m%d-%H%M%S)-internal; mkdir -m 700 $B; cp -p /usr/local/lib/hst/hst-office-downloads.py <các script đếm khác, ví dụ visits/thong-ke> $B/`.
  2. Tạo `/etc/hst/internal-ips.conf` (root 600) với đúng dòng `HST_INTERNAL_IPS=` đang dùng trên .158. S0 hoặc chủ dự án chuyển giá trị qua kênh riêng, không gửi qua chat công khai. Có thể chép từ .158 bằng: `ssh root@103.122.221.158 cat /etc/hst/internal-ips.conf`.
  3. Chép `hst_internal_ips.py` vào `/usr/local/lib/hst/`.
  4. Trong `hst-office-downloads.py`, thêm `from hst_internal_ips import load_internal, is_internal` và `INTERNAL = load_internal()`. Trong vòng đọc từng dòng log, ngay sau khi tách được IP khách, thêm `if is_internal(ip, INTERNAL): continue`.
     - Làm cho mọi loại lượt: tải, kiểm tra cập nhật (`updateChecks`, `active30d`, cửa sổ ip/install/noid), tải và cập nhật thành công.
     - Làm tương tự cho script đếm lượt truy cập website (`visits.json`) và `thong-ke.json` nếu chúng là script riêng.
     - Chỉ bỏ khỏi bộ đếm; nginx vẫn phục vụ tệp tải như cũ.
  5. **Giữ nguyên `HOLD_VERSIONS`.**
  6. Kiểm:
     - chạy script ở chế độ không ghi (hoặc ghi ra tệp tạm) rồi so: số hôm nay giảm đúng bằng phần của IP nội bộ, các ngày khác giữ nguyên;
     - từ máy dev, tải một tệp → 200, nhưng số trong `downloads.json` không tăng;
     - mô phỏng IP bên ngoài bằng một dòng log thử trong tệp tạm → vẫn được đếm.
  7. Các bảng bản sao trên .158 sẽ tự đúng ở lần kéo kế tiếp (khoảng 15 phút), vì mỗi lần kéo thay cả ngày hoặc cả cửa sổ.

## 3. Dữ liệu cũ: chỉ đếm, KHÔNG xoá

| Bảng hoặc nguồn | Có IP hay log quy được chính xác? | Số quy cho máy nội bộ |
|---|---|---|
| `banner_impression_daily`, release `1.0.3*` | Có: log nginx cho thấy chỉ IP nội bộ #1 dùng UA `HSTOffice/1.0.3*` (0 IP khác) | **5 dòng / 81 lượt / 67 báo cáo**, tức toàn bộ phần 1.0.3 |
| `banner_impression_daily`, 1.0.1 và 1.0.2 | Không: bảng gộp theo ngày, không có IP; POST impressions để `access_log off` | Không tách được. Chỉ báo hiệu: máy nội bộ chiếm 888/2269 lượt tải feed của 1.0.2 (khoảng 39%) và 77/3850 của 1.0.1, trong 18-20/11 |
| `banner_click_daily`, `banner_click_platform_daily` | Không: không có IP; `/go/` để `access_log off` | Không tách được |
| `error_reports` | Không lưu IP; bảng đếm tần suất chỉ giữ HMAC trong 1 giờ | Không tách được bằng IP. Có thể so `install_id` với máy thử, nhưng không phải quy theo IP nên không làm |
| Bản sao update-check, máy đang dùng, lượt tải (.158) | Lấy từ .239 | 1.0.3: 0 dòng (`HOLD_VERSIONS`). Các bản khác: phải đếm trên log của .239 bằng `count-internal-log-lines.py` |
| Bộ đếm .239 (lượt tải, update check, lượt truy cập) | Log có IP | Chưa đếm được vì không có đường vào |

### Đề xuất purge (CHƯA chạy; chờ chủ dự án)

Chỉ có phần 1.0.3 quy được chính xác. Câu lệnh giống hệt mục 4 của `telemetry-test-leak-2.md`, nên nên gộp vào bước purge ngày phát hành có sẵn trong `plan.md`.

```sql
-- sao lưu trước: mkdir -m 700 /root/backup-hst-system/internal-purge-<yymmdd-hhmm>/ ;
-- pg_dump --data-only --column-inserts -t banner_impression_daily > .../banner_impression_daily-full.sql
-- \copy (select * from banner_impression_daily where release like '1.0.3%') to '.../rows-1.0.3.csv' csv header
BEGIN;
DELETE FROM banner_impression_daily WHERE release LIKE '1.0.3%';          -- hôm nay: 5 dòng
SELECT count(*) FROM banner_impression_daily WHERE release LIKE '1.0.3%'; -- phải 0
SELECT release, count(*), sum(impressions) FROM banner_impression_daily GROUP BY 1; -- 1.0.1: 21/9909, 1.0.2: 35/344101 không đổi
COMMIT;
```

- Không đề xuất xoá phần 1.0.1 và 1.0.2: không tách được, xoá sẽ mất số của người dùng thật.
- Với .239: sau khi áp bộ lọc, các cửa sổ 30 ngày tự bỏ lượt nội bộ, vì chúng được tính lại từ log. Các ngày cũ trong `downloads.json` cũng tự đúng nếu script tính lại từ toàn bộ log; nếu script chỉ cộng dồn thì remote-f2 phải báo lại.

## 4. Lùi lại (rollback)

**.158, cách nhanh, giữ code:**
1. Chạy `: > /etc/hst/internal-ips.conf` (hoặc xoá tệp).
2. `cd /home/system.hasontech.vn && docker compose --env-file .env -f compose.yaml up -d api`.
3. Không còn lọc gì nữa.

**.158, lùi hẳn về image cũ:**
1. Chép `compose.yaml` và `.env` từ `/root/backup-hst-system/internal-filter-103-261120-2031/` về `/home/system.hasontech.vn/` (giữ quyền 600 cho `.env`).
2. Chạy `docker compose --env-file .env -f compose.yaml up -d --wait api publisher downloads`. Image `b5e520a` vẫn còn trên máy.
3. Trong repo: `git revert 0e25629`, rồi `scripts/deploy.sh` khi cần.
- Không có migration nên không phải lùi CSDL.

**.239 (sau khi áp):** chép lại các script từ thư mục `$B` đã sao lưu ở bước 1. `HOLD_VERSIONS` không bị động tới.

## Việc ngày phát hành
Đã thêm một dòng vào `plan.md`: trước khi đặt `HOLD_VERSIONS = None` trên .239, phải kiểm bộ lọc IP nội bộ đã được áp ở đó.

## Câu hỏi còn mở
1. Báo cáo lỗi từ máy nội bộ hiện bị bỏ (máy nhận mã `NOI-BO-KHONG-LUU`). Nếu chủ dự án muốn vẫn nhận báo cáo lỗi thật từ nhân viên, chỉ cần bỏ phần này hoặc chuyển sang lưu kèm cờ "nội bộ".
2. IP văn phòng có cố định không? Nếu là IP động thì cần lịch kiểm lại, hoặc khai cả dải CIDR của nhà mạng.
3. Máy nhân viên làm việc ở nhà hoặc dùng 4G không nằm trong danh sách.
