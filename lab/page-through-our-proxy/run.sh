#!/usr/bin/env bash
# Every unit of visit.py's plan on the booted emulator, the release's images up once: docs/app/evidence/page-through-our-proxy.md §2.
#   RELEASE_DIR=DIR TLS_DIR=DIR NO_TLS=DIR STUDIES=DIR SERIES=ID RELAY=host-binary RELAY_PHONE=android-binary APK=FILE SEED=S \
#     [ROUNDS=3] lab/page-through-our-proxy/run.sh OUT
#   adb on PATH; images wt-pacs-server:latest and wt-pacs-web:latest built from RELEASE_DIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
PKG=net.wtpacs.proxiedpage
P=wtpacs
DEVTOOLS=9333
PROXY=http://127.0.0.1:8118
ALTER_AT=100000

c=(docker compose -p $P -f "$RELEASE_DIR/deploy/compose.yml" -f "$HERE/../release-on-android/compose.hash.yml")
WT_URL=https://10.0.2.2:4433/ WS_URL=wss://10.0.2.2/ VISIT_REPORTS=0 "${c[@]}" up -d --wait --no-build > /dev/null
"$RELAY" server --listen 0.0.0.0:4434 --target 127.0.0.1:443 > "$OUT/relay-server.out" 2> "$OUT/relay-server.log" &
SERVER_END=$!
trap 'kill $SERVER_END 2>/dev/null || true; "${c[@]}" logs --no-color > "$OUT/compose.log" 2>&1 || true; "${c[@]}" down -v > /dev/null 2>&1 || true' EXIT
for _ in $(seq 20); do grep -q cert_sha256= "$OUT/relay-server.out" && break; sleep 0.5; done
PIN=$(sed -n 's/^cert_sha256=//p' "$OUT/relay-server.out")

adb push "$RELAY_PHONE" /data/local/tmp/page-relay > /dev/null
adb shell chmod 755 /data/local/tmp/page-relay
adb install -r "$APK" > /dev/null
adb shell dumpsys package com.google.android.webview | grep -m1 versionName | tr -d ' ' > "$OUT/webview.txt" || true

counts() {
  local ws wt tunnels moves
  ws=$(docker logs $P-web-1 2>&1 | grep -cE '"GET /id/[^ ]* HTTP/1.1" 101' || true)
  wt=$(docker logs $P-server-1 2>&1 | grep -c 'session path' || true)
  tunnels=$(grep -cE 'stream (closed|ended)' "$OUT/relay-server.log" || true)
  moves=$(grep -c 'peer moved' "$OUT/relay-server.log" || true)
  printf '{"websocket": %d, "webtransport": %d, "tunnels": %d, "moves": %d}\n' "$ws" "$wt" "$tunnels" "$moves"
}
export -f counts
export P OUT

phone_end() {
  adb shell 'pkill -f /data/local/tmp/page-relay' > /dev/null 2>&1 || true
  adb shell "nohup /data/local/tmp/page-relay phone --listen 127.0.0.1:8118 --server 10.0.2.2:4434 --cert-sha256 $PIN \
    --origin 10.0.2.2:443 $* > /data/local/tmp/relay-phone.log 2>&1 &"
  for _ in $(seq 20); do adb shell cat /data/local/tmp/relay-phone.log 2>/dev/null | grep -q 'phone end on' && return; sleep 0.5; done
  echo "the phone end did not start"; adb shell cat /data/local/tmp/relay-phone.log; return 1
}

python3 "$HERE/visit.py" plan --seed "$SEED" --rounds "${ROUNDS:-3}" > "$OUT/plan.jsonl"
k=0
while read -r -u 3 unit; do
  k=$((k + 1))
  read -r arm mutant < <(python3 -c 'import json,sys; u=json.loads(sys.argv[1]); print(u["arm"], u["mutant"] or "-")' "$unit")
  phone_end $([[ $mutant == alter ]] && echo "--alter-byte $ALTER_AT")
  extra=()
  [[ $arm == proxied && $mutant != unused ]] && extra=(--es proxy "$PROXY")
  adb shell pm clear $PKG > /dev/null
  adb logcat -c
  adb shell am start -W -n $PKG/.MainActivity "${extra[@]}" > /dev/null
  for _ in $(seq 40); do adb logcat -d -s proxied-page | grep -qE 'proxy (set|none)' && break; sleep 0.5; done
  pid=$(adb shell pidof $PKG | tr -d '\r')
  adb forward --remove-all; adb forward tcp:$DEVTOOLS "localabstract:webview_devtools_remote_$pid" > /dev/null
  echo "unit $k: $unit"
  timeout 900 python3 "$HERE/visit.py" unit --port $DEVTOOLS --url "https://10.0.2.2/?preset=nearby" --unit "$unit" \
    --out "$OUT/rows.jsonl" --adb "$(command -v adb)" --counts 'bash -c counts' || echo "unit $k: driver exited $?"
  adb shell svc wifi enable
  adb shell cat /data/local/tmp/relay-phone.log > "$OUT/relay-phone-$k.log" 2>/dev/null || true
  adb logcat -d -s proxied-page chromium > "$OUT/logcat-$k.txt" 2>/dev/null || true
done 3< "$OUT/plan.jsonl"
python3 "$HERE/visit.py" read "$OUT/rows.jsonl" | tee "$OUT/summary.txt"
