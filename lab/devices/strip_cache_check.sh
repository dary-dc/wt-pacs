#!/usr/bin/env bash
# The strip on the phone, by injected touches: slices left behind turn blue, and after Chrome is closed and the page opened again they are
# blue from the start, read from the cache. Six screenshots and a sheet of them; the counts are read by eye.
#   lab/devices/strip_cache_check.sh OUTDIR [URL]   the viewer served to the phone over adb reverse; the phone unlocked, then hands off
set -euo pipefail
[[ $# -ge 1 ]] || { sed -n '4s/^# *//p' "$0"; exit 2; }
ADB=${ADB:-$(command -v adb || echo "$HOME/opt/platform-tools/adb")}
out=$1 url=${2:-'http://127.0.0.1:8765/?series=dbts_b1-q8-g1&strip=1&metrics=1'}
mkdir -p "$out"
rm -f "$out"/s-*.png

open_page() { "$ADB" shell "am start -a android.intent.action.VIEW -d '$url' -e com.android.browser.application_id wtpacs.check com.android.chrome" >/dev/null 2>&1; }
shot() { "$ADB" exec-out screencap -p >"$out/s-$1.png"; }
temperature() { "$ADB" shell dumpsys battery | grep -m1 '^  temperature' | tr -dc 0-9 | awk '{ print $1 / 10 " C" }'; }

echo "waiting for the phone to be unlocked and awake"
until [[ $("$ADB" shell 'dumpsys window | grep -c mDreamingLockscreen=true' 2>/dev/null | tr -d '\r') == 0 ]] \
  && "$ADB" shell dumpsys power | grep -q mWakefulness=Awake; do sleep 2; done
sleep 2
echo "start $(date -u +%H:%M:%SZ), $(temperature)"
open_page; sleep 7; shot 1-open
# Swipes in device pixels of a 1080 × 2340 screen; a finger moving down goes to the next slices.
"$ADB" shell input swipe 400 780 400 1500 5000; sleep 3; shot 2-ahead
"$ADB" shell input swipe 400 1500 400 780 5000; sleep 3; shot 3-back
"$ADB" shell input tap 400 900; sleep 1; shot 4-panel
"$ADB" shell am force-stop com.android.chrome; sleep 1
open_page; sleep 2; shot 5-reopen-2s; sleep 4; shot 6-reopen-6s
echo "end $(date -u +%H:%M:%SZ), $(temperature)"
python3 -I - "$out" <<'E'
import glob, sys
from PIL import Image
d = sys.argv[1]
shots = sorted(glob.glob(d + "/s-*.png"))
w, h = 540, 1170
sheet = Image.new("RGB", (3 * w + 40, 2 * h + 20), (90, 90, 90))
for i, f in enumerate(shots):
    sheet.paste(Image.open(f).convert("RGB").resize((w, h)), ((i % 3) * (w + 20), (i // 3) * (h + 20)))
sheet.save(d + "/sheet.png")
print(d + "/sheet.png")
E
