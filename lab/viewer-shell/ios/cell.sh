#!/usr/bin/env bash
# The iPhone cell's sitting, docs/app/evidence/iphone-cell.md: every visit of every round, app and Safari interleaved.
#   lab/viewer-shell/ios/cell.sh A.sbnd A.metadata.json [B.sbnd B.metadata.json]
#   DEVICE=<udid> ADDR=<the Mac's Wi-Fi address> BUNDLE=<the Personal Team's id>   a phone on the cable
#   SIM=<runtime, e.g. iOS-26-2>                                                   a simulator (dry run: behaviour only)
#   ROUNDS="5 3" rounds per series; OUT=; OPENSSL= an OpenSSL 3; FAULT=alter|stall|kill, the made faults (simulator only)
#   lab/viewer-shell/ios/cell.sh --authority    only the run's authority, OUT/cert/ca.pem, for the phone to trust first
# Needs series-server and loopback-relay built (target/release) and client/transport/ts/dist built.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
OPENSSL=${OPENSSL:-openssl}
read -r -a ROUNDS <<<"${ROUNDS:-5 3}"
FAULT=${FAULT:-}
BUNDLE=${BUNDLE:-net.wtpacs.viewershell}
REPORT_PORT=8444
# Safari's page is served on 8440 + round, so each round's Safari starts with its origin's storage empty.
SAFARI_BASE=8440
SERIES=("$@")
if [[ ${1:-} == --authority ]]; then
  ADDR=127.0.0.1
elif [[ -n ${DEVICE:-} ]]; then
  : "${ADDR:?the Mac's address on the phone's Wi-Fi}"
  [[ -z $FAULT ]] || { echo "FAULT is the simulator's only" >&2; exit 2; }
else
  : "${SIM:?SIM=<runtime> or DEVICE=<udid>}"
  ADDR=127.0.0.1
fi
mkdir -p "$OUT/mem"
: >"$OUT/visits.jsonl"
: >"$OUT/reports.jsonl"

# The page as the shell's fallback form serves it, plus beats.sh and cell.js, in a scratch tree never committed.
TREE="$OUT/tree"
[[ -d $TREE ]] && git -C "$REPO" worktree remove --force "$TREE"
git -C "$REPO" worktree add -q --detach "$TREE" HEAD
cp -R "$REPO/client/transport/ts/dist" "$TREE/client/transport/ts/"
cp "$HERE/cell.js" "$TREE/lab/viewer-shell/ios/"
(cd "$TREE" && lab/redial-after-drop/beats.sh >/dev/null)
sed -i.orig 's#</body>#<script type="module" src="/lab/viewer-shell/ios/cell.js"></script></body>#' "$TREE/client/viewer/index.html"
grep -q 'viewer-shell/ios/cell.js' "$TREE/client/viewer/index.html" || { echo "cell.js not added to the page" >&2; exit 1; }

# A run's own authority and a leaf for ADDR, 13 days (WebTransport's hashes take at most 14); the phone trusts the authority.
CERT="$OUT/cert"
mkdir -p "$CERT"
if [[ ! -f $CERT/ca.pem ]]; then
  "$OPENSSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$CERT/ca.key" -out "$CERT/ca.pem" -days 30 -nodes \
    -subj '/CN=wt-pacs iPhone cell' -addext 'basicConstraints=critical,CA:TRUE' -addext 'keyUsage=critical,keyCertSign' 2>/dev/null
fi
"$OPENSSL" req -x509 -CA "$CERT/ca.pem" -CAkey "$CERT/ca.key" -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 \
  -keyout "$CERT/key.pem" -out "$CERT/cert.pem" -days 13 -nodes -subj '/CN=wt-pacs cell' \
  -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature' -addext 'extendedKeyUsage=serverAuth' \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:$ADDR" 2>/dev/null
[[ ${1:-} != --authority ]] || { echo "$CERT/ca.pem"; exit 0; }

ORIGINS="viewer://app"
for r in $(seq 1 9); do ORIGINS+=" https://$ADDR:$((SAFARI_BASE + r))"; done
export ORIGINS CERT LINK=fallback SERVER_HOST=$ADDR CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$REPO/target}
ROOT=$TREE
source "$HERE/../serve.sh"
DEVICES=() HELD=()
cleanup() {
  kill "${SERVED[@]:-}" "${HELD[@]:-}" 2>/dev/null || true
  for d in "${DEVICES[@]:-}"; do [[ -n $d ]] && xcrun simctl delete "$d" || true; done
}
trap cleanup EXIT
python3 -I "$HERE/cell_report.py" "$ADDR" "$REPORT_PORT" "$CERT/cert.pem" "$CERT/key.pem" "$OUT/reports.jsonl" >"$OUT/report.out" 2>&1 &
HELD+=($!)
REPORT="https://$ADDR:$REPORT_PORT/"

# --- the device: a simulator through simctl, a phone through devicectl ---
if [[ -n ${SIM:-} ]]; then
  D=$(xcrun simctl create "cell-$SIM" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$SIM")
  DEVICES+=("$D")
  xcrun simctl boot "$D"
  xcrun simctl bootstatus "$D" -b >/dev/null
  xcrun simctl keychain "$D" add-root-cert "$CERT/ca.pem"
  install() { xcrun simctl uninstall "$D" "$BUNDLE" || true; xcrun simctl install "$D" "$1"; }
  launch() { local id=$1; shift; xcrun simctl launch --terminate-running-process "$D" "$id" "$@" >/dev/null; }
  front() { xcrun simctl launch "$D" "$1" >/dev/null || true; }
  safari() {
    xcrun simctl terminate "$D" com.apple.mobilesafari 2>/dev/null || true
    # Not tried twice: an openurl that answered a timeout had opened the page, and a second one opened it again.
    xcrun simctl openurl "$D" "$1" || echo "openurl answered an error: the visit stands on its hello"
  }
  stop() { xcrun simctl terminate "$D" "$1" 2>/dev/null || true; }
else
  D=$DEVICE
  install() { xcrun devicectl device uninstall app --device "$D" "$BUNDLE" >/dev/null 2>&1 || true; xcrun devicectl device install app --device "$D" "$1" >/dev/null; }
  launch() { local id=$1; shift; xcrun devicectl device process launch --device "$D" --terminate-existing "$id" "$@" >/dev/null; }
  front() { xcrun devicectl device process launch --device "$D" "$1" >/dev/null || true; }
  safari() {
    stop com.apple.mobilesafari
    xcrun devicectl device process launch --device "$D" --payload-url "$1" com.apple.mobilesafari >/dev/null \
      || { echo "open this in Safari on the phone, by hand: $1"; read -r -p "opened? (Enter) " _; }
  }
  # devicectl stops a process by its pid alone: the newest whose executable is the app's.
  stop() {
    local pid
    xcrun devicectl device info processes --device "$D" --json-output "$OUT/processes.json" >/dev/null
    pid=$(python3 -I - "$OUT/processes.json" "$1" <<'PY'
import json, sys
procs = json.load(open(sys.argv[1]))["result"]["runningProcesses"]
name = {"com.apple.mobilesafari": "/MobileSafari", "net.wtpacs.viewershell": "/Shell"}.get(sys.argv[2], "/Shell")
mine = [p["processIdentifier"] for p in procs if p.get("executable", "").rstrip("/").endswith(name)]
print(max(mine) if mine else "")
PY
)
    [[ -z $pid ]] || xcrun devicectl device process terminate --device "$D" --pid "$pid" >/dev/null || true
  }
fi

# --- memory: Instruments on a phone; the host's ps on a simulator, whose processes are the Mac's ---
sample_start() {
  local file=$1
  if [[ -n ${SIM:-} ]]; then
    { while :; do ps -ww -axo pid=,rss=,comm= | awk -v t="$(date +%s)" '/WebKit|Shell.app|MobileSafari/ {p = $1; b = $2 * 1024; $1 = $2 = ""; sub(/^ +/, ""); print t, p, b, $0}'; sleep 1; done; } >"$file.tsv" &
  else
    # A background job of a script ignores SIGINT, which is how xctrace is stopped: given back before the exec.
    perl -e '$SIG{INT} = "DEFAULT"; exec @ARGV' xcrun xctrace record --device "$D" --template 'Activity Monitor' --all-processes \
      --output "$file.trace" >"$file.log" 2>&1 &
  fi
  SAMPLER=$!
  [[ -n ${SIM:-} ]] || until grep -qi 'recording' "$file.log" 2>/dev/null || ! kill -0 "$SAMPLER" 2>/dev/null; do sleep 1; done
}
sample_stop() {
  local file=$1
  if [[ -n ${SIM:-} ]]; then kill "$SAMPLER" 2>/dev/null || true; else kill -INT "$SAMPLER" 2>/dev/null || true; fi
  wait "$SAMPLER" 2>/dev/null || true
  [[ -n ${SIM:-} ]] || python3 -I "$HERE/cell.py" --xctrace "$file.trace" >"$file.tsv" || echo "xctrace export failed: $file.trace" >&2
}

# Waits up to $3 s for a report of kind $2 under token $1; a visit whose web process ended stops waiting at once.
wait_for() {
  local t=$1 kind=$2 secs=$3
  for _ in $(seq "$secs"); do
    local mine; mine=$(grep -F "\"token\": \"$t\"" "$OUT/reports.jsonl" || true)
    grep -F "\"kind\": \"$kind\"" <<<"$mine" >/dev/null && return 0
    grep -F '"kind": "terminated"' <<<"$mine" >/dev/null && return 1
    [[ $(grep -cF '"kind": "hello"' <<<"$mine" || true) -lt 2 ]] || return 1
    sleep 1
  done
  return 1
}

# The faults made on purpose: the page's web process (the largest, as cell.py's memory reads it), stopped 25 s once the
# steps begin, or killed in the fill; the newest was a spare one of WebKit's in run 51823209339.
fault() {
  local t=$1 pid
  if [[ $FAULT == stall ]]; then wait_for "$t" stepping 240 || true; sleep 1; else wait_for "$t" hello 120 || true; sleep 3; fi
  pid=$(ps -ww -axo pid=,rss=,comm= | awk '/WebKit.WebContent/ {print $2, $1}' | sort -n | tail -1 | cut -d' ' -f2)
  [[ -n $pid ]] || { echo "fault: no web process" >&2; return; }
  case $FAULT in
    stall) kill -STOP "$pid"; sleep 25; kill -CONT "$pid" ;;
    kill) kill -KILL "$pid" ;;
  esac
  echo "fault $FAULT on pid $pid" >>"$OUT/faults.txt"
}

# --- the shell, built and signed for the device ---
build() {
  local app=$1 site=$2 sdk platform target
  if [[ -n ${SIM:-} ]]; then sdk=iphonesimulator platform=iPhoneSimulator target="$(uname -m)-apple-ios17.0-simulator"
  else sdk=iphoneos platform=iPhoneOS target=arm64-apple-ios17.0; fi
  rm -rf "$app" && mkdir -p "$app"
  python3 -I - "$app/Info.plist" "$BUNDLE" "$platform" <<'PY'
import plistlib, sys
path, bundle, platform = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Shell", "CFBundleName": "Shell",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": [platform], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "NSLocalNetworkUsageDescription": "The lab's series server on this network's Mac.",
               "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}, open(path, "wb"))
PY
  xcrun --sdk "$sdk" swiftc -O -parse-as-library -target "$target" "$HERE/Shell.swift" -o "$app/Shell"
  cp -R "$site" "$app/site"
  cp "$HERE/../drive.js" "$app/"
  if [[ -n ${SIM:-} ]]; then codesign --force --sign - "$app"; else "$HERE/sign.sh" "$app" "$BUNDLE"; fi
}

# One visit; its record joins the page's rows by token in cell.py.
visit() {
  local series=$1 round=$2 order=$3 arm=$4 kind=$5 t start port mem waited=ok
  t="$series-r$round-$arm-$kind-$RANDOM"
  mem="$OUT/mem/$t"
  local query="cell=$kind&token=$t&report=$REPORT"
  [[ $kind == fill ]] && query="check=1&deadline=300&$query" || query="preset=on-demand&overlay=1&$query"
  sample_start "$mem"
  start=$(date +%s)
  local faulted=""
  if [[ $FAULT == stall && $kind == steps ]] || [[ $FAULT == kill && $kind == fill ]]; then fault "$t" & faulted=$!; fi
  if [[ $arm == app ]]; then
    launch "$BUNDLE" --page "/client/viewer/index.html?$query" --visit cell --report "$REPORT" --connect "https://$ADDR:* wss://$ADDR:*"
  else
    port=$((SAFARI_BASE + round))
    safari "https://$ADDR:$port/client/viewer/index.html?$query"
  fi
  if [[ $kind == fill ]]; then
    wait_for "$t" row 600 || waited=no
  else
    if wait_for "$t" row 240; then
      front com.apple.Preferences
      # The page is hidden a while after the other app opens: 33 s here left Safari's 26.7 s hidden in run 51823209339.
      sleep 40
      if [[ $arm == app ]]; then front "$BUNDLE"; else front com.apple.mobilesafari; fi
      wait_for "$t" return 120 || waited=no
    else waited=no; fi
  fi
  [[ -z $faulted ]] || wait "$faulted" || true
  sample_stop "$mem"
  printf '{"token": "%s", "series": "%s", "round": %s, "order": %s, "arm": "%s", "visit": "%s", "start": %s, "end": %s, "waited": "%s", "device": "%s", "fault": "%s", "memory": "%s"}\n' \
    "$t" "$series" "$round" "$order" "$arm" "$kind" "$start" "$(date +%s)" "$waited" "${SIM:-phone}" "$FAULT" "mem/$t.tsv" >>"$OUT/visits.jsonl"
  echo "$series r$round $arm $kind: $waited"
}

for k in $(seq 0 2 $((${#SERIES[@]} - 1))); do
  sbnd=${SERIES[$k]} metadata=${SERIES[$((k + 1))]} name=$(basename "${SERIES[$k]}" .sbnd)
  if [[ -n ${SERVED:-} ]]; then kill "${SERVED[@]}" 2>/dev/null || true; wait "${SERVED[@]}" 2>/dev/null || true; fi
  serve "$sbnd" "$metadata" "$OUT/host-$name"
  mkdir -p "$SITE/lab/viewer-shell/ios" "$SITE/lab/redial-after-drop"
  cp "$TREE/lab/viewer-shell/ios/cell.js" "$SITE/lab/viewer-shell/ios/"
  cp "$TREE/lab/redial-after-drop/beat.js" "$SITE/lab/redial-after-drop/"
  if [[ $FAULT == alter ]]; then
    python3 -I - "$SITE/series/metadata" <<'PY'
import json, sys
m = json.load(open(sys.argv[1]))
d = m["digests"]["frames"]
k = len(d) // 2
d[k] = format(int(d[k], 16) ^ 1, "016x")
json.dump(m, open(sys.argv[1], "w"))
print(f"frame {k}'s digest altered")
PY
  fi
  build "$OUT/build/Shell.app" "$SITE"
  rounds=${ROUNDS[$((k / 2))]:-1}
  for round in $(seq "$rounds"); do
    port=$((SAFARI_BASE + round))
    python3 -I "$TREE/server/dev-server.py" --bind "$ADDR" --port "$port" --cert "$CERT/cert.pem" --key "$CERT/key.pem" \
      --metadata "$SITE/series/metadata" --transport "$SITE/wt/dev-transport.json" >"$OUT/host-$name/page-$port.out" 2>&1 &
    page=$!
    HELD+=("$page")
    order=$(python3 -I -c 'import random, sys; a = ["app", "safari"]; random.Random(1225 + int(sys.argv[1])).shuffle(a); print(*a)' "$round")
    n=0
    for arm in $order; do
      n=$((n + 1))
      [[ $arm == app ]] && install "$OUT/build/Shell.app"
      visit "$name" "$round" "$n" "$arm" fill
      visit "$name" "$round" "$n" "$arm" steps
      [[ $arm == app ]] && stop "$BUNDLE" || stop com.apple.mobilesafari
    done
    kill "$page" 2>/dev/null || true
  done
done
python3 -I "$HERE/cell.py" "$OUT"
