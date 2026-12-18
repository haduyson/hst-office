#!/usr/bin/env python3
"""Chỉ ĐẾM (không sửa gì) số dòng log từ máy nội bộ trên .239, theo nhóm đường dẫn, để ước lượng phần dữ liệu cũ bị lẫn.
Chạy trên .239 sau khi đã đặt hst_internal_ips.py cạnh script đếm và tạo /etc/hst/internal-ips.conf:
    python3 count-internal-log-lines.py /var/log/nginx/<log office.hasontech.vn>*
In ra số dòng, không in IP."""
import collections
import gzip
import re
import sys

sys.path.insert(0, "/usr/local/lib/hst")
from hst_internal_ips import is_internal, load_internal  # noqa: E402

networks = load_internal()
if not networks:
    sys.exit("Chưa có /etc/hst/internal-ips.conf")
request = re.compile(r'"[A-Z]+ (/[^ ?"]*)')
total, internal = collections.Counter(), collections.Counter()
for path in sys.argv[1:]:
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", errors="replace") as handle:
        for line in handle:
            match = request.search(line)
            group = "/".join(match.group(1).split("/")[:3]) if match else "(khác)"
            total[group] += 1
            if is_internal(line.split(" ", 1)[0], networks):
                internal[group] += 1
for group, count in internal.most_common(40):
    print(f"{group}\tnội bộ={count}\ttổng={total[group]}")
