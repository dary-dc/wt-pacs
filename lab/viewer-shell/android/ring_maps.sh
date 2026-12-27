#!/usr/bin/env bash
# The shared ring's mapped bytes after each page death, two builds interleaved: docs/app/evidence/ring-per-process.md.
#   lab/viewer-shell/android/ring_maps.sh SERIES.sbnd METADATA.json PARENT ORDER...   as gone.sh: adb on PATH, GRADLE=,
#   the host's side built; PARENT a work tree of the parent commit with its jniLibs built; ORDER words branch or parent
# A row per death to OUT/rings.jsonl.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 PARENT=$3
shift 3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
PKG=net.wtpacs.viewershell
PAGE="/client/viewer/index.html"

adb root >/dev/null && sleep 3 && adb wait-for-device
source "$HERE/../serve.sh"
trap 'kill "${SERVED[@]}" 2>/dev/null || true; wait "${SERVED[@]}" 2>/dev/null || true; adb reverse --remove-all || true' EXIT
LINK=port SERVER_HOST=10.0.2.2 serve "$SBND" "$METADATA" "$OUT/host-rings"
for _ in 1 2 3 4 5 6 7 8 9 10; do adb reverse "tcp:$RELAY_PORT" "tcp:$RELAY_PORT" && break; sleep 3; done
mkdir -p "$OUT/drive" && cp "$HERE/../drive.js" "$HERE/../progress.js" "$OUT/drive/"
for arm in branch parent; do
  tree=$([[ $arm == branch ]] && echo "$HERE" || echo "$PARENT/lab/viewer-shell/android")
  (cd "$tree" && SITE="$SITE" DRIVE="$OUT/drive" $GRADLE assembleDebug)
  cp "$tree/app/build/outputs/apk/debug/app-debug.apk" "$OUT/$arm.apk"
done

file() { adb exec-out run-as "$PKG" cat "files/$1.json" 2>/dev/null || true; }
wait_for() {
  local got
  for _ in $(seq "$2"); do
    got=$(file "$1")
    if [[ $got == '{'* ]]; then echo "$got"; return; fi
    sleep 1
  done
  echo '"timeout"'
}
app_pid() { adb shell pidof "$PKG" | tr -d '\r' || true; }
renderers() { adb shell ps -A -o PID,NAME | awk '/sandboxed_process/ {print $1}' | tr '\n' ' ' | sed 's/ $//'; }
json() { python3 -I -c 'import json, sys; print(json.dumps(sys.argv[1]))' "$1"; }
# The app's maps kept to OUT/maps/$1.txt, and of them those whose name holds `carrier` (MainActivity.Link): "count bytes".
carrier_maps() {
  adb shell cat "/proc/$(app_pid)/maps" >"$OUT/maps/$1.txt"
  python3 -I -c 'import sys
r = [[int(x, 16) for x in l.split()[0].split("-")] for l in sys.stdin if "carrier" in l]
print(len(r), sum(e - s for s, e in r))' <"$OUT/maps/$1.txt"
}
pss() { adb shell dumpsys meminfo "$PKG" | grep -m1 -E 'TOTAL PSS|TOTAL:' | tr -s ' ' | sed 's/^ //'; }

mkdir -p "$OUT/maps"
order=0
for arm in "$@"; do
  order=$((order + 1))
  adb install -r "$OUT/$arm.apk" >/dev/null
  adb shell pm clear "$PKG" >/dev/null
  for death in 1 2 3; do
    adb shell run-as "$PKG" rm -f files/recovered.json
    r0=$(renderers)
    if ((death == 1)); then
      adb shell "am start -W -S -n $PKG/.MainActivity --es page '$PAGE' --es visit gone --es link shared --es crash first" >/dev/null
    else
      sleep 10
      adb shell kill -9 $(renderers)
    fi
    result=$(wait_for recovered 150)
    read -r n bytes <<<"$(carrier_maps "$order-$arm-$death")"
    printf '{"arm": "%s", "order": %s, "death": %s, "app": %s, "renderers": {"before": %s, "after": %s}, "carrier_maps": %s, "carrier_bytes": %s, "pss": %s, "result": %s}\n' \
      "$arm" "$order" "$death" "$(json "$(app_pid)")" "$(json "$r0")" "$(json "$(renderers)")" "$n" "$bytes" "$(json "$(pss)")" "$result" >>"$OUT/rings.jsonl"
    echo "$order $arm death $death: $n mappings, $bytes bytes; $(head -c 160 <<<"$result")"
  done
  adb shell am force-stop "$PKG"
done
