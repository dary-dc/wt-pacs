#!/usr/bin/env bash
# A page at a phone's width, 360 CSS px, as served and with a CSS change appended, side by side: a style tried before it is written.
#   lab/devices/narrow_mockup.sh URL CSS OUTDIR   writes a.png (as served), b.png (with CSS) and ab.png; the page's scripts are left out
set -euo pipefail
[[ $# -eq 3 ]] || { sed -n '3s/^# *//p' "$0"; exit 2; }
url=$1 css=$(realpath "$2") out=$(realpath -m "$3")
mkdir -p "$out"
cp "$css" "$out/change.css"
browser() {
  nice -n 19 ionice -c3 podman run --rm --network host --shm-size 1g --security-opt label=disable -v "$out:$out" \
    mcr.microsoft.com/playwright:v1.56.1-noble sh -c 'exec /ms-playwright/chromium_headless_shell-*/chrome-linux/headless_shell --no-sandbox "$@"' sh "$@"
}
browser --virtual-time-budget=8000 --dump-dom "$url" 2>/dev/null >"$out/dom.html"
python3 -I - "$out" <<'E'
import re, sys
d = sys.argv[1]
page = re.sub(r"<script.*?</script>", "", open(d + "/dom.html").read(), flags=re.S)
open(d + "/a.html", "w").write(page)
open(d + "/b.html", "w").write(page.replace("</style>", open(d + "/change.css").read() + "</style>", 1))
E
for p in a b; do
  browser --hide-scrollbars --force-device-scale-factor=2 --window-size=360,1000 --screenshot="$out/$p.png" "file://$out/$p.html" 2>&1 | tail -1
done
python3 -I - "$out" <<'E'
import sys
from PIL import Image
d = sys.argv[1]
a, b = (Image.open(f"{d}/{x}.png").convert("RGB") for x in "ab")
pair = Image.new("RGB", (a.width * 2 + 40, a.height), (90, 90, 90))
pair.paste(a, (0, 0))
pair.paste(b, (a.width + 40, 0))
pair.save(d + "/ab.png")
print(d + "/ab.png")
E
