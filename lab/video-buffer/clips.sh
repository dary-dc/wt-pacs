#!/usr/bin/env bash
# The cell's clips from fetched frames (usb_cine, usb_cine_long: 512 × 512, 8-bit luma, 25 a second), and its page.
set -euo pipefail
data=$1 www=$2 crf=${CRF:-20}
here=$(dirname "$0")
mkdir -p "$www"
encode() {
  cat "$data/$1"/*.raw | ffmpeg -hide_banner -loglevel error -f rawvideo -pix_fmt gray -s 512x512 -r 25 -i - \
    -pix_fmt yuv420p -c:v libsvtav1 -svtav1-params keyint=8:lp=2 -crf "$crf" -movflags "$3" -y "$www/$2"
}
encode usb_cine cine.mp4 +faststart
encode usb_cine cine-frag.mp4 frag_keyframe+empty_moov+default_base_moof
encode usb_cine_long long-frag.mp4 frag_keyframe+empty_moov+default_base_moof
cp "$here/cell.html" "$www/"
ls -l "$www"
