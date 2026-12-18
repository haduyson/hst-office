# Manifest cập nhật theo hệ điều hành (macOS ở lại 1.0.2) — chuẩn bị máy chủ

Thời gian: 21/11/2026, 17:00–17:45 (giờ Asia/Saigon). Người làm: agent phụ (phiên dev).
Phạm vi: chỉ đọc `/home/office`. Không đổi `HOLD_VERSIONS`, không đăng manifest 1.0.3, không tải gói nào lên, không chạm đường thật.

## Tóm tắt

- **Đã xong:** xác định User-Agent (UA) từ mã của từng bản; soạn quy tắc nginx; chạy thử đầy đủ trên một nginx **cục bộ** với bản sao byte-đúng của manifest đang chạy. Có chạy cả mã client thật của 1.0.0, 1.0.1 và 1.0.2: macOS nhận bản `.mac` (1.0.2), Windows và Linux nhận bản thường, chữ ký đều PASS.
- **Chưa làm được trên .239:** máy dev không có đường vào .239. Cổng 22 bị từ chối (đã kiểm lại lúc 17:1x). Theo `reports/telemetry-test-leak.md` và `release/checklist-toi-nay.md` (vai **[Web]**), mọi việc trên .239 phải qua phiên website **remote-f2/remote-5f**. Vì vậy chưa đọc được cấu hình nginx, access log hay `hst-office-downloads.py`, và chưa dựng được đường thử `/update-uatest/` trên .239. Phần đó viết thành các bước cho remote-f2 ở mục 5 và 6.
- **Hai điểm phải sửa so với brief:**
  1. 1.0.0 và 1.0.1 **không** đọc `latest-3.json`. Hai bản này đọc `latest-2.json` và rơi về **`latest.json`** (schema 1). Vì vậy quy tắc phải phủ **cả 3 tệp** và 3 `.sig` đi kèm.
  2. Trên .239, `.json` do nginx trả thẳng, còn `.sig` đi qua Apache (mô hình DirectAdmin nginx→Apache). Nếu làm quy tắc bằng `.htaccess` thì chỉ `.sig` bị đổi theo UA, còn `.json` thì không, nên **tệp và chữ ký sẽ lệch nhau**. Bắt buộc làm ở nginx, cho cả `.json` lẫn `.sig`.

## 1. User-Agent và URL của từng bản (đọc từ git)

Không có tag `v1.0.0` và `v1.0.1`. Đã dùng commit đặt mã bản phát hành (`data/hst/release.json`) và commit đích của bản nháp release trên GitHub:

| Bản | Commit đã đọc | Manifest chính | Dự phòng (chỉ khi lỗi mạng hoặc HTTP) | `?i=` |
|---|---|---|---|---|
| 1.0.0-beta.2/3 | tag | `latest.json` | — | không |
| 1.0.0-beta.4/5 | tag | `latest-2.json` | `latest.json` | không |
| 1.0.0 | `8bb775b0` ("release id 1.0.0"); tới `00b4222c` không đổi | `latest-2.json` | `latest.json` | không |
| 1.0.1 | `15b5bea1` (đích của GitHub release v1.0.1); `24bcb522` giống | `latest-2.json` | `latest.json` | có, chỉ trên yêu cầu manifest |
| 1.0.2 | tag `v1.0.2` (`9aa9a2fd`) | `latest-3.json` | `latest-2.json` | có, chỉ trên yêu cầu manifest |

- Mọi bản dùng chung một hàm `update_logic.user_agent`: `"HSTOffice/%s (%s)" % (release, os_name)`, với `os_name` lấy từ `platform.system()`: `Darwin`→`macOS`, `Windows`→`Windows`, `Linux`→`Linux`, còn lại là `Other`.
- Chuỗi gửi đi đúng như sau:
  - `HSTOffice/1.0.0 (macOS)`, `HSTOffice/1.0.0 (Windows)`, `HSTOffice/1.0.0 (Linux)`;
  - tương tự cho `1.0.1` và `1.0.2`;
  - bản beta: `HSTOffice/1.0.0-beta.5 (macOS)`...
- Yêu cầu `.sig` gửi **cùng UA** nhưng **không có** `?i=` (`update_fetch.fetch_channels`: `_get(url + SIGNATURE_SUFFIX, agent)`). Có thêm header `Accept: */*` và `Cache-Control: no-cache`.
- Dự phòng chỉ chạy khi gặp `FetchError` (lỗi mạng, HTTP 4xx hoặc 5xx). Sai chữ ký thì **không** rơi về dự phòng, chỉ bỏ qua im lặng.
- UA của banner (`banner_http.py`: `HSTOffice/<bản>`) **không** có tên hệ điều hành. Vì vậy log của .158 không dùng để đối chiếu được.
- **Đối chiếu với access log .239: CHƯA làm**, vì không có đường vào. Bằng chứng gián tiếp: `plan.md` của 1.0.0 (11/11 04:3x) ghi bộ đếm .239 đã tách máy theo UA thành "Windows 417, macOS 82, Linux 13". Như vậy chuỗi `(macOS)` có trong log thật. Remote-f2 nên chạy lệnh đếm ở mục 5 bước P2 để chốt.

## 2. Máy chủ đang phục vụ `/update/` (quan sát từ ngoài, chỉ đọc)

Đã tải bằng `curl -A uatest-readonly`, không gửi `?i=`. Máy dev là IP nội bộ #1. Kết quả:

| Tệp | HTTP | Ai trả | Ghi chú |
|---|---|---|---|
| `latest-3.json` | 200 | nginx trực tiếp (ETag dạng nginx `"6afaf771-d26"`, không có header bảo mật của `.htaccess`) | `Cache-Control: public, max-age=300` |
| `latest-3.json.sig` | 200 | Apache sau nginx: có `x-accel-version: 0.01`, ETag dạng Apache, `X-Content-Type-Options` từ `.htaccess`, `Vary: Accept-Encoding,User-Agent` | `text/plain` |
| `latest-2.json(.sig)`, `latest.json(.sig)` | 200 | như trên | |

- Không thấy CDN hay proxy ở phía trước: chỉ có `server: nginx`, không có `via`, `cf-*` hay `x-cache`.
- Chữ ký của 3 manifest live đều PASS với khoá công khai (`sign-update-manifest.py --verify`). Cả 3 tệp đều có `stable=1.0.2` và `beta=1.0.0-beta.5`.
- SHA-256 của bản 1.0.2 đang chạy (bản `.mac` phải trùng đúng các giá trị này):

| Tệp | sha256 |
|---|---|
| latest-3.json | `ef9e42281ab7508a868089eebb028736675a74da3d79074286b1f8a03cd83600` |
| latest-3.json.sig | `3e5deaa76cc4a049cebc5fc7d8475a446cb190ddf4f0d275747ec58680158015` |
| latest-2.json | `58d7f6ac5c5081ef4f09825ff43ce33dc8bf1edd7ed0f32f4423841f34e5b121` |
| latest-2.json.sig | `0a137c23debf35826633b00c9210de5e791b92283fc89c2d729589a056ae9f7b` |
| latest.json | `2674c402ee38ccd2aa331cea81769b8003e4928d47900af4905d663ea60f6931` |
| latest.json.sig | `cb4ac3f13d78df89fa888dd2ca62c3f3b42e67bbbb9214f8f433ad2d382f0383` |

- Chưa đọc được: tệp nginx cụ thể, `root` của server block, đường log, và `/usr/local/lib/hst/hst-office-downloads.py`. Phần này remote-f2 đọc ở bước P1.
- Thư mục gốc `/home/hasontech/domains/office.hasontech.vn/public_html` là **suy đoán** từ `UPDATE_CHECK.md` (`/domains/office.hasontech.vn/public_html/update/`, user `hasontech`); phải xác nhận.

## 3. Thay đổi tối thiểu (đã soạn, chưa áp)

Một tệp include, đặt trong server block HTTPS của `office.hasontech.vn`:

- macOS → `latest-3.mac.json` và `latest-3.mac.json.sig`. Tương tự cho `latest-2` và `latest`.
- Mọi UA khác → tệp thường.
- Thiếu tệp `.mac` → 404. Lúc đó client rơi về manifest dự phòng `.mac`; thiếu nốt thì không có thông báo. Đây là hướng an toàn: macOS không bao giờ bị trả về bản thường.
- `location =` (khớp chính xác) được ưu tiên hơn mọi `location ~` tĩnh của DirectAdmin, và không phụ thuộc query `?i=`.
- `try_files` không đổi `$request` nên dòng log vẫn là `/update/latest-3.json?i=...`. Bộ đếm không bị ảnh hưởng.
- `.sig` từ nay do nginx trả thẳng, nên header bảo mật `nosniff` được thêm lại.

Tệp `/etc/nginx/hst-update-per-os.conf` (đã chạy `nginx -t` đạt, nginx 1.24; bản thử chỉ khác tiền tố đường dẫn):

```nginx
# HST Office: manifest cập nhật theo hệ điều hành (macOS ở lại 1.0.2 đến khi có dmg 1.0.3).
# UA của client 1.0.x: "HSTOffice/<bản> (Windows|macOS|Linux|Other)" (update_logic.user_agent).
# Gỡ khối này = mọi máy nhận lại đúng tệp thường. Mỗi tệp .mac đi với .sig của chính nó.
set $hst_update_os "";
if ($http_user_agent ~ "^HSTOffice/[^ ]+ \(macOS\)") { set $hst_update_os ".mac"; }
location = /update/latest-3.json {
    try_files /update/latest-3$hst_update_os.json =404;
    default_type application/json;
    types { }
    add_header Cache-Control "public, max-age=300" always;
    add_header Vary "User-Agent" always;
    add_header X-Content-Type-Options "nosniff" always;
}
location = /update/latest-3.json.sig {
    try_files /update/latest-3$hst_update_os.json.sig =404;
    default_type text/plain;
    types { }
    add_header Cache-Control "public, max-age=300" always;
    add_header Vary "User-Agent" always;
    add_header X-Content-Type-Options "nosniff" always;
}
# ... hai khối y hệt cho latest-2.json / latest-2.json.sig và latest.json / latest.json.sig
#     (thay "latest-3" bằng "latest-2", rồi bằng "latest").
```

- `if` và `set` đặt ở cấp server, không đặt trong `location`, nên an toàn.
- `try_files` dùng `root` của server block. Nếu server block của DirectAdmin chỉ đặt `root` trong `location /`, thêm `root <docroot>;` vào từng khối (bước P1 kiểm).
- Có `Vary: User-Agent`. Header này đủ cho mọi cache trung gian; hiện cũng không có CDN.
- Bản thử dùng tiền tố `/update-uatest/`. Lệnh sinh tệp: `sed 's#/update/#/update-uatest/#g' hst-update-per-os.conf > hst-update-per-os-uatest.conf`.

## 4. Kết quả thử (nginx cục bộ, không đụng .239)

Cách dựng:
- Một nginx riêng chạy ở `127.0.0.1:18239`, cấu hình và prefix nằm trong scratchpad. Không đụng nginx hệ thống của máy dev.
- Đường thử `/update-uatest/`:
  - tệp `.mac` = bản sao byte-đúng của 3 manifest live 1.0.2 cùng `.sig` của chính chúng;
  - tệp thường = manifest 1.0.1 đã ký trong git (commit `24bcb522`). Bản này khác byte và có chữ ký hợp lệ, nên dùng làm "bản mới" giả. **Không ký gì mới.**

| Phép thử | Kết quả |
|---|---|
| curl, UA `HSTOffice/{1.0.2,1.0.1,1.0.0,1.0.0-beta.5} (macOS)`, kèm `?i=`, 3 tệp | 200/200; sha trùng đúng bảng 1.0.2 gốc; chữ ký PASS; `stable=1.0.2`; `Vary: User-Agent` |
| curl, UA `(Windows)`, `(Linux)`, `(Other)`, `curl/8` | 200/200; nhận bản thường (`stable=1.0.1` giả); chữ ký PASS |
| **Mã client thật** (git archive `8bb775b0`, `15b5bea1`, `v1.0.2`; `update_fetch.fetch_channels` ở chế độ thử; `platform.system` giả `Darwin`, `Windows`, `Linux`) | Cả 9 tổ hợp đều kiểm chữ ký thành công. Darwin → `stable 1.0.2`; Windows và Linux → `stable 1.0.1` (bản thường) |
| Xoá tạm `latest-3.mac.json.sig` | macOS: json 200, sig **404**, nên client sẽ rơi về `latest-2.mac.json`. Windows: 200/200. Không bao giờ trộn tệp với chữ ký khác |

- Lệnh kiểm `check-per-os.sh` có ở Phụ lục A. Lệnh trả `rc=0` khi mọi chữ ký PASS và mọi UA macOS nhận đúng bản 1.0.2 gốc.
- Dọn dẹp: nginx thử đã dừng bằng SIGTERM; cổng 18239 trống, không còn tiến trình. Bản sao và script còn ở scratchpad của phiên, không có trên .239.

## 5. Việc cho remote-f2 trên .239 trước đêm phát hành (đường thử)

Chạy bằng root trên .239. Không in mật khẩu hay khoá.

**P1. Đọc cấu hình (chỉ đọc).**

```sh
nginx -T 2>/dev/null | grep -n 'server_name .*office\.hasontech\.vn'      # vị trí server block (443 và 80)
nginx -T 2>/dev/null | awk '/server_name .*office\.hasontech\.vn/,/^}/' | grep -n -E 'root|include|location|access_log|proxy_pass'
ls /usr/local/directadmin >/dev/null 2>&1 && echo DirectAdmin
ls -l /usr/local/directadmin/data/users/hasontech/nginx.conf /usr/local/directadmin/data/users/hasontech/domains/office.hasontech.vn.cust_nginx* 2>/dev/null
```

- Ghi lại: tệp chứa server block, `root` ở cấp server, `access_log`, và các `location ~` tĩnh (json có trong danh sách tĩnh, sig thì không).
- Nếu là DirectAdmin: mỗi lần DirectAdmin chạy `rewrite_confs`, tệp `users/hasontech/nginx.conf` sẽ được **sinh lại**, nên dòng include thêm tay sẽ mất. Cách bền là đặt dòng `include /etc/nginx/hst-update-per-os.conf;` vào phần tuỳ biến nginx của domain (`office.hasontech.vn.cust_nginx` hoặc CUSTOM token). Hoặc thêm tay, nhưng phải ghi rõ để không ai chạy rewrite trong thời gian tách bản.

**P2. Đối chiếu UA trong log (chỉ đọc, chỉ in số đếm, không in IP hay mã máy).**

```sh
L=<access log của office.hasontech.vn từ P1>
grep -h -o -E '"HSTOffice/[^"]*"' $L | sort | uniq -c | sort -rn | head -20
grep -h -E 'GET /update/latest(-[23])?\.json' $L | grep -o -E '"HSTOffice/[^"]*"' | sed -E 's/[0-9.]+(-beta\.[0-9]+)?/X/' | sort | uniq -c
```

Kỳ vọng: chỉ thấy dạng `"HSTOffice/<bản> (macOS|Windows|Linux)"`. Nếu thấy UA macOS ở dạng khác, ví dụ bị proxy công ty viết lại, thì báo lại trước khi bật.

**P3. Đường thử `/update-uatest/` trỏ vào bản sao (không đụng `/update/`).**

```sh
DOC=<root từ P1>; T=$DOC/update-uatest; B=/root/backup-hst-update-per-os-$(date +%Y%m%d-%H%M%S)
mkdir -m 700 $B && cp -p <tệp nginx chứa server block> $B/ && cp -p $DOC/update/latest*.json $DOC/update/latest*.json.sig $B/
mkdir $T
for b in latest-3 latest-2 latest; do cp $DOC/update/$b.json $T/$b.mac.json; cp $DOC/update/$b.json.sig $T/$b.mac.json.sig; done
# bản "thường" giả: xoay vòng tệp live để khác byte nhưng vẫn ký đúng (mỗi tệp đi với .sig của chính nó)
cp $DOC/update/latest-2.json $T/latest-3.json; cp $DOC/update/latest-2.json.sig $T/latest-3.json.sig
cp $DOC/update/latest.json   $T/latest-2.json; cp $DOC/update/latest.json.sig   $T/latest-2.json.sig
cp $DOC/update/latest-3.json $T/latest.json;   cp $DOC/update/latest-3.json.sig $T/latest.json.sig
chown -R hasontech:hasontech $T; chmod 755 $T; chmod 644 $T/*
# đặt nội dung mục 3 vào /etc/nginx/hst-update-per-os.conf, rồi:
sed 's#/update/#/update-uatest/#g' /etc/nginx/hst-update-per-os.conf > /etc/nginx/hst-update-per-os-uatest.conf
# thêm 1 dòng "include /etc/nginx/hst-update-per-os-uatest.conf;" vào server block 443 của office.hasontech.vn
nginx -t && systemctl reload nginx
```

- `reload` của nginx là graceful, không cắt kết nối tải đang chạy. Nếu `nginx -t` lỗi thì **không reload**: chép lại tệp từ `$B` rồi báo.
- Không dùng `build rewrite_confs` của DirectAdmin cho đường thử, vì lệnh đó viết lại cấu hình của mọi domain, rủi ro rộng hơn.

**P4. Kiểm từ máy dev** (có repo để kiểm chữ ký). Đặt script ở Phụ lục A vào một tệp tạm, rồi chạy:

```sh
VERS="1.0.2 1.0.1 1.0.0" SEND_ID=1 bash check-per-os.sh https://office.hasontech.vn/update-uatest /home/office
```

Kỳ vọng:
- dòng `(macOS)`: sha trùng bảng gốc, PASS;
- Windows, Linux, Other: hai tệp xoay vòng khác bản gốc của chính tên đó, PASS;
- `rc=0`.

Đường thử không phải `/update/latest*.json`, nên bộ đếm không tính các lượt này.

**P5. Gỡ đường thử:** xoá dòng include uatest, rồi `nginx -t && systemctl reload nginx`, rồi `rm -r $T /etc/nginx/hst-update-per-os-uatest.conf`. Giữ lại `/etc/nginx/hst-update-per-os.conf` (chưa include) cho đêm phát hành.

## 6. Runbook đêm phát hành (21/11, mốc khoảng 23:30)

Biến dùng chung trên .239:
- `DOC=<root>`, `U=$DOC/update`;
- `B=/root/backup-hst-update-per-os-<thời điểm>` (tạo mới ở bước N0);
- `CONF=<tệp chứa server block>`.

Kiểm từ máy dev bằng `check-per-os.sh` với `VERS=0.0.0-uatest` và **không** gửi `?i=`. Như vậy lượt kiểm không lẫn vào số máy hay lượt kiểm tra của 1.0.x.

**N0. Chuẩn bị** (không đổi hành vi, làm trước khi S0 nói "bật" cũng được):

```sh
B=/root/backup-hst-update-per-os-$(date +%Y%m%d-%H%M%S); mkdir -m 700 $B
cp -p $CONF $B/; cp -p $U/latest*.json $U/latest*.json.sig $B/; sha256sum $B/latest* > $B/SHA256SUMS
for b in latest-3 latest-2 latest; do cp $U/$b.json $U/$b.mac.json; cp $U/$b.json.sig $U/$b.mac.json.sig; done   # cp không -p: mtime mới -> ETag khác, dễ thấy tuyến
chown hasontech:hasontech $U/latest*.mac.json*; chmod 644 $U/latest*.mac.json*
for b in latest-3 latest-2 latest; do cmp $U/$b.json $U/$b.mac.json && cmp $U/$b.json.sig $U/$b.mac.json.sig && echo "$b OK"; done
sha256sum $U/latest*.mac.json $U/latest*.mac.json.sig   # phải trùng bảng ở mục 2
```

**N1. BẬT quy tắc** (chỉ khi S0 nói "bật"; phải làm **trước** khi đăng manifest 1.0.3):

```sh
grep -n 'hst-update-per-os.conf' $CONF || sed -i '0,/server_name .*office\.hasontech\.vn.*;/s//&\n    include \/etc\/nginx\/hst-update-per-os.conf;/' $CONF
#   ^ kiểm bằng mắt: dòng include phải nằm trong server block 443 (nếu sed chèn vào block 80, sửa tay)
nginx -t && systemctl reload nginx
```

Nếu dùng phần tuỳ biến của DirectAdmin thì ghi dòng include vào đó, thay cho `sed`.

**N2. Kiểm** (từ máy dev). Lúc này tệp thường vẫn là 1.0.2, nên mọi UA đều nhận đúng bản 1.0.2 gốc:

```sh
bash check-per-os.sh https://office.hasontech.vn/update /home/office        # rc=0, mọi dòng PASS stable=1.0.2, Vary: User-Agent
curl -sI -A 'HSTOffice/0.0.0-uatest (macOS)' https://office.hasontech.vn/update/latest-3.json | grep -i etag
curl -sI -A 'HSTOffice/0.0.0-uatest (Windows)' https://office.hasontech.vn/update/latest-3.json | grep -i etag   # ETag phải KHÁC: chứng minh tuyến
```

**N3. Đăng manifest 1.0.3 cho Windows và Linux** (CDA hoặc phiên website; ngoài phạm vi báo cáo này):
- chỉ ghi đè `$U/latest-3.json`, `latest-2.json`, `latest.json` và các `.sig` của chúng;
- **không đụng** `*.mac.json*`;
- phải đăng sau N1 và N2.

**N4. Kiểm sau khi đăng** (từ máy dev):

```sh
bash check-per-os.sh https://office.hasontech.vn/update /home/office
```

Kỳ vọng:
- dòng `(macOS)`: `=1.0.2-goc PASS stable=1.0.2`;
- dòng Windows, Linux, Other và `curl/8`: `khac-1.0.2-goc PASS stable=1.0.3`;
- `rc=0`.

Chỉ cần có một dòng macOS ra `stable=1.0.3`, hoặc một dòng FAIL, là chạy ngay R1.

**R. HOÀN TÁC** (theo đúng thứ tự):

```sh
# R1: mọi máy về 1.0.2 trước (cả khi quy tắc còn bật). Giữ bản 1.0.3 để đăng lại.
mkdir -m 700 $B/1.0.3 && cp -p $U/latest-3.json* $U/latest-2.json* $U/latest.json $U/latest.json.sig $B/1.0.3/
for b in latest-3 latest-2 latest; do cp -p $U/$b.mac.json $U/$b.json; cp -p $U/$b.mac.json.sig $U/$b.json.sig; done
# R2: gỡ quy tắc
cp -p $B/$(basename $CONF) $CONF        # hoặc xoá đúng dòng include
nginx -t && systemctl reload nginx
# R3: kiểm từ máy dev: mọi UA ra sha bản 1.0.2 gốc, PASS
bash check-per-os.sh https://office.hasontech.vn/update /home/office
```

Không được gỡ quy tắc (R2) khi tệp thường còn là 1.0.3. Làm vậy thì macOS 1.0.2 sẽ nhận thông báo 1.0.3, mà `/tai/macos-*` vẫn ra dmg 1.0.2.

**M. Khi macOS có dmg 1.0.3** (sau các bước 1–4 của mục 9 trong checklist):

```sh
# M1 (CDA): đăng manifest 1.0.3 CHUNG (có downloads/installers macOS) vào $U/latest*.json + .sig — vẫn để quy tắc bật
# M2: kiểm từ máy dev: Windows/Linux ra stable=1.0.3 có link macOS 1.0.3; macOS vẫn ra 1.0.2 (đúng, quy tắc còn bật)
# M3: gỡ quy tắc
cp -p $B/$(basename $CONF) $CONF        # hoặc xoá dòng include / gỡ khỏi phần tuỳ biến DirectAdmin
nginx -t && systemctl reload nginx
# M4: kiểm từ máy dev: mọi UA (cả macOS) ra cùng sha, PASS stable=1.0.3; check-per-os.sh sẽ báo rc=1 vì macOS
#     không còn là bản 1.0.2 gốc. Ở bước này rc=1 là ĐÚNG; xem cột sha và stable.
# M5: dọn
mkdir -m 700 $B/mac-retired && mv $U/latest*.mac.json $U/latest*.mac.json.sig $B/mac-retired/
mv /etc/nginx/hst-update-per-os.conf $B/
```

M1 phải làm trước M3. Nếu gỡ trước, macOS sẽ tạm nhận manifest Windows/Linux, trong đó link macOS vẫn trỏ 1.0.2.

## Phụ lục A: `check-per-os.sh`

```bash
#!/bin/bash
# check-per-os.sh <BASE> [REPO]   vd BASE=https://office.hasontech.vn/update
# VERS: các bản trong UA (mặc định "0.0.0-uatest" để không lẫn vào thống kê 1.0.x; đường thử dùng VERS="1.0.2 1.0.1 1.0.0").
# Không gửi ?i= trừ khi SEND_ID=1 (mã giả 0000...; chỉ dùng trên đường thử).
BASE=$1; REPO=${2:-/home/office}; VERS=${VERS:-0.0.0-uatest}; T=$(mktemp -d); rc=0
Q=""; [ "${SEND_ID:-0}" = 1 ] && Q="?i=00000000-0000-4000-8000-000000000000"
MAC=" latest-3.json:ef9e42281ab7508a latest-2.json:58d7f6ac5c5081ef latest.json:2674c402ee38ccd2 "  # sha256 bản 1.0.2 đang chạy (21/11)
UAS=(); for v in $VERS; do for os in macOS Windows Linux Other; do UAS+=("HSTOffice/$v ($os)"); done; done; UAS+=("curl/8")
for ua in "${UAS[@]}"; do for f in latest-3.json latest-2.json latest.json; do
  code=$(curl -sS -A "$ua" -H 'Cache-Control: no-cache' -o $T/$f -D $T/h -w '%{http_code}' "$BASE/$f$Q")
  scode=$(curl -sS -A "$ua" -H 'Cache-Control: no-cache' -o $T/$f.sig -w '%{http_code}' "$BASE/$f.sig")
  sha=$(sha256sum $T/$f | cut -c1-16)
  v=$(python3 "$REPO/scripts/release/sign-update-manifest.py" --verify $T/$f 2>&1 | grep -o -E '^(PASS|FAIL)|stable=[^)]*' | tr '\n' ' ')
  is102=$([[ "$MAC" == *" $f:$sha "* ]] && echo "=1.0.2-goc" || echo "khac-1.0.2-goc")
  case "$ua" in *"(macOS)"*) [ "$is102" = "=1.0.2-goc" ] || rc=1;; esac
  case "$v" in PASS*) ;; *) rc=1;; esac
  printf '%-30s %-13s %s/%s sha=%s %-14s %s| %s\n' "$ua" "$f" "$code" "$scode" "$sha" "$is102" "$v" "$(grep -i '^vary:' $T/h | tr -d '\r' | tr '\n' ' ')"
done; done
rm -rf $T; echo "rc=$rc (0 = mọi chữ ký PASS và macOS nhận đúng bản 1.0.2 gốc)"; exit $rc
```

Trên đường thử ở P3, các tệp được xoay vòng nên cột `khac-1.0.2-goc` so theo **tên tệp**. Ví dụ `latest-3.json` thường mang byte của `latest-2.json` gốc. Đó là điều mong đợi.

## Rủi ro và lưu ý

- **Triển khai website bằng `tar|ssh`** (plan 1.0.0, 11/11): `website/office.hasontech.vn/update/latest-2.json` và `latest.json` trong repo hiện là bản **1.0.1** (live là 1.0.2), và repo không có `latest-3.json`. Nếu tối nay đẩy cả thư mục site thì manifest live sẽ bị ghi đè bằng bản cũ. Khi đó máy Windows và Linux 1.0.2 vẫn an toàn (không có bản mới hơn), nhưng sẽ lệch hẳn với quy tắc theo UA. Vì vậy phải loại `update/` khỏi lần đẩy, hoặc đồng bộ repo trước.
- **DirectAdmin `rewrite_confs`** trong thời gian tách bản có thể xoá dòng include thêm tay. Khi đó macOS sẽ nhận manifest 1.0.3 thường. Nên dùng phần tuỳ biến của DirectAdmin, hoặc kiểm lại N4 sau mọi thao tác DirectAdmin.
- Kênh beta live vẫn còn `1.0.0-beta.5`. Quy tắc theo UA áp cho mọi bản trên macOS, kể cả beta, nên không ảnh hưởng.
- Proxy công ty có thể viết lại UA. Khi đó máy macOS sau proxy sẽ nhận bản thường, tức là thấy thông báo 1.0.3 và "Tải về" ra dmg 1.0.2. Bước P2 cho biết có xảy ra hay không.

## Câu hỏi còn mở

1. Ai thực hiện P1–P5 trên .239: remote-f2 hay remote-5f? Máy dev không có đường vào; cổng 22 bị từ chối. Có một cổng khác đang mở nhưng không có trong tài liệu, nên **không thử**.
2. Server block của office.hasontech.vn nằm trong tệp nào, và `root` có ở cấp server không? (P1)
3. Dùng phần tuỳ biến nginx của DirectAdmin hay thêm tay? Có lịch DirectAdmin nào tự rewrite cấu hình trong đêm nay không?
4. Kết quả đối chiếu UA trên access log .239 (P2) vẫn chưa có.
