#!/usr/bin/env bash
# Each Android route's load and its relaunch, rounds in a seeded order, on a booted emulator with the app shell probe
# installed and serve.py and wt_server.py listening on the host: android.sh WEBVIEW_LABEL OUT_DIR HASH
# Rows land in OUT_DIR/rows.jsonl through serve.py; behaviour only, no time from an emulator is a phone's.
set -euo pipefail
LABEL=$1 OUT=$2 HASH=$3
ROUNDS="${ROUNDS:-3}"
SEED=20261224
SETTLE_S="${SETTLE_S:-30}"  # between a write and the stop: what a store holds after a kill within seconds is not this question
HOST=https://10.0.2.2:8443
APP=net.wtpacs.appshellprobe
FLAGS="_ --ignore-certificate-errors"
hash=$(python3 -I -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=""))' "$HASH")

url_of() {
  case $1 in
    A-app | A-app-fullscreen) echo "https://appassets.androidplatform.net/coop/features/features.html" ;;
    A-net) echo "$HOST/coop/features.html" ;;
    chrome) echo "$HOST/coop/features.html" ;;
  esac
}

launch() {
  local route=$1 url=$2
  if [[ $route == chrome ]]; then
    adb shell am force-stop "$BROWSER"
    adb shell am start -a android.intent.action.VIEW -d "'$url'" "$BROWSER" >/dev/null
  else
    adb shell am force-stop "$APP"
    adb shell am start -W -n "$APP/.MainActivity" --es url "'$url'" --ez fullscreen "$([[ $route == A-app-fullscreen ]] && echo true || echo false)" >/dev/null
  fi
}

wait_row() {
  local token=$1 phase=$2
  for _ in $(seq 240); do
    if python3 -I "$(dirname "$0")/has_row.py" "$OUT/rows.jsonl" "$token" "$phase"; then echo row; return; fi
    sleep 1
  done
  adb exec-out screencap -p >"$OUT/$token-$phase-timeout.png" || true
  echo timeout
}

run_route() {
  local route=$1 round=$2 label="$1/$LABEL" token="$1-$LABEL-$2" base
  [[ $route == chrome ]] && label=chrome-android
  base="$(url_of "$route")?route=$label&round=$round&token=$token&report=$HOST&wt=https://10.0.2.2:8444/wt&hash=$hash"
  [[ $route == A-app-fullscreen ]] && base+="&cases=fullscreen"
  launch "$route" "$base&phase=write"
  echo "$label round $round write: $(wait_row "$token" write)"
  [[ $route == A-app-fullscreen ]] && return
  sleep "$SETTLE_S"
  launch "$route" "$base&phase=read"
  echo "$label round $round read: $(wait_row "$token" read)"
}

adb shell "echo '$FLAGS' > /data/local/tmp/webview-command-line"
ROUTES=(A-app A-app-fullscreen A-net)
if [[ -n ${CHROME:-} ]]; then
  BROWSER=$(python3 -I "$(dirname "$0")/../../phone/devtools.py" --adb adb package)
  if adb shell pm path "$BROWSER" | grep -q package:; then
    adb shell "echo '_ --ignore-certificate-errors --disable-fre --no-default-browser-check --no-first-run' > /data/local/tmp/chrome-command-line"
    ROUTES+=(chrome)
  fi
fi
for round in $(seq "$ROUNDS"); do
  for route in $(python3 -I -c 'import random, sys; c = sys.argv[2:]; random.Random(int(sys.argv[1])).shuffle(c); print(*c)' \
    $((SEED + round)) "${ROUTES[@]}"); do
    run_route "$route" "$round"
  done
done
