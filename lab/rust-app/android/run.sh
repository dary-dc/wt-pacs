#!/usr/bin/env bash
# The visits of docs/native/evidence/rust-app.md on the booted emulator: each visit's steps in OUT/<visit>/<step>/,
# each with the app's rows, its last paint and a screenshot.
#   lab/rust-app/android/run.sh SERIES.sbnd METADATA.json APK    adb on PATH; series-server built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 APK=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
PKG=net.wtpacs.rustapp
ACTIVITY=$PKG/android.app.NativeActivity

source "$ROOT/lab/compose-app/serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true; adb shell svc wifi enable || true' EXIT
serve "$SBND" "$METADATA" "$OUT" 10.0.2.2
python3 -I "$ROOT/lab/devices/aligned_16k.py" "$APK"
adb install -r "$APK" >/dev/null
adb shell settings put global hide_error_dialogs 1
adb shell settings put system accelerometer_rotation 0

# The emulator's own "System UI isn't responding" dialog took the first visit's swipe in the first run.
calm() { adb shell am broadcast -a android.intent.action.CLOSE_SYSTEM_DIALOGS >/dev/null 2>&1 || true; }
app_file() { adb exec-out run-as "$PKG" cat "files/$1" 2>/dev/null; }
rows() { app_file rows.json; }
# A Python test of the rows, polled until it holds or SECONDS pass.
until_rows() {
  local test=$1 seconds=$2
  for _ in $(seq "$seconds"); do
    rows | python3 -c "import json,sys; r=json.load(sys.stdin); rows=r['rows']; layout=r['layout']; sys.exit(0 if ($test) else 1)" 2>/dev/null && return 0
    sleep 1
  done
  return 1
}
keep() {
  local dir=$1/$2
  mkdir -p "$dir"
  calm
  sleep 1
  adb exec-out screencap -p >"$dir/screen.png"
  for f in rows.json last.rgba last.samples error.txt; do app_file "$f" >"$dir/$f" || rm -f "$dir/$f"; done
  [[ -s $dir/error.txt ]] || rm -f "$dir/error.txt"
  echo "$(date -u +%T) $2: $(dumpsys_default)" >>"$1/steps.log"
}
dumpsys_default() { adb shell dumpsys connectivity | grep -m1 -oE 'Active default network: [0-9]+' || true; }
slider() { rows | python3 -c "import json,sys; s=json.load(sys.stdin)['layout']['slider']; print(int(s['x0']), int(s['x1']), int(s['y']))"; }

# The app started afresh with visit.json and EXTRA over it.
start() {
  local extra=$1
  adb shell am force-stop "$PKG"
  adb shell pm clear "$PKG" >/dev/null
  adb shell svc wifi enable
  adb shell settings put system user_rotation 0
  sleep 5
  adb shell "run-as $PKG mkdir -p files"
  python3 -c "import json,sys; v=json.load(open(sys.argv[1])); v.update(json.loads(sys.argv[2])); print(json.dumps(v))" "$OUT/visit.json" "$extra" |
    adb shell "run-as $PKG sh -c 'cat > files/visit.json'"
  adb logcat -c || true
  adb shell am start -W -n "$ACTIVITY" >/dev/null
}

visit() {
  local name=$1 dir="$OUT/$1"
  mkdir -p "$dir"
  start "$2"

  until_rows "any(r.get('paint') == 0 for r in rows)" 180 || echo "no first paint within 180 s" >>"$dir/timeout.txt"
  keep "$dir" first
  until_rows "sum(1 for r in rows if 'frame' in r) >= $(python3 -c "import json; print(json.load(open('$METADATA'))['frameCount'])")" 300 ||
    echo "not every frame within 300 s" >>"$dir/timeout.txt"
  keep "$dir" fill

  # While the session is still up: an idle viewer lets it go (view.rs sessions), and the word then dials nothing.
  echo "$(date -u +%T) wifi off: $(dumpsys_default)" >>"$dir/steps.log"
  adb shell svc wifi disable
  sleep 20
  echo "$(date -u +%T) wifi on: $(dumpsys_default)" >>"$dir/steps.log"
  adb shell svc wifi enable
  sleep 20
  keep "$dir" network

  calm
  read -r x0 x1 y < <(slider)
  adb shell input swipe $((x0 + 8)) "$y" $(((x0 + x1) / 2)) "$y" 800
  sleep 4
  keep "$dir" drag
  adb shell input tap $((x0 + (x1 - x0) * 3 / 4)) "$y"
  sleep 4
  keep "$dir" tap

  adb shell input keyevent KEYCODE_HOME
  sleep 4
  adb shell am start -W -n "$ACTIVITY" >/dev/null
  sleep 4
  keep "$dir" return

  adb shell settings put system user_rotation 1
  sleep 6
  keep "$dir" rotate
  adb shell settings put system user_rotation 0
  sleep 6

  timeout 30 adb logcat -d -s AndroidRuntime:E RustStdoutStderr:V >"$dir/logcat.txt" 2>&1 || true
  echo "$name: $(head -c 200 "$dir/network/rows.json" 2>/dev/null || echo none)"
}

sleep 60
calm
visit alter '{"alter": true}'
visit deaf '{"deaf": true}'
visit plain '{}'

# Reported, not a check: the frame fitted to the square, upright and turned.
mkdir -p "$OUT/fit"
start '{"fit": true}'
until_rows "any(r.get('paint') == 0 for r in rows)" 180 || echo "no first paint within 180 s" >>"$OUT/fit/timeout.txt"
keep "$OUT/fit" first
adb shell settings put system user_rotation 1
sleep 6
keep "$OUT/fit" rotate
adb shell settings put system user_rotation 0
