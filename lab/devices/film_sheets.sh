#!/usr/bin/env bash
# A phone's screen recording as frames and contact sheets of 2 × 10, to check a film without watching it.
#   lab/devices/film_sheets.sh VIDEO OUTDIR [RATE]   RATE in frames a second as a fraction, 1/2 by default (a frame every 2 s)
set -euo pipefail
[[ $# -ge 2 ]] || { sed -n '3s/^# *//p' "$0"; exit 2; }
video=$1 out=$2 rate=${3:-1/2}
mkdir -p "$out"
rm -f "$out"/f[0-9]*.png "$out"/sheet[0-9]*.png
gst-launch-1.0 -q filesrc location="$video" ! decodebin ! videoconvert ! videorate ! "video/x-raw,framerate=$rate" \
  ! videoscale ! video/x-raw,width=270,height=584 ! pngenc ! multifilesink location="$out/f%04d.png"
python3 -I - "$out" <<'E'
import glob, sys
from PIL import Image
d = sys.argv[1]
frames = sorted(glob.glob(d + "/f[0-9]*.png"))
print(len(frames), "frames")
for p in range(0, len(frames), 20):
    some = frames[p:p + 20]
    w, h = Image.open(some[0]).size
    sheet = Image.new("RGB", (10 * w, 2 * h))
    for i, f in enumerate(some):
        sheet.paste(Image.open(f).convert("RGB"), ((i % 10) * w, (i // 10) * h))
    sheet.save(f"{d}/sheet{p // 20}.png")
    print(f"{d}/sheet{p // 20}.png")
E
