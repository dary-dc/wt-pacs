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
rows_count() { rows | python3 -c "import json,sys; print(len(json.load(sys.stdin)['rows']))"; }
scale() { rows | python3 -c "import json,sys; print(json.load(sys.stdin)['layout']['scale'])"; }

# The drag's arms (docs/native/evidence/rust-app.md §The drag): each from 0, from the track's left end (the trial's
# start), the thumb's centre or a quarter of the track, to three quarters; by `input swipe` over PACE ms or by `input
# motionevent` (eight moves PACE s apart); in the order SEED gives. The navigation is the visit's: switching it
# relaunches the activity (the try of 2026-12-25 21:00).
navigation() { adb shell cmd overlay enable-exclusive --category "com.android.internal.systemui.navbar.$1" </dev/null; sleep 6; }
drags() {
  local dir=$1/drags seed=$2
  mkdir -p "$dir"
  local upright=
  for _ in $(seq 30); do upright=$(upright_slider) && break; sleep 1; done
  [[ -n $upright ]] || { echo "not upright within 30 s" >>"$dir/timeout.txt"; upright=$(slider); }
  read -r x0 x1 y <<<"$upright"
  local -A at=([edge]=$((x0 + 8)) [thumb]=$((x0 + $(python3 -c "print(round(10 * $(scale)))"))) [track]=$((x0 + (x1 - x0) / 4)))
  local end=$((x0 + (x1 - x0) * 3 / 4))
  python3 -c "
import itertools, random
a = [f'{f} {s} {p}' for f, (s, p) in itertools.product(('edge', 'thumb', 'track'),
     [('swipe', 200), ('swipe', 800), ('swipe', 3000), ('motion', 0), ('motion', 0.3)])]
random.Random($seed).shuffle(a)
if '${REVIEW_SEED:-}':
    r = random.Random('${REVIEW_SEED:-}-$seed')
    a = [f'{r.randint($x0 + 4, $x0 + ($x1 - $x0) // 2)} ' + r.choice(
         [f'swipe {r.randint(150, 3500)}'] * 2 + [f'motion {round(r.uniform(0, 0.5), 2)}']) for _ in range(15)]
print('\\n'.join(a))" >"$dir/order.txt"
  mapfile -t arms <"$dir/order.txt"
  adb shell dumpsys window </dev/null | grep -i -m4 "exclusion" >"$dir/window.txt" || true
  for arm in "${arms[@]}"; do
    read -r from source pace <<<"$arm"
    calm
    adb shell input tap $((x0 + 1)) "$y"
    sleep 3
    local start=${at[$from]:-$from} n0 mode
    n0=$(rows_count)
    mode=$(adb shell settings get secure navigation_mode </dev/null | tr -d '\r')
    if [[ $source == swipe ]]; then
      adb shell input swipe "$start" "$y" "$end" "$y" "$pace"
    else
      adb shell input motionevent DOWN "$start" "$y"
      for i in 1 2 3 4 5 6 7 8; do
        sleep "$pace"
        adb shell input motionevent MOVE $((start + (end - start) * i / 8)) "$y"
      done
      adb shell input motionevent UP "$end" "$y"
    fi
    sleep 4
    printf '{"mode":"%s","from":"%s","source":"%s","pace":%s,"x":[%d,%d],"y":%d,"rows":[%d,%d]}\n' \
      "$mode" "$from" "$source" "$pace" "$start" "$end" "$y" "$n0" "$(rows_count)" >>"$dir/arms.jsonl"
  done
  keep "$1" drags
}

slider() { rows | python3 -c "import json,sys; s=json.load(sys.stdin)['layout']['slider']; print(int(s['x0']), int(s['x1']), int(s['y']))"; }
# The slider of one layout whose window and slider are both upright: the app writes one with the window turned and
# the slider not yet laid out again.
upright_slider() {
  rows | python3 -c "import json,sys; l=json.load(sys.stdin)['layout']; s=l['slider']
sys.exit(1) if not l['width'] < l['height'] or s['x1'] > l['width'] else print(int(s['x0']), int(s['x1']), int(s['y']))" 2>/dev/null
}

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
  local name=$1 seed=${3:-} dir="$OUT/$1"
  mkdir -p "$dir"
  navigation "${4:-gestural}"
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
  [[ -z $seed ]] || drags "$dir" "$seed"

  timeout 30 adb logcat -d -s AndroidRuntime:E RustStdoutStderr:V >"$dir/logcat.txt" 2>&1 || true
  echo "$name: $(head -c 200 "$dir/network/rows.json" 2>/dev/null || echo none)"
}

sleep 60
calm
visit alter '{"alter": true}'
visit deaf '{"deaf": true}'
visit open '{"open": true}' 1226
visit plain-three '{}' 1227 threebutton
visit plain '{}' 1225
visit open-three '{"open": true}' 1228 threebutton
navigation gestural

# Reported, not a check: the frame fitted to the square, upright and turned.
mkdir -p "$OUT/fit"
start '{"fit": true}'
until_rows "any(r.get('paint') == 0 for r in rows)" 180 || echo "no first paint within 180 s" >>"$OUT/fit/timeout.txt"
keep "$OUT/fit" first
adb shell settings put system user_rotation 1
sleep 6
keep "$OUT/fit" rotate
adb shell settings put system user_rotation 0
