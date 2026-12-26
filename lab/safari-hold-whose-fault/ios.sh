#!/usr/bin/env bash
# The smallest page and three.js's example in Safari on every iOS simulator runtime the image holds, each round a new
# Safari, the simulator's own screen read every 2 s, its WebKit log kept. Writes ios/. docs/client/evidence/safari-hold-whose-fault.md §5
set -euo pipefail
cd "$(dirname "$0")/../.."
HERE=lab/safari-hold-whose-fault
OUT=$HERE/ios
ROUNDS=${ROUNDS:-3}
rm -rf "$OUT" && mkdir -p "$OUT"
{ sw_vers; xcodebuild -version; } > "$OUT/where.txt" 2>&1
"$HERE/three.sh" "$OUT/three" >> "$OUT/where.txt"
python3 -m http.server 8770 --bind 127.0.0.1 --directory . > "$OUT/page-smallest.log" 2>&1 &
PIDS=$!
python3 -m http.server 8771 --bind 127.0.0.1 --directory "$OUT/three" > "$OUT/page-three.log" 2>&1 &
PIDS="$PIDS $!"
DEVICE=
trap 'kill $PIDS 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
for port in 8770 8771; do for _ in $(seq 60); do curl -sf -o /dev/null "http://127.0.0.1:$port/" && break; sleep 1; done; done

# Each available iOS runtime, with the first iPhone it supports: "<runtime id> <device type id> <version>".
xcrun simctl list runtimes -j | python3 -c '
import json, sys
for r in json.load(sys.stdin)["runtimes"]:
    phones = [d["identifier"] for d in r.get("supportedDeviceTypes", []) if d.get("productFamily") == "iPhone"]
    if r.get("platform") == "iOS" and r.get("isAvailable") and phones:
        print(r["identifier"], phones[0], r["version"])' > "$OUT/runtimes.txt"
cat "$OUT/runtimes.txt" >> "$OUT/where.txt"

while read -r runtime phone version; do
  DEVICE=$(xcrun simctl create hold-check "$phone" "$runtime")
  xcrun simctl boot "$DEVICE"
  xcrun simctl bootstatus "$DEVICE" -b > /dev/null
  # A new simulator's first Safari can outlast openurl's own timeout: launched once before the rounds.
  xcrun simctl launch "$DEVICE" com.apple.mobilesafari > /dev/null && sleep 20 && xcrun simctl terminate "$DEVICE" com.apple.mobilesafari || true
  order=$(python3 -c "import random; o=[a for r in range($ROUNDS) for a in ('smallest','three')]; random.Random(1226).shuffle(o); print(' '.join(o))")
  k=0
  for arm in $order; do
    dir="$OUT/ios-$version/$arm-$k"
    mkdir -p "$dir"
    since=$(date '+%Y-%m-%d %H:%M:%S')
    url=$([[ $arm == smallest ]] && echo "http://127.0.0.1:8770/$HERE/smallest.html?auto&round=$k" || echo "http://127.0.0.1:8771/examples/webgl_worker_offscreencanvas.html?round=$k")
    opened=$(python3 -c 'import time; print(time.time())')
    if ! xcrun simctl openurl "$DEVICE" "$url" 2> "$dir/openurl.err"; then
      echo "$version $arm $k: void, $(tail -1 "$dir/openurl.err")"
      xcrun simctl terminate "$DEVICE" com.apple.mobilesafari || true
      k=$((k + 1))
      continue
    fi
    # simctl's screenshots took 3 to 60 s each on the runner: two early, two after the hold would have ended.
    for s in 1 2 wait 3 4; do
      [[ $s == wait ]] && { sleep 25; continue; }
      t=$(python3 -c "import time; print(round(time.time() - $opened, 2))")
      xcrun simctl io "$DEVICE" screenshot "$dir/shot-$s-$t.png" > /dev/null 2>&1 || true
    done
    sleep 5
    { grep -o "report?round=$k&events=[^ ]*" "$OUT/page-smallest.log" || true; } | tail -1 \
      | python3 -c 'import sys, urllib.parse; q = sys.stdin.read().strip(); print(urllib.parse.unquote(q.split("events=", 1)[1]) if q else "")' > "$dir/page.json"
    xcrun simctl spawn "$DEVICE" log show --start "$since" --style compact \
      --predicate 'process BEGINSWITH "com.apple.WebKit" OR process == "MobileSafari"' 2>&1 \
      | grep -Ei "unresponsive|sendSync|send - failed|timeout|timed out|terminat|GPUProcess|lost|WebGL|Placeholder|IOSurface" \
      | tail -400 > "$dir/log.txt" || true
    xcrun simctl terminate "$DEVICE" com.apple.mobilesafari || true
    echo "$version $arm $k: $(grep -c FlushContextSync "$dir/log.txt") failed flushes, $(grep -c 'became unresponsive' "$dir/log.txt") unresponsive"
    k=$((k + 1))
  done
  xcrun simctl delete "$DEVICE" || true
  DEVICE=
done < <(grep -E "${RUNTIMES:-.}" "$OUT/runtimes.txt")
python3 "$HERE/ios_summary.py" "$OUT" | tee "$OUT/summary.txt"
