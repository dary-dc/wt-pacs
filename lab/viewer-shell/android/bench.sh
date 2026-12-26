#!/usr/bin/env bash
# Cell 1's static bench in Chrome and in the shell's WebView, the loads in the pre-registered order, each load's
# result in OUT/<k>-<arm>.json: docs/native/evidence/decoders-in-app-shell.md.
#   lab/viewer-shell/android/bench.sh BENCH_DIR   BENCH_DIR: lab/devices/make_static_bench.sh's OUT, made at
#   claude/middle-phone-bench; adb on PATH; APK= the shell to install; REPS= (3); ORDER= (chrome webview chrome);
#   CHROME= the browser's package, needed on a phone: lab/phone/README.md §Which browser DevTools reaches
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
BENCH="$(cd "$1" && pwd)"
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
PKG=net.wtpacs.viewershell PORT=8770 DEVTOOLS=9223
DEVTOOLS_PY=(python3 -I "$ROOT/lab/phone/devtools.py" --adb adb --port "$DEVTOOLS")
CHROME=$("${DEVTOOLS_PY[@]}" ${CHROME:+--package "$CHROME"} package)
REPS=${REPS:-3} DEADLINE=${DEADLINE:-3600} ORDER=${ORDER:-chrome webview chrome}

python3 -I "$HERE/bench_host.py" "$BENCH" "$PORT" >"$OUT/bench-host.out" 2>"$OUT/bench-host.log" &
HOST=$!
trap 'kill "$HOST" 2>/dev/null || true; adb reverse --remove "tcp:$PORT" || true; adb shell svc power stayon false || true
  adb shell am clear-debug-app || true' EXIT
until grep -q '^port=' "$OUT/bench-host.out"; do kill -0 "$HOST" || { cat "$OUT/bench-host.log"; exit 1; }; sleep 0.2; done
adb reverse "tcp:$PORT" "tcp:$PORT"
if [[ -n ${APK:-} ]]; then adb install -r "$APK" >/dev/null; fi
adb shell svc power stayon true
adb shell "echo '_ --disable-fre --no-default-browser-check --no-first-run' > /data/local/tmp/chrome-command-line"
adb shell am set-debug-app --persistent "$CHROME"
{
  adb shell dumpsys webviewupdate | grep -m1 -i 'current webview package'
  adb shell dumpsys package "$CHROME" | grep -m1 versionName
} | tee "$OUT/bench-versions.txt"

battery() { adb shell dumpsys battery | grep -E '^ *(status|level|temperature):' | tr -d '\r' | sed "s/^ */$1 /"; }

k=0
for arm in $ORDER; do
  k=$((k + 1))
  nonce="load-$k-$(date +%s)"
  page="/lab/devices/static-bench.html?run=1&reps=$REPS&load=$nonce"
  adb shell am force-stop "$CHROME"
  adb shell am force-stop "$PKG"
  battery before >"$OUT/$k-$arm-battery.txt"
  case $arm in
    chrome)
      adb shell "am start -a android.intent.action.VIEW -d 'http://127.0.0.1:$PORT$page' -n $CHROME/com.google.android.apps.chrome.Main" >/dev/null
      "${DEVTOOLS_PY[@]}" --package "$CHROME" forward ;;
    webview)
      adb shell "am start -W -n $PKG/.MainActivity --es url 'http://127.0.0.1:$PORT$page' --es visit page" >/dev/null
      adb forward "tcp:$DEVTOOLS" "localabstract:webview_devtools_remote_$(adb shell pidof "$PKG" | tr -d '\r')" >/dev/null ;;
  esac
  python3 -I "$HERE/bench.py" "$ROOT" "$DEVTOOLS" "$nonce" "$DEADLINE" >"$OUT/$k-$arm.json"
  adb forward --remove "tcp:$DEVTOOLS"
  battery after >>"$OUT/$k-$arm-battery.txt"
  adb shell am force-stop "$([[ $arm == chrome ]] && echo "$CHROME" || echo "$PKG")"
  echo "load $k $arm: $(head -c 200 "$OUT/$k-$arm.json")"
done
