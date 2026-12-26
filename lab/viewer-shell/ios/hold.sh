#!/usr/bin/env bash
# The load visit of docs/app/evidence/viewer-scroll-hold.md on each simulator runtime: per round, each arm once in a seeded
# order; rows to OUT/rows.jsonl. An arm is a page, empty (no script of the page), viewer (this tree's) or before (the
# viewer at BEFORE, a commit, when set; still, the viewer with no paint drawn to its canvas, when STILL=1), under a probe
# of PROBES, channel or window (load.js). The view worker stamps its paints (paints.js): viewer-scroll-frames.md.
#   lab/viewer-shell/ios/hold.sh SERIES.sbnd METADATA.json RUNTIME...   macOS with Xcode, the series' server and relay built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2
shift 2
RUNTIMES=("$@")
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
VIEWER="/client/viewer/index.html?preset=on-demand&client=app"
export LINK=scheme
: >"$OUT/rows.jsonl"

source "$HERE/../serve.sh"
DEVICES=()
trap 'kill "${SERVED[@]}" 2>/dev/null || true; for d in "${DEVICES[@]:-}"; do [[ -n $d ]] && xcrun simctl delete "$d" || true; done' EXIT
serve "$SBND" "$METADATA" "$OUT/host"

# The site with callbacks.js first in the viewer's head, as the empty page has it, and paints.js first in the view worker.
timed() {
  mkdir -p "$1/lab/viewer-shell"
  cp "$HERE/../callbacks.js" "$HERE/../paints.js" "$HERE/../empty.html" "$1/lab/viewer-shell/"
  sed -i.orig 's|<script src="/client/viewer/head.js">|<script src="/lab/viewer-shell/callbacks.js"></script>\n&|' "$1/client/viewer/index.html"
  sed -i.orig '1i import "/lab/viewer-shell/paints.js";' "$1/client/view/view-worker.js"
  rm "$1/client/viewer/index.html.orig" "$1/client/view/view-worker.js.orig"
  grep -q callbacks.js "$1/client/viewer/index.html"
  head -1 "$1/client/view/view-worker.js" | grep -q paints.js
}

# Builds the shell around a site as bundle $1.
shell() {
  local bundle=$1 site=$2 app="$OUT/build/$1/Shell.app"
  rm -rf "$app" && mkdir -p "$app"
  python3 -I - "$app/Info.plist" "$bundle" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Shell", "CFBundleName": "Shell",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}, open(path, "wb"))
PY
  xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
    "$HERE/Shell.swift" "$HERE/Channels.swift" -o "$app/Shell"
  cp -R "$site" "$app/site"
  cp "$HERE/../drive.js" "$HERE/../load.js" "$app/"
  codesign --force --sign - "$app"
}

timed "$SITE"
shell net.wtpacs.viewershell "$SITE"
PAGES=(empty viewer)
if [[ ${STILL:-} == 1 ]]; then
  still="$OUT/build/site-still"
  rm -rf "$still" && cp -R "$SITE" "$still"
  sed -i 's/^const STILL = false;$/const STILL = true;/' "$still/lab/viewer-shell/paints.js"
  grep -q '^const STILL = true;$' "$still/lab/viewer-shell/paints.js"
  shell net.wtpacs.viewershell.still "$still"
  PAGES+=(still)
fi
if [[ -n ${BEFORE:-} ]]; then
  before="$OUT/build/site-before"
  rm -rf "$before" && cp -R "$SITE" "$before"
  git -C "$ROOT" archive "$BEFORE" client | tar -C "$before" -xf -
  timed "$before"
  shell net.wtpacs.viewershell.before "$before"
  PAGES+=(before)
  git -C "$ROOT" rev-parse "$BEFORE" >"$OUT/before.txt"
fi

for runtime in "${RUNTIMES[@]}"; do
  d=$(xcrun simctl create "hold-$runtime" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$runtime")
  DEVICES+=("$d")
  xcrun simctl boot "$d"
  xcrun simctl bootstatus "$d" -b >/dev/null
  for app in "$OUT"/build/*/Shell.app; do xcrun simctl install "$d" "$app"; done
done

# One load visit of bundle $2 on device $1; prints Documents/load.json once written, or "timeout".
visit() {
  local d=$1 bundle=$2 page=$3 order=$4 probe=$5 path
  path="$(xcrun simctl get_app_container "$d" "$bundle" data)/Documents/load.json"
  rm -f "$path"
  xcrun simctl launch --terminate-running-process "$d" "$bundle" --visit load --page "$page" --order "$order" --probe "$probe" >/dev/null
  for _ in $(seq 240); do
    if [[ -s $path ]]; then cat "$path"; xcrun simctl terminate "$d" "$bundle" || true; return; fi
    sleep 1
  done
  echo '"timeout"'
  xcrun simctl terminate "$d" "$bundle" || true
}

ARMS=()
for page in "${PAGES[@]}"; do for probe in ${PROBES:-channel window}; do ARMS+=("$page-$probe"); done; done

for round in $(seq "$ROUNDS"); do
  for k in "${!RUNTIMES[@]}"; do
    d=${DEVICES[$k]} r=${RUNTIMES[$k]}
    arms=$(python3 -I -c 'import random, sys; a = sys.argv[2:]; random.Random(20261226 + int(sys.argv[1])).shuffle(a); print(" ".join(a))' "$round$k" "${ARMS[@]}")
    for arm in $arms; do
      order=$(python3 -I -c 'import random, sys; p = ["idle", "wheel", "slider"]; random.Random(20261225 + int(sys.argv[1])).shuffle(p); print(",".join(p))' "$round$k")
      page=${arm%-*} probe=${arm##*-}
      case $page in
        empty) result=$(visit "$d" net.wtpacs.viewershell /lab/viewer-shell/empty.html "$order" "$probe") ;;
        viewer) result=$(visit "$d" net.wtpacs.viewershell "$VIEWER" "$order" "$probe") ;;
        still) result=$(visit "$d" net.wtpacs.viewershell.still "$VIEWER" "$order" "$probe") ;;
        before) result=$(visit "$d" net.wtpacs.viewershell.before "$VIEWER" "$order" "$probe") ;;
      esac
      printf '{"runtime": "%s", "round": %s, "arm": "%s", "probe": "%s", "visit": "load", "order": "%s", "result": %s}\n' "$r" "$round" "$page" "$probe" "$order" "$result" >>"$OUT/rows.jsonl"
      echo "$r round $round $arm $order: $(head -c 160 <<<"$result")"
    done
  done
done
