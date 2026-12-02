#!/usr/bin/env bash
# The release round, from any state; the same command again goes on where it stopped. docs/phone-rows/round-3-release.md
#   lab/devices/release_round.sh phone | desktop [release_round.py's options]   build, servers, round, rows
#   lab/devices/release_round.sh read                                           what the last round of each says
#   lab/devices/release_round.sh dry phone | desktop                            one pair of each cell in headless Chromium
set -euo pipefail
cd "$(dirname "$0")/../.."
ROOT=$PWD
RUNS=$ROOT/target/round-3
usage() { sed -n '3,5s/^# *//p' "$0"; exit 2; }
die() { echo "refused: $*" >&2; exit 1; }

dry=
[[ ${1:-} == dry ]] && { dry=1; shift; RUNS=$ROOT/target/round-3-dry; }
device=${1:-}
shift || true

MEASURED=(client server common lab/viewer lab/devices/{release_round.py,release-page.js,release-view.js,wipe.html})
code() { { git ls-files -s -- "${MEASURED[@]}"; git diff HEAD -- "${MEASURED[@]}"; } | sha1sum | cut -c1-10; }

with_node() {  # the host's Node, else the container's
  if command -v node >/dev/null; then "$@"; else
    podman run --rm --network host --security-opt label=disable -v "$ROOT:$ROOT" -w "$ROOT" -e HOME=/tmp docker.io/library/node:22 "$@"
  fi
}

prepare() {
  for f in dbts_b1-q8-g8 dbts_b1-q8-g1 dbts_b1; do
    [[ -f demo-series/$f.sbnd && -f demo-series/$f.metadata.json ]] || die "no demo-series/$f: link demo-series to scripts/demo-series.sh's output, or run that script"
  done
  mkdir -p "$RUNS"
  exec 9>"$RUNS/lock"
  flock -n 9 || die "a round is already running here"
  echo "building the server (a minute or two the first time)"
  nice -n 19 cargo build --release -j2 -p series-server &>"$RUNS/build.log" || { cat "$RUNS/build.log"; die "the server did not build"; }
  local ws=client/transport/ts/dist/ws-session.js
  [[ -f $ws && $ws -nt client/transport/ts/ws-session.ts && $ws -nt client/transport/ts/frame-session.ts ]] || with_node bash client/transport/ts/build.sh --product
  if ! command -v openssl >/dev/null; then
    export OPENSSL="podman run --rm -i --network none --security-opt label=disable -v $ROOT:$ROOT docker.io/library/node:22 openssl"
  fi
  mkdir -p server/dev-cert
  server/scripts/gen_dev_cert.sh --if-needed
  pkill -f "^$ROOT/target/release/series-server" && sleep 1
  local taken
  taken=$(ss -Hltunp | grep -E ':(4433|4434|4435|8765|8766|8767) ' || true)
  [[ -z $taken ]] || die "the round's ports are taken; stop what holds them:"$'\n'"$taken"
}

awake=()
keep_awake() {
  gnome-session-inhibit --inhibit suspend:idle true 2>/dev/null && awake+=(gnome-session-inhibit --inhibit suspend:idle --reason "device round")
  systemd-inhibit --what=sleep:idle true 2>/dev/null && awake+=(systemd-inhibit --what=sleep:idle --who=wt-pacs --why="device round")
  ((${#awake[@]})) || echo "this laptop may suspend by itself: turn Automatic Suspend off for the round"
}

phone_ready() {
  if [[ -n $dry ]]; then export ADB=$ROOT/lab/devices/fake_adb.sh; fi
  ADB=${ADB:-$(command -v adb || echo "$HOME/opt/platform-tools/adb")}
  export ADB
  [[ -x $ADB ]] || die "no adb at $ADB: set ADB to its path"
  [[ $("$ADB" get-state 2>/dev/null) == device ]] || die "adb sees no phone: plug it in, unlock it, allow USB debugging, run this again"
  local route
  route=$(ip -4 route get 192.0.2.1)
  interface=$(grep -oP 'dev \K\S+' <<<"$route")
  address=$(grep -oP 'src \K\S+' <<<"$route")
  cat <<TEXT

The phone dials this laptop over Wi-Fi, so its firewall must let UDP and TCP 4433-4435 in. Run this once in another terminal (it lapses by itself in 4 hours):

  sudo sh -c 'z=\$(firewall-cmd --get-zone-of-interface=$interface) || z=\$(firewall-cmd --get-default-zone); firewall-cmd --zone="\$z" --add-port=4433-4435/udp --add-port=4433-4435/tcp --timeout=4h'

The phone: on the same network by Wi-Fi, USB tethering and VPN off, power saving off, charging, unlocked. Its Chrome is closed and reopened many times; leave it alone until the end.
TEXT
  [[ -n $dry ]] || read -rp "Enter starts the round: "
}

run() {  # OUT's name holds the code measured, so rows of two builds never mix
  local out commit options=(--series demo-series)
  out=$RUNS/$device-$(code)
  commit=$(git rev-parse --short=10 HEAD)
  git diff --quiet HEAD -- "${MEASURED[@]}" || commit+=+
  options+=(--code "$commit")
  [[ $device == phone ]] && options+=(--dial "$address")
  [[ -z $dry ]] || options+=(--pairs 1)
  mkdir -p "$out"
  echo "rows: $out/rows.jsonl"
  "${awake[@]}" python3 -u lab/devices/release_round.py "$device" "$out" "${options[@]}" "$@" 9>&- 2>&1 | tee -ia "$out/round.log"
}

rows_read() {
  local d rows kept=docs/phone-rows/raw/round-3-release
  [[ -z $dry ]] || kept=$RUNS/kept
  mkdir -p "$kept"
  for d in phone desktop; do
    rows=$(ls -t "$RUNS/$d"-*/rows.jsonl 2>/dev/null | head -1) || true
    [[ -n $rows ]] || { echo "no $d round yet"; continue; }
    cp "$rows" "$kept/$d.jsonl"
    python3 lab/devices/release_read.py "$kept/$d.jsonl" | tee "$kept/$d-read.txt"
  done
  echo
  echo "Stripped rows and their read are in $kept; git add $kept keeps them."
}

if [[ -n $dry ]]; then
  export PROFILE=$RUNS/profile-$device CHROME=$ROOT/lab/devices/headless_chrome.sh
  mkdir -p "$PROFILE"
fi
case $device in
  phone) prepare; phone_ready; keep_awake; run "$@" ;;
  desktop) prepare; keep_awake; run "$@" ;;
  read) rows_read ;;
  *) usage ;;
esac
