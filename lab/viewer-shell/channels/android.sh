#!/usr/bin/env bash
# The channels visit on the booted emulator: docs/app/evidence/port-to-worker.md. Writes OUT/android.json.
#   lab/viewer-shell/channels/android.sh   adb on PATH; GRADLE= the gradle command
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
PKG=net.wtpacs.viewershell

mkdir -p "$OUT/site/channels" "$OUT/drive"
cp "$HERE"/{index.html,page.js,worker.js} "$OUT/site/channels/"
python3 -I "$HERE/schedule.py" android >"$OUT/site/channels/schedule.json"
cp "$HERE/../drive.js" "$OUT/drive/"
(cd "$HERE/../android" && SITE="$OUT/site" DRIVE="$OUT/drive" $GRADLE assembleDebug)
adb install -r "$HERE/../android/app/build/outputs/apk/debug/app-debug.apk" >/dev/null
adb shell "am start -W -S -n $PKG/.MainActivity --es page /channels/index.html --es visit channels" >/dev/null

for _ in $(seq 900); do
  if adb exec-out run-as "$PKG" cat files/channels.json >"$OUT/android.json" 2>/dev/null && [[ $(head -c 1 "$OUT/android.json") == '{' ]]; then
    echo "android: $(wc -c <"$OUT/android.json") B"
    exit 0
  fi
  sleep 1
done
adb exec-out run-as "$PKG" cat files/progress.json >"$OUT/android.json" 2>/dev/null || echo '{}' >"$OUT/android.json"
echo "android: timed out" >&2
exit 1
