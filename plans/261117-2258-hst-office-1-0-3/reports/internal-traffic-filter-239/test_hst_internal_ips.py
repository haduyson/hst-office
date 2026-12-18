"""Chạy: python3 -m pytest -q test_hst_internal_ips.py  (hoặc python3 test_hst_internal_ips.py). Chỉ dùng IP tài liệu."""
import os
import tempfile

from hst_internal_ips import is_internal, load_internal, parse_networks

NETS = parse_networks("# văn phòng\nHST_INTERNAL_IPS=198.51.100.0/24,203.0.113.7\n2001:db8:1::/48 sai/99\n")


def test_match():
    cases = {"198.51.100.0": True, "198.51.100.255": True, "198.51.101.1": False, "203.0.113.7": True, "203.0.113.8": False,
             "::ffff:198.51.100.9": True, "2001:db8:1::5": True, "2001:db8:2::1": False, "": False, None: False, "-": False}
    for ip, expected in cases.items():
        assert is_internal(ip, NETS) is expected, ip
    assert len(NETS) == 3


def test_missing_file_means_no_filter():
    assert load_internal("/nonexistent/internal-ips.conf") == ()
    with tempfile.NamedTemporaryFile("w", delete=False) as handle:
        handle.write("HST_INTERNAL_IPS=10.0.0.0/8\n")
    try:
        assert is_internal("10.1.2.3", load_internal(handle.name))
    finally:
        os.unlink(handle.name)


if __name__ == "__main__":
    test_match(); test_missing_file_means_no_filter(); print("ok")
