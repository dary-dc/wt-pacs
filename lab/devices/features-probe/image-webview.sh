#!/usr/bin/env bash
# The WebView an Android SDK system image ships, read without booting: image-webview.sh TAG FILE AAPT
# prints: tag file build-date partition apk-path package versionName sha256[:16]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
tag=$1 f=$2 aapt=$3
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT; cd "$w"
curl -sf -o img.zip "https://dl.google.com/android/repository/sys-img/$tag/$f"
unzip -q img.zip x86_64/system.img x86_64/build.prop && rm img.zip
date=$(sed -n 's/^ro.build.date=//p' x86_64/build.prop | tr ' ' _)
python3 -I "$HERE/super_partitions.py" x86_64/system.img | grep -E '^(system|system_ext|product) ' |
  while read -r name off len; do
    dd if=x86_64/system.img of="$name.img" bs=1M iflag=skip_bytes,count_bytes skip="$off" count="$len" status=none
  done
rm x86_64/system.img
for img in *.img; do
  mkdir "x.$img"
  if file "$img" | grep -q EROFS; then fsck.erofs --extract="x.$img" "$img" >/dev/null
  else debugfs -R "rdump / x.$img" "$img" >/dev/null 2>&1; fi
  (cd "x.$img" && find . -ipath '*webview*' \( -name '*.apk' -o -name '*.apk.gz' \) ! -ipath '*overlay*') |
    while read -r p; do
      a="x.$img/$p"; case $a in *.gz) gunzip "$a"; a=${a%.gz}; p=${p%.gz};; esac
      v=$("$aapt" dump badging "$a" | sed -nE "1s/.*name='([^']*)'.*versionName='([^']*)'.*/\1 \2/p")
      echo "$tag $f $date ${img%.img} ${p#.} $v $(sha256sum "$a" | cut -c1-16)"
    done
  rm -rf "x.$img" "$img"
done
