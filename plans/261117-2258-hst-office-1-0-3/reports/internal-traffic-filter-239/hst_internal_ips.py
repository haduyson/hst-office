#!/usr/bin/env python3
"""IP máy nội bộ HST cho bộ đếm trên office.hasontech.vn (.239): lượt nội bộ vẫn được phục vụ, chỉ không đếm.

Đặt cạnh /usr/local/lib/hst/hst-office-downloads.py (cùng thư mục) và import:
    from hst_internal_ips import load_internal, is_internal
    INTERNAL = load_internal()            # một lần khi script chạy
    ... trong vòng đọc từng dòng log, ngay sau khi tách được IP khách:
    if is_internal(ip, INTERNAL): continue
Tệp cấu hình: /etc/hst/internal-ips.conf (root, 600), cùng định dạng với .158:
    HST_INTERNAL_IPS=a.b.c.d/32,e.f.g.h/32
(một hoặc nhiều dòng, phân tách bằng dấu phẩy hoặc khoảng trắng; dòng '#' là ghi chú). Thiếu tệp thì không lọc gì.
"""
import ipaddress
import re
import sys

CONF = "/etc/hst/internal-ips.conf"


def parse_networks(text):
    networks = []
    for line in (text or "").splitlines():
        line = line.split("#", 1)[0].strip()
        if line.startswith("HST_INTERNAL_IPS="):
            line = line[len("HST_INTERNAL_IPS="):].strip().strip('"').strip("'")
        for item in re.split(r"[\s,]+", line):
            if not item:
                continue
            try:
                networks.append(ipaddress.ip_network(item, strict=False))
            except ValueError:
                print("hst_internal_ips: bỏ qua một mục không phải IP/CIDR", file=sys.stderr)
    return tuple(networks)


def load_internal(path=CONF):
    try:
        with open(path, encoding="utf-8") as handle:
            return parse_networks(handle.read())
    except FileNotFoundError:
        return ()


def is_internal(ip, networks):
    if not ip or not networks:
        return False
    try:
        address = ipaddress.ip_address(ip.strip())
    except ValueError:
        return False
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped:
        address = address.ipv4_mapped
    return any(address.version == net.version and address in net for net in networks)
