#!/usr/bin/env bash
# Kiểm 33 mẫu BHXH (bhxh-*.ots/.ott) trong một gói đã giải nén trùng từng byte với templates/bhxh/ ở <ref>.
#   check-bhxh-templates.sh <repo> <ref> <thư mục gói đã giải nén>
# Giải nén (Linux, không chạy tệp nào trong gói):
#   msi:      msiextract -C <dir> <tệp.msi>
#   deb:      dpkg-deb -x <tệp.deb> <dir>
#   rpm:      mkdir <dir> && (cd <dir> && rpm2cpio <tệp.rpm> | cpio -idm --quiet)
#   AppImage: off=$(python3 -I -c 'import struct,sys;h=open(sys.argv[1],"rb").read(64);print(struct.unpack_from("<Q",h,0x28)[0]+struct.unpack_from("<H",h,0x3A)[0]*struct.unpack_from("<H",h,0x3C)[0])' <tệp>)
#             unsquashfs -q -o "$off" -d <dir> <tệp.AppImage>
#   dmg (trên Mac): hdiutil attach -readonly -nobrowse -mountpoint <dir> <tệp.dmg>; sau đó hdiutil detach <dir>
# Đã thử trên gói 1.0.5 (msi, deb, rpm, AppImage): 33/33.
set -euo pipefail
repo=${1:?repo} ref=${2:?ref} root=${3:?thư mục gói}
want=$(git -C "$repo" ls-tree --name-only "$ref:templates/bhxh/" | grep -E '^bhxh-.*\.ot[st]$')
n=0 bad=0
for f in $want; do
  exp=$(git -C "$repo" show "$ref:templates/bhxh/$f" | sha256sum | cut -d' ' -f1)
  mapfile -t got < <(find "$root" -type f -name "$f")
  if [ "${#got[@]}" -ne 1 ]; then echo "THIẾU/TRÙNG $f (${#got[@]} tệp)"; bad=$((bad+1)); continue; fi
  act=$(sha256sum "${got[0]}" | cut -d' ' -f1)
  if [ "$exp" = "$act" ]; then n=$((n+1)); else echo "KHÁC $f: gói $act, repo $exp"; bad=$((bad+1)); fi
done
echo "khớp $n/$(wc -w <<<"$want"), lỗi $bad"
[ "$bad" -eq 0 ] && [ "$n" -eq 33 ]
