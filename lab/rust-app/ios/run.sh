#!/usr/bin/env bash
# The visits of docs/native/evidence/rust-app.md on one simulator, each visit's steps in OUT/<visit>/<step>/. The
# simulator takes no touch and no turn from the command line: the app presses its own slider (ownDragAfter), and
# no rotation is run.
#   lab/rust-app/ios/run.sh SERIES.sbnd METADATA.json RUNTIME APP    series-server built; OPENSSL= an OpenSSL 3
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 RUNTIME=$3 APP=$4
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
BUNDLE=net.wtpacs.rustapp
DEVICE=

source "$ROOT/lab/compose-app/serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
serve "$SBND" "$METADATA" "$OUT" 127.0.0.1

DEVICE=$(xcrun simctl create rust-app "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b >/dev/null
COUNT=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['frameCount'])" "$METADATA")

until_rows() {
  local test=$1 seconds=$2
  for _ in $(seq "$seconds"); do
    python3 -c "import json,sys; r=json.load(open(sys.argv[1])); rows=r['rows']; layout=r['layout']; sys.exit(0 if ($test) else 1)" "$DOCS/rows.json" 2>/dev/null && return 0
    sleep 1
  done
  return 1
}
keep() {
  local dir=$1/$2
  mkdir -p "$dir"
  xcrun simctl io "$DEVICE" screenshot "$dir/screen.png" >/dev/null 2>&1 || true
  for f in rows.json last.rgba last.samples; do [[ -e $DOCS/$f ]] && cp "$DOCS/$f" "$dir/"; done
  echo "$(date -u +%T) $2" >>"$1/steps.log"
}

# The app installed afresh with visit.json and EXTRA over it.
start() {
  local extra=$1
  xcrun simctl uninstall "$DEVICE" "$BUNDLE" || true
  xcrun simctl install "$DEVICE" "$APP"
  DOCS="$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents"
  mkdir -p "$DOCS"
  python3 -c "import json,sys; v=json.load(open(sys.argv[1])); v.update(json.loads(sys.argv[2])); print(json.dumps(v))" "$OUT/visit.json" "$extra" >"$DOCS/visit.json"
  xcrun simctl launch "$DEVICE" "$BUNDLE" >/dev/null
}

visit() {
  local name=$1 dir="$OUT/$1"
  mkdir -p "$dir"
  start "$2"

  until_rows "any(r.get('paint') == 0 for r in rows)" 180 || echo "no first paint within 180 s" >>"$dir/timeout.txt"
  keep "$dir" first
  until_rows "sum(1 for r in rows if 'frame' in r) >= $COUNT" 300 || echo "not every frame within 300 s" >>"$dir/timeout.txt"
  keep "$dir" fill
  until_rows "any('ownDrag' in r for r in rows)" 90 || echo "no own drag within 60 s" >>"$dir/timeout.txt"
  sleep 4
  keep "$dir" drag

  xcrun simctl launch "$DEVICE" com.apple.Preferences >/dev/null
  sleep 4
  xcrun simctl launch "$DEVICE" "$BUNDLE" >/dev/null
  sleep 4
  keep "$dir" return
  xcrun simctl spawn "$DEVICE" log show --last 10m --style compact --predicate 'process == "rust-app"' >"$dir/log.txt" 2>&1 || true
  xcrun simctl terminate "$DEVICE" "$BUNDLE" || true
  echo "$name: $(head -c 200 "$dir/return/rows.json" 2>/dev/null || echo none)"
}

visit alter '{"ownDragAfter": 15, "alter": true}'
visit plain '{"ownDragAfter": 15}'

# Reported, not a check: the frame fitted to the square.
mkdir -p "$OUT/fit"
start '{"fit": true}'
until_rows "any(r.get('paint') == 0 for r in rows)" 180 || echo "no first paint within 180 s" >>"$OUT/fit/timeout.txt"
keep "$OUT/fit" first
xcrun simctl terminate "$DEVICE" "$BUNDLE" || true
