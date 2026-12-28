#!/usr/bin/env bash
# The visits of docs/app/evidence/iphone-named-buffer-link.md on one simulator runtime, rows to OUT/rows.jsonl.
#   lab/viewer-shell/ios/named-link.sh SERIES.sbnd METADATA.json RUNTIME   macOS with Xcode; as run.sh needs;
#   ARMS= (buffer buffer-slots scheme ws), ROUNDS= (3); ARMS=auto runs one check visit, the link the system offers
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 RUNTIME=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
ARMS="${ARMS:-buffer buffer-slots scheme ws}"
SEED=20261227
BUNDLE=net.wtpacs.viewershell
: >"$OUT/rows.jsonl"
limit() { perl -e 'alarm shift; exec @ARGV' "$@"; }
say() { echo "$(date -u +%T) $*" | tee -a "$OUT/progress.txt" >&2; }
timed() {
  local label=$1 seconds=$2 t0=$SECONDS code=0
  shift 2
  limit "$seconds" "$@" || code=$?
  say "$label: exit $code after $((SECONDS - t0)) s"
  return $code
}

source "$HERE/../serve.sh"
DEVICE=
trap 'kill "${SERVED[@]}" 2>/dev/null || true; [[ -z $DEVICE ]] || limit 60 xcrun simctl delete "$DEVICE" || true' EXIT
LINK=ws serve "$SBND" "$METADATA" "$OUT/host"

say build
app="$OUT/build/Shell.app"
rm -rf "$app" && mkdir -p "$app"
python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Shell", "CFBundleName": "Shell",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True},
               "UIApplicationSceneManifest": {"UIApplicationSupportsMultipleScenes": False, "UISceneConfigurations": {
                   "UIWindowSceneSessionRoleApplication": [{"UISceneDelegateClassName": "SceneDelegate"}]}}},
              open(path, "wb"))
PY
limit 900 xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
  "$HERE/Shell.swift" "$HERE/Channels.swift" "$HERE/NamedLink.swift" -o "$app/Shell"
cp -R "$SITE" "$app/site"
cp "$HERE/../drive.js" "$HERE/../load.js" "$HERE/named-link.js" "$HERE/main-meter.js" "$app/"
codesign --force --sign - "$app"

say "$RUNTIME: create, boot, install"
DEVICE=$(limit 120 xcrun simctl create "named-link-$RUNTIME" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
root=$(xcrun simctl list runtimes -j | python3 -I -c 'import json, sys
print(next(x["runtimeRoot"] for x in json.load(sys.stdin)["runtimes"] if x["identifier"].endswith(sys.argv[1])))' "$RUNTIME")
echo "$RUNTIME WebKit $(plutil -extract CFBundleVersion raw "$root/System/Library/Frameworks/WebKit.framework/Info.plist" 2>&1)" | tee "$OUT/webkit.txt"
timed boot 900 xcrun simctl boot "$DEVICE" >&2 || true
timed bootstatus 1200 xcrun simctl bootstatus "$DEVICE" -b >/dev/null || true
timed install 900 xcrun simctl install "$DEVICE" "$app" >&2 || true
data=""
for _ in 1 2 3; do data="$(timed container 300 xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)" && break; done
[[ -n $data ]] || { say "no data container"; exit 1; }
DOCS="$data/Documents"

# One visit: launches the shell, waits up to $4 s for Documents/$3.json, and appends its row.
visit() {
  local round=$1 name=$2 file=$3 seconds=$4 start=$SECONDS since_ms result='"timeout"'
  since_ms=$(python3 -I -c 'import time; print(time.time_ns() // 1000000)')
  shift 4
  rm -f "$DOCS/$file.json"
  timed "$name launch" 300 xcrun simctl launch --terminate-running-process "$DEVICE" "$BUNDLE" "$@" >/dev/null || true
  for _ in $(seq "$seconds"); do
    if [[ -s $DOCS/$file.json ]]; then result=$(cat "$DOCS/$file.json"); break; fi
    sleep 1
  done
  limit 60 xcrun simctl terminate "$DEVICE" "$BUNDLE" || true
  python3 -I -c 'import json, os, sys
row = {"runtime": sys.argv[1], "round": int(sys.argv[2]), "visit": sys.argv[3], "args": sys.argv[8:], "seconds": int(sys.argv[4]),
       "result": json.loads(sys.argv[5])}
if os.path.exists(sys.argv[6]):  # the lateness probe, as ms past due, of wakes since the visit began
    late = [float(l.split()[1]) for l in open(sys.argv[6]) if len(l.split()) == 2 and int(l.split()[0]) >= int(sys.argv[7])]
    row["probe_stall_s"] = round(max(late, default=0) / 1000, 2)
print(json.dumps(row))' "$RUNTIME" "$round" "$name" "$((SECONDS - start))" "$result" "$OUT/host/probe.log" "$since_ms" "$@" >>"$OUT/rows.jsonl"
  say "round $round $name: $(head -c 200 <<<"$result")"
}

CHECK="/client/viewer/index.html?check=1&trace=sawtooth&deadline=300"
# The scheme's check visit again, until SLOW path sessions are slow (slow_sessions.py) or VISITS have run, each with the
# carrier's stamps, the runner's busiest processes, a 50 ms lateness probe and its UDP counters: docs/app/evidence/scheme-check-stops-short.md
if [[ $ARMS == scheme-repeat ]]; then
  mkdir -p "$OUT/carrier"
  sysctl hw.ncpu hw.memsize net.inet.udp.recvspace net.inet.udp.maxdgram kern.ipc.maxsockbuf >"$OUT/host/sysctl.txt" 2>&1 || true
  while sleep 1; do
    echo "$(date +%s) total $(ps -A -o pcpu= | awk '{s += $1} END {print s}'); $(ps -A -o pcpu=,comm= | sort -rn | head -6 | sed -E 's#^ *([0-9.]+) .*/#\1 #' | tr '\n' ';')"
  done >"$OUT/host/cpu.log" 2>&1 &
  SERVED+=($!)
  python3 -I "$HERE/lateness_probe.py" "$OUT/host/probe.log" &
  SERVED+=($!)
  short=0 slow=0
  for n in $(seq "${VISITS:-24}"); do
    since=$(date +%s)
    netstat -s -p udp >"$OUT/host/udp-$n-before.txt" 2>&1 || true
    # SERVERS="a b": the visits go in pairs, one on target/release/series-server-a, one on -b, the order seeded by the
    # pair; each visit's line in visits.txt: docs/transport/evidence/ask-for-a-frame-the-fill-wrote.md
    if [[ -n ${SERVERS:-} ]]; then
      pair=$(((n + 1) / 2))
      arm=$(python3 -I -c 'import random, sys; a = sys.argv[3:]; random.Random(int(sys.argv[1])).shuffle(a); print(a[int(sys.argv[2]) % 2])' \
        "$((SEED + pair))" "$((n + 1))" $SERVERS)
      kill "${SERVED[0]}" && wait "${SERVED[0]}" 2>/dev/null || true
      start_server "${CARGO_TARGET_DIR:-$ROOT/target}/release/series-server-$arm" "$SBND" "$OUT/host" "server-$n"
      first=$(($(grep -c ' opened' "$OUT/host/relay.log" || true) + 1))
      visit "$n" "check-scheme-$arm" check 420 --page "$CHECK" --visit check --link scheme
      echo "$n $arm $first $(grep -c ' opened' "$OUT/host/relay.log" || true) $(grep -c 'ask ranked up' "$OUT/host/server-$n.out" || true)" >>"$OUT/visits.txt"
    else
      visit "$n" check-scheme check 420 --page "$CHECK" --visit check --link scheme
    fi
    netstat -s -p udp >"$OUT/host/udp-$n-after.txt" 2>&1 || true
    cp "$DOCS/carrier.log" "$OUT/carrier/$n.log" 2>/dev/null || true
    tail -1 "$OUT/rows.jsonl" | python3 -I -c 'import json, sys
r = json.load(sys.stdin)["result"]
sys.exit(0 if isinstance(r, dict) and (r.get("page") or {}).get("received") == 56 else 1)' || short=$((short + 1))
    slow=$((slow + $(python3 -I "$HERE/slow_sessions.py" "$OUT/host/path.jsonl" --since "$since" --count 2>/dev/null || echo 0)))
    say "visit $n: $short short, $slow slow sessions so far"
    (( slow < ${SLOW:-6} )) || break
  done
  exit 0
fi
if [[ $ARMS == auto ]]; then
  visit 1 check-auto check 420 --page "$CHECK" --visit check --link auto
  exit 0
fi
for round in $(seq "$ROUNDS"); do
  # shellcheck disable=SC2086
  order=$(python3 -I -c 'import random, sys; a = sys.argv[2:]; random.Random(int(sys.argv[1])).shuffle(a); print(" ".join(a))' "$((SEED + round))" $ARMS)
  phases=$(python3 -I -c 'import random, sys; p = ["idle", "wheel", "slider"]; random.Random(int(sys.argv[1])).shuffle(p); print(",".join(p))' "$((SEED + round))")
  say "round $round: $order; load phases $phases"
  for arm in $order; do visit "$round" "check-$arm" check 420 --page "$CHECK" --visit check --link "$arm"; done
  for arm in $order; do visit "$round" "load-$arm" load 240 --page /client/viewer/index.html --visit load --order "$phases" --link "$arm"; done
done
# The slow page on a ring of four slots, then the mutant under it: a slot free at its notice, not at the page's answer.
visit 1 check-buffer-slow check 600 --page "$CHECK" --visit check --link buffer --slots 4 --slow-ms 20
visit 1 check-buffer-slow-mutant check 600 --page "$CHECK" --visit check --link buffer --slots 4 --slow-ms 20 --mutant notice
